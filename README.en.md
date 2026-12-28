# Structura · Load Path Studio

[Guía en español](README.md)

Edit a 2D truss and follow the forces from a loaded joint to the supports. Switch to English with **EN**. The browser handles planar trusses. The Python library and CLI also handle planar frames.

**For education only.** Do not use this simulator for professional design, structural approval or safety decisions.

## Static export for Vercel

[Hosting assessment, release checklist and Phase 2 estimates](docs/vercel.md). Use the repository root so Next.js can read `ejemplos/`. The export uses Node 24.x, Rust 1.90.0 and `wasm32-unknown-unknown`. The browser runs the solver. Once published, the site can run with your computer off.

```bash
npm --prefix web ci --include=dev
npm run build:static
STRUCTURA_STATIC=1 npm --prefix web test
```

Playwright needs Chromium and Python 3 to serve `web/out` locally. Install the browser with `cd web && npx playwright install chromium` in a separate shell from the repository root. The export only builds files. Publication requires explicit approval. Browser storage belongs to each origin, so export your JSON before switching domains.

## Run locally

Use Node 24, npm and rustup on Linux, macOS or WSL. From the project root run

```bash
rustup toolchain install 1.90.0 --profile minimal --target wasm32-unknown-unknown
export RUSTUP_TOOLCHAIN=1.90.0
cd web
npm ci
npm run build
npm start
```

Open [127.0.0.1:3000](http://127.0.0.1:3000). For development use `npm run dev` after installation. Both modes package the WebAssembly binary. Rebuild it with `npm run wasm` and refresh after Rust changes. The app needs no Python runtime or calculation server. Deployment remains with Santiago.

## Try the Warren bridge

1. Choose **Warren bridge** from the title menu. Under **Reactions**, A and E each carry 30 kN. Select G and change **Fy** to −40 kN. Press Enter or leave the field. The new reactions are 42.5 and 37.5 kN. Taking moments about A gives an extra 20 × 4.5 / 12 = 7.5 kN at E.
2. Drag joints in 0.1 m steps or type coordinates. Pan on the background and use the fit button to reset. The properties selector works even where labels overlap. Arrows have schematic lengths and show direction with magnitude in kN. The dashed line in **Deformed** is the original geometry. The displayed multiplier amplifies motion.
3. Choose **Triangle**, set B to **Free** and check the missing-restraint message. Results disappear. Undo the change. **New** starts with one joint. Add nodes, assign restraints and connect members using their endpoint selectors. Deleting a node removes its loads, restraint and attached members.

## Model and units

[Example JSON](ejemplos/triangular.json) · [Executable contract](web/app/model.ts) · [Rust source](web/engine/src/lib.rs)

Import accepts a strict subset of the Python truss format. IDs are unique within the node or member list and contain 1–32 letters, digits or characters from `_.-`. Use strings. Frame properties are rejected.

| List | JSON | Editor |
|---|---|---|
| `nodes` | `id`, `x`, `y` in m, up to ±100,000 | m, displacements in mm |
| `bars` | `id`, `i`, `j`, `E` in Pa, `A` in m², optional `allowable` in Pa | GPa, mm² and MPa |
| `supports` | One per restrained `node`. A `type` of `fijo` fixes both axes. `rodillo_x` or `rodillo_y` fixes the named axis | Reactions in kN |
| `loads` | Optional. `node`, `fx`, `fy` in N, up to ±10¹² each. Omitted components default to zero | Net load in kN |

A `rodillo` with `direction` set to `x` or `y` is normalized on import. Editing replaces the net load at a joint. Limits are 1–150 nodes, 500 members, 500 loads and 1 MiB. E and allowable stress range from 1 to 10¹⁵ Pa, A from 10⁻¹⁰ to 100 m². Length must exceed 10⁻⁹ m. Incomplete models can be saved before they are stable.

**Export** downloads SI JSON. The last validated model stays in the origin's local storage. Undo keeps 30 edits in memory. Export before clearing browser data or switching tabs. If recovery fails, the unreadable copy stays until the first edit. If another tab has written changes, export your work and reload.

## Method and limitations

Next.js and TypeScript validate the model and draw SVG. A [dedicated worker](web/public/worker.mjs) loads local WASM once. The [adapter](web/public/solve.mjs) transfers UTF-8 JSON. Request IDs prevent old answers from replacing new ones. Rust returns X/Y pairs in node order for `u` (m) and `r` (N), plus `axial` in member order (N), or an error.

For a straight pin-jointed member, let (c, s) = (Δx, Δy)/L and t = [−c, −s, c, s]. Extension is t·uₑ. Hooke's law gives N = (EA/L)t·uₑ. Projecting back onto nodal directions gives kₑ = (EA/L)tᵀt. Assemble K, set restrained translations to zero and solve Kff·uf = Ff with diagonally scaled Cholesky. Reactions come from Ku − F.

Blue means positive tension, red negative compression. Stress is N/A. Utilization |N|/(A·allowable) is shown only when allowable stress is specified. At 100% the member reaches that input stress. Linear elasticity, small displacements and static nodal loads apply. Buckling, connection strength, code checks, 3D and nonlinear behavior are outside scope.

The solver rejects empty member lists, insufficient restraints and mechanisms. It requires a successful Cholesky factorization of Kff − 10⁻⁸‖Kff‖∞ I. The maximum absolute row sum is conservative near the singular-value cutoff used by Python. Scaled pivots ≤ 10⁻¹⁰ also stop the solve. Free residuals must stay within 10⁻⁷ max(1 N, ‖F‖∞).

## Reproduce the checks

After building, start in the project root with Python 3.12 on Linux and the same Rust toolchain. Playwright starts the production app on port 3142. Alternatively use an installed browser with `CHROMIUM_PATH=/usr/bin/chromium npm test` inside `web/`.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]" openseespy==3.8.0.0
.venv/bin/python -m pytest -q
.venv/bin/structura solve ejemplos/triangular.json
cargo test --locked --manifest-path web/engine/Cargo.toml
OPENBLAS_NUM_THREADS=1 .venv/bin/python web/tests/validate.py
cd web
npm run check
npx playwright install chromium
npm test
npm run bench
```

If Git cannot hard-link the local clone in the guard test, point `TMPDIR` at a temporary directory on the repository volume. [Studio CI](.github/workflows/studio.yml) repeats the browser checks alongside the existing Python workflow.

[Validation](web/tests/validate.py) builds independent OpenSeesPy Truss elements with Elastic materials and a linear static analysis. The triangle, Pratt and indeterminate truss plus three braced grids are compared component by component with both OpenSeesPy and Python. Tolerance is 10⁻⁶ |reference| plus 10⁻¹⁰ m or 10⁻⁸ N. Maximum absolute differences across six models were 2.53 × 10⁻¹⁷ m and 5.98 × 10⁻¹⁰ N against OpenSeesPy, and 2.34 × 10⁻¹⁷ m and 6.02 × 10⁻¹⁰ N against Python.

[Benchmark](web/tests/bench.mjs) on Linux x64, Intel Xeon Platinum 8573C, two available CPUs, Node 24.22.3 and Rust 1.90.0 release. Each grid has top-edge loads. After 30 warmups, take ranks 100 and 190 of 200 sorted `performance.now()` samples. Times include JSON and memory copies through the loaded WASM solver. They exclude startup, worker messaging and rendering. Hardware and system load affect these results.

| Nodes | Members | Median (ms) | p95 (ms) |
|---:|---:|---:|---:|
| 16 | 33 | 0.124 | 0.498 |
| 49 | 120 | 0.620 | 1.331 |
| 100 | 250 | 3.385 | 5.357 |
