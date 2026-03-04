import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import sys
    from pathlib import Path

    # Add src to path (alternatively use relative imports after uv add -e .)
    #sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

    from domstolsventetider.hovedforhandling import HovedforhandlingScheduler

    return HovedforhandlingScheduler, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Fastlæggelse af hovedforhandling med tre parter

    Tre parter ønsker at fastlægge dato for hovedforhandlingen.
    Hver part har en belægningsgrad $b_n$ der angiver sandsynligheden
    for at en mulig tidsperiode (typisk en hel retsdag) allerede er belagt.
    Vi ønsker at finde den første mulige retsdag, hvor alle tre parter har mulighed for at deltage.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Analytisk løsning
    Der er tale om en geometrisk fordeling med sandsynlighederne $b_1$, $b_2$ og $b_3$.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Forudsætninger
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    backlog_slider = mo.ui.slider(
        0.0,300,
        step=10,
        value=200,
        label="Rettens mindste ventetid (backlog)"
    )
    mo.hstack([backlog_slider])
    return (backlog_slider,)


@app.cell(hide_code=True)
def _(backlog_slider, mo):
    backlog_n = int(backlog_slider.value)
    mo.md(f"""
    Mindste ventetid (antal tidsperioder):

    |Rettens backlog|
    |-------|
    |{backlog_n}|
    """)
    return (backlog_n,)


@app.cell(hide_code=True)
def _(mo):
    partsnavne = ["Retten", "Sagsøger", "Sagsøgte"]
    sliders = mo.ui.array(
        [
            mo.ui.slider(
                0.0,
                0.95,
                step=0.05,
                value=0.75,
                label=f"Belægningsgrad {partsnavne[0]} ($b_1$)",
            ),
            mo.ui.slider(
                0.0,
                0.95,
                step=0.05,
                value=0.75,
                label=f"Belægningsgrad {partsnavne[1]} ($b_2$)",
            ),
            mo.ui.slider(
                0.0,
                0.95,
                step=0.05,
                value=0.75,
                label=f"Belægningsgrad {partsnavne[2]} ($b_3$)",
            ),
        ]
    )

    mo.hstack(sliders)
    return partsnavne, sliders


@app.cell(hide_code=True)
def _(mo, partsnavne, sliders):
    b1, b2, b3 = [s.value for s in sliders]
    mo.md(f"""
    | Part | Belægningsgrad | Værdi |
    |--------|---------|-------|
    | {partsnavne[0]} | $b_1$ | {b1:.2f} |
    | {partsnavne[1]} | $b_2$ | {b2:.2f} |
    | {partsnavne[2]} | $b_3$ | {b3:.2f} |
    """)
    return b1, b2, b3


@app.cell(hide_code=True)
def _(b1, b2, b3, mo):
    p_all_kan = (1 - b1) * (1 - b2) * (1 - b3)
    expected_slots = (1 - p_all_kan) / p_all_kan if p_all_kan > 0 else float("inf")

    mo.md(f"""
    | Nøgletal | Formel | Værdi |
    |--------|---------|-------|
    | $P(\\text{{alle kan}})$ | $\\prod(1-b_i)$ | {p_all_kan:.2f} |
    | $E[W]$ | $(1-p)/p$ | {expected_slots:.2f} tidsperioder |
    | $Var(W)$ | $(1-p)/p^2$ | {(1 - p_all_kan) / (p_all_kan**2):.2f} |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Monte Carlo simulation
    """)
    return


@app.cell
def _(HovedforhandlingScheduler, b1, b2, b3, backlog_n):
    scheduler = HovedforhandlingScheduler(backlog_n, b1, b2, b3)
    results = scheduler.simulate(antal_sager=100, seed=1)
    return (results,)


@app.cell(hide_code=True)
def _(mo, results):
    mo.md(f"""
    ### Ventetider
    I antal tidsperioder (arbejdsdage).

    | Nøgletal | Værdi |
    |--------|---------|
    | Gennemsnit | {results["gennemsnit"]:.1f} |
    | Median| {results["median"]:.1f}  |
    | $P_{{95}}$ | {results["p95"]:.1f}  |
    | $P_{{99}}$ | {results["p99"]:.1f}  |
    """)
    return


@app.cell
def _(HovedforhandlingScheduler):
    import numpy as np
    import altair as alt
    import polars as pl

    bs = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85]
    gns = []
    p95s = []
    n = 100
    for b in bs:
        scheduler = HovedforhandlingScheduler(0, b, b, b)
        r = scheduler.simulate(antal_sager=n, seed=1)
        gns.append(r['gennemsnit'])
        p95s.append(r['p95'])

    df = pl.DataFrame({
        'b': bs,
        'gns': gns,
        'p95': p95s
    })
    return alt, df


@app.cell
def _(alt, df, mo):

    # 2. Create the Altair chart using the Polars DataFrame
    _chart = alt.Chart(df).mark_line().encode(
        x=alt.X('b:Q', axis=alt.Axis(format='%'), title='Belægningsgrad (alle)'),
        y=alt.Y('p95:Q', title='P 95')
    ).properties(
        title='Ventetiderne stiger når belægningsgraderne stiger',
        width=600,
        height=400
    )

    mo.ui.altair_chart(_chart)
    return


if __name__ == "__main__":
    app.run()
