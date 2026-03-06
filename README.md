# Domstolsventetider

Vi bruger køteori til at undersøge ventetiderne ved domstolene.

I første omgang opvarmningsøvelser med de indgående teknologier og en simpel model. 

## Forudsætninger
- Python 3.14
- `uv`
- `marimo`
- `cwi`

## Kvikstart

Start GUI:

```PowerShell
uv run marimo edit --watch notebooks/simulation.py
```

```PowerShell
uv run pytest
```

Kodeformattering:
```PowerShell
uv run ruff format src notebooks
```
