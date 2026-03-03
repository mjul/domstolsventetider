import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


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
                label=f"Belægningsgrad {partsnavne[0]} ($u_1$)",
            ),
            mo.ui.slider(
                0.0,
                0.95,
                step=0.05,
                value=0.75,
                label=f"Belægningsgrad {partsnavne[1]} ($u_2$)",
            ),
            mo.ui.slider(
                0.0,
                0.95,
                step=0.05,
                value=0.75,
                label=f"Belægningsgrad {partsnavne[2]} ($u_3$)",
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
    | Nøgletal | Formål | Værdi |
    |--------|---------|-------|
    | $P(alle kan)$ | $\prod(1-b_i)$ | {p_all_kan:.2f} |
    | $E[W]$ | $(1-p)/p$ | {expected_slots:.2f} tidsperioder |
    | $Var(W)$ | $(1-p)/p^2$ | {(1 - p_all_kan) / (p_all_kan**2):.2f} |
    """)
    return


if __name__ == "__main__":
    app.run()
