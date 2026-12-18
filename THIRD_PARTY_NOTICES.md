# Third-Party Notices

Math Notes is licensed under the MIT License (see `LICENSE`). This repository bundles or references the following third-party components under their own licenses.

## iA Writer Mono Fonts

This repository includes the `iA Writer Mono` web font files (`public/fonts/iAWriterMonoS-*.woff2`) and their license text (`public/fonts/iA-Writer-Mono-LICENSE.md`).

- **Copyright:** Copyright © 2018 Information Architects Inc. (based on IBM Plex Typeface, Copyright © 2017 IBM Corp.)
- **License:** SIL Open Font License, Version 1.1 (OFL-1.1)
- **License File:** `public/fonts/iA-Writer-Mono-LICENSE.md`
- **Project URL:** https://github.com/iaolo/iA-Fonts

## Frontend JavaScript Dependencies

Installed via `npm install` from `package.json` (not vendored in this repository):

- **React & React DOM** — MIT License
- **Vite & @vitejs/plugin-react** — MIT License
- **TypeScript** — Apache-2.0 License
- **mathjs** — Apache-2.0 License
- **nerdamer** — MIT License
- **ml-matrix** — MIT License
- **simple-statistics** — ISC License
- **d3-delaunay** — ISC License
- **fft.js** — MIT License
- **javascript-lp-solver** — Unlicense
- **lucide-react** — ISC License
- **super-hover** — MIT License
- **Vitest, jsdom, Testing Library** (dev dependencies) — MIT License

## Optional Python Science Backend (`server-science/`)

The optional scientific compute server lists third-party Python packages in `server-science/requirements.txt` (installed by the user into a local virtual environment, not vendored in this repository), including FastAPI, Uvicorn, NumPy, SciPy, SymPy, PyTorch, JAX, scikit-learn, statsmodels, NetworkX, Numba, CVXPY, OR-Tools, Pyomo, PuLP, Z3, Galois, mpmath, pandas, Polars, Astropy, Shapely, Control, FilterPy, hmmlearn, pgmpy, scikit-fem, meshio, and CasADi (LGPL-3.0). Each package remains subject to its respective license.
