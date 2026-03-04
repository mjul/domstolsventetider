"""
Hovedforhandlingsplanlægningsmodel

Trepartskoordrinering: retten (fast backlog + belægningsgrad herefter),
sagsøger, sagsøgte har begge belægningsgrad.

Fordeling:
  - Tidsperiode [0, backlog_n[: sandsynlighed for service = 0  (alle optaget)
  - Herefter  [backlog_n, ∞[:  geometrisk fordeling med p = (1-b1)*(1-b2)*(1-b3)

Hovedforhandlingen er en dato, og vi vælger den første dato, hvor alle parter kan.

sample() returnerer antal tidsperioder indtil hovedforhandlingsdatoen,
målt fra tidsperiode 0.
"""

import ciw
import numpy as np


class HovedforhandlingDistribution(ciw.dists.Distribution):
    """
    Servicetidsfordeling for trepartskoordineringen.

    Parametre
    ---------
    backlog_n : int
        Rettens faste backlog: de første `backlog_n` tidsperioder er
        fuldt optaget uanset parternes belægningsgrader.
    b1 : float
        Rettens belægningsgrad efter backlog (sandsynlighed for at en tidsperiode er optaget).
    b2 : float
        Sagsøgers belægningsgrad.
    b3 : float
        Sagsøgtes belægningsgrad.
    """

    def __init__(self, backlog_n: int, b1: float, b2: float, b3: float):
        if not (0.0 <= b1 <= 1.0 and 0.0 <= b2 <= 1.0 and 0.0 <= b3 <= 1.0):
            raise ValueError("Belægningsgrader skal være i intervallet [0, 1].")
        if backlog_n < 0:
            raise ValueError("backlog_n må ikke være negativ.")
        self.backlog_n = backlog_n
        self.b1 = b1
        self.b2 = b2
        self.b3 = b3
        # Sandsynlighed for at alle tre parter er ledige på samme tidsperiode
        self.p_fri = (1 - b1) * (1 - b2) * (1 - b3)

    def __repr__(self):
        return (
            f"HovedforhandlingDistribution("
            f"backlog={self.backlog_n}, b1={self.b1}, b2={self.b2}, b3={self.b3})"
        )

    def sample(self, t=None, ind=None) -> float:
        """
        Returnerer tidsperiodeindekset (0-baseret) hvor sagen kan berammes.

        Tidsperioder 0 .. backlog_n-1 : altid blokeret (rettens backlog).
        Tidsperioder backlog_n .. ∞   : hver uafhængigt ledig med sandsynlighed p_fri.

        Minimumsværdien er backlog_n (første tidsperiode efter backlog).
        """
        if self.p_fri <= 0.0:
            return float("inf")

        # Geometrisk træk: antal ekstra tidsperioder ud over backlog.
        # np.random.geometric(p) returnerer nummeret på den første succes,
        # så vi trækker 1 fra for at få antal fejl inden første succes.
        ekstra_perioder = int(np.random.geometric(self.p_fri)) - 1
        return float(self.backlog_n + ekstra_perioder)


class HovedforhandlingScheduler:
    """
    Overordnet interface til berammingsmodellen.

    Parametre
    ---------
    backlog_n : int
        Antal tidsperioder der allerede er fuldt booket hos retten (de førstkommende).
    b1, b2, b3 : float
        Belægningsgrader for henholdsvis retten (efter backlog), sagsøger og sagsøgte.
    """

    def __init__(self, backlog_n: int, b1: float, b2: float, b3: float):
        self.backlog_n = backlog_n
        self.b1 = b1
        self.b2 = b2
        self.b3 = b3
        # Sandsynlighed for at alle tre parter er ledige på samme tidsperiode
        self.p_ledig = (1 - b1) * (1 - b2) * (1 - b3)

    # ------------------------------------------------------------------
    # Analytiske resultater
    # ------------------------------------------------------------------

    def forventet_tidsperiode(self) -> float:
        """
        Forventet tidsperiodeindeks for berammingen.

        E[X] = backlog_n + E[Geom(p_fri) - 1]
             = backlog_n + (1 - p_fri) / p_fri
        """
        if self.p_ledig <= 0:
            return float("inf")
        return self.backlog_n + (1 - self.p_ledig) / self.p_ledig

    def varians(self) -> float:
        """
        Var[X] = Var[Geom(p_fri)] = (1 - p_fri) / p_fri^2
        (backlog er deterministisk og bidrager ikke til variansen).
        """
        if self.p_ledig <= 0:
            return float("inf")
        return (1 - self.p_ledig) / (self.p_ledig ** 2)

    # ------------------------------------------------------------------
    # Simulation
    # ------------------------------------------------------------------

    def _create_network(self) -> ciw.Network:
        """Opretter Ciw-netværk til simulationen."""
        return ciw.create_network(
            arrival_distributions=[ciw.dists.Deterministic(1.0)],
            service_distributions=[
                HovedforhandlingDistribution(
                    backlog_n=self.backlog_n,
                    b1=self.b1,
                    b2=self.b2,
                    b3=self.b3,
                )
            ],
            number_of_servers=[1],
        )

    def simulate(self, antal_sager: int = 1000, seed: int = None) -> dict:
        """
        Kør Monte Carlo-simulation med Ciw.

        Indsamler servicetider via sim.get_all_records(), som indeholder
        afsluttede kunder — den korrekte måde at udtrække resultater fra Ciw.
        """
        if seed is not None:
            ciw.seed(seed)

        netvaerk = self._create_network()
        sim = ciw.Simulation(netvaerk)
        sim.simulate_until_max_customers(antal_sager)

        # Hent alle afsluttede sagsforløb
        poster = sim.get_all_records()
        servicetider = [p.service_time for p in poster]

        if not servicetider:
            raise ValueError("Ingen afsluttede poster fundet. Prøv at øge antal_sager.")

        tider = np.array(servicetider)
        return {
            "gennemsnit": float(np.mean(tider)),
            "std": float(np.std(tider)),
            "median": float(np.median(tider)),
            "p95": float(np.percentile(tider, 95)),
            "p99": float(np.percentile(tider, 99)),
            "max": float(np.max(tider)),
            "min": float(np.min(tider)),
            "antal": len(tider),
            "alle_tider": tider.tolist(),
        }

    def valider(self, simuleret_gennemsnit: float) -> dict:
        """Sammenligner simulationsresultat med analytisk løsning."""
        analytisk = self.forventet_tidsperiode()
        abs_fejl = abs(analytisk - simuleret_gennemsnit)
        return {
            "analytisk_forventet_tidsperiode": analytisk,
            "simuleret_gennemsnit": simuleret_gennemsnit,
            "absolut_fejl": abs_fejl,
            "relativ_fejl": abs_fejl / analytisk if analytisk > 0 else 0.0,
        }


# ----------------------------------------------------------------------
# Hjælpefunktion
# ----------------------------------------------------------------------

def analyser(
    backlog_n: int,
    b1: float,
    b2: float,
    b3: float,
    antal: int = 10_000,
    seed: int = 42,
) -> dict:
    """
    Fuld analyse for givne backlog- og belægningsværdier.
    Returnerer analytiske tal, simulationsstatistik og validering.
    """
    scheduler = HovedforhandlingScheduler(backlog_n=backlog_n, b1=b1, b2=b2, b3=b3)

    sim_resultater = scheduler.simulate(antal_sager=antal, seed=seed)

    return {
        "parametre": {
            "backlog_n": backlog_n,
            "b1": b1,
            "b2": b2,
            "b3": b3,
            "p_fri": scheduler.p_ledig,
        },
        "analytisk": {
            "forventet_tidsperiode": scheduler.forventet_tidsperiode(),
            "varians": scheduler.varians(),
            "std_afvigelse": scheduler.varians() ** 0.5,
        },
        "simulation": sim_resultater,
        "validering": scheduler.valider(sim_resultater["gennemsnit"]),
    }


# ----------------------------------------------------------------------
# Eksempel
# ----------------------------------------------------------------------

if __name__ == "__main__":
    resultater = analyser(backlog_n=200, b1=0.75, b2=0.75, b3=0.75, antal=10, seed=42)

    p = resultater["parametre"]
    a = resultater["analytisk"]
    v = resultater["validering"]

    print(f"Parametre: backlog={p['backlog_n']}, b1={p['b1']}, b2={p['b2']}, b3={p['b3']}")
    print(f"  p_fri (alle tre parter ledige) = {p['p_fri']:.4f}")
    print()
    print(f"Analytisk forventet tidsperiode : {a['forventet_tidsperiode']:.2f}")
    print(f"Analytisk std-afvigelse         : {a['std_afvigelse']:.2f}")
    print()
    print(f"Simuleret gennemsnit            : {v['simuleret_gennemsnit']:.2f}")
    print(f"Absolut fejl                    : {v['absolut_fejl']:.4f}")
    print(f"Relativ fejl                    : {v['relativ_fejl']*100:.2f}%")
