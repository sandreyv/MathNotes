<p align="center">
  <img src="mac-app/AppIcon-1024.png" width="128" height="128" alt="Math Notes">
</p>

<h1 align="center">Math Notes</h1>

<p align="center">
  An offline mathematical notepad, live graphing canvas, and 1,192-topic interactive library for macOS and the web.
</p>

## Features

- **Live formula editor and graphing canvas** — write explicit functions (`y = x^2 - 3`), implicit equations (`x^2 + y^2 = 9`), polar and parametric curves, inequalities, vector and scalar fields, calculus helpers (`tangent`, `integral`, `derivative`), probability distributions, and geometric constructions (`point`, `segment`, `triangle`, `circle`, `polygon`).
- **Built-in interactive math library** — 1,192 runnable examples across 298 topic groups covering 57 areas of mathematics, organized from introductory foundations through university and research topics with plain-English topic guides.
- **100% offline core** — all parsing, symbolic manipulation, numeric evaluation, plotting, and note persistence run locally in the browser or native macOS app with zero external requests.
- **Lightweight native macOS app** — a single-file Swift/WebKit shell (`mac-app/main.swift`) bundling the web app over a custom `mathnotes://` scheme (~2 MB, no Electron), with native menus, keyboard shortcuts, zoom memory, light/dark title bar synchronization, and automated GUI self-tests.
- **Optional Python Science workbench** — connect the included FastAPI backend (`server-science/`) to unlock 311 advanced scientific computing methods (Groebner bases, SAT/SMT via Z3, symbolic/numeric PDEs, signal processing, control theory, optimization, statistics, and machine learning), each paired with a ready-to-run JSON payload and plain-English guide.

## Requirements

- **Web app:** Node.js 20+ and npm
- **macOS app:** macOS 13.0 (Ventura) or later and Xcode Command Line Tools (`swiftc`, `codesign`, `iconutil`)
- **Icon regeneration (optional):** Python 3 with Pillow (`pip install pillow`) — a prebuilt `mac-app/AppIcon.icns` is included
- **Science backend (optional):** Python 3.11+

## Quick Start

### Run in the Browser

```bash
npm install
npm run dev
```

Open `http://127.0.0.1:5180` in your browser.

### Build and Test the Native macOS App

```bash
npm install
npm run build:mac
```

`mac-app/build.sh` compiles the Vite bundle, builds and signs `mac-app/build/Math Notes.app`, runs all automated GUI and persistence self-tests against an ephemeral local mock Science server, and verifies the code signature.

To install the verified bundle directly into `/Applications/Math Notes.app`:

```bash
bash mac-app/build.sh --install
```

Build options:

- `--install` — copy the built app into `/Applications/Math Notes.app` (moves any existing copy to `~/.Trash`)
- `--web <dir>` — bundle an already-built Vite output directory
- `--skip-selftest` — skip GUI self-tests (useful in headless CI)
- `CODESIGN_IDENTITY` — code signing identity passed to `codesign` (defaults to `-` ad-hoc signing)

## Optional Science Backend (`server-science/`)

Core notepad, graphing, and library features work completely offline. To enable the **Science** workbench locally:

```bash
./server-science/install.sh
./.venv-science/bin/uvicorn --app-dir server-science server_science_api:app --host 127.0.0.1 --port 8472
```

Both the Vite dev server and the macOS app point to `http://127.0.0.1:8472` by default.

### Configuration

- **Web dev proxy:** set `VITE_SCIENCE_API_TARGET` before running `npm run dev` (default: `http://127.0.0.1:8472`).
- **macOS app:** set `MATH_NOTES_SCIENCE_URL` in the environment, or persist a custom server URL via `defaults`:

```bash
defaults write local.mathnotes.app scienceServerURL "http://127.0.0.1:8472"
```

## Tests

```bash
npm test          # Run Vitest unit & UI test suite
npm run build     # TypeScript check + production Vite bundle
```

For the optional Python Science server:

```bash
./.venv-science/bin/pytest server-science/test_api.py
```

## Third-Party Notices

Bundled fonts (`iA Writer Mono`, SIL OFL 1.1) and runtime library licenses are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

MIT — see [LICENSE](LICENSE).
