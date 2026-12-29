# Hosting assessment and release checklist

[Spanish README](../README.md) · [English README](../README.en.md)

## Decision for Phase 1

Serve the static Next.js export from Vercel's CDN. A visitor downloads the page, scripts, fonts, worker and WebAssembly. Edits and recalculation run locally. After publication, availability depends on Vercel and the visitor's browser and connection. The developer's computer can be off. Visitors need no account. Publishing requires a Vercel account. There is no Python service, database, API key, custom domain or background job to maintain.

The baseline is `aa324357aeece62f0f56716d08758ee1ea8077ec` (PR #16). The single App Router page imports three examples from outside `web/`. The Rust tests also use repository fixtures. Keep the **repository root** as the Vercel root. Changing it to `web` would make access depend on an extra project setting. The root package selects Node 24.x. The install command in `vercel.json` uses the existing web lockfile. No second dependency tree is needed.

### Cost and constraints

For qualifying personal or noncommercial use, budget **USD 0/month** on [Hobby](https://vercel.com/docs/plans/hobby) with an included HTTPS `.vercel.app` domain. Check [terms §4](https://vercel.com/legal/terms) and [fair use](https://vercel.com/docs/limits/fair-use-guidelines) before launch. The listed 100 GB of fast transfer is one of several limits. A hypothetical 10,000 cold visits at 1 MB each use roughly 10 GB before overhead. This is a sizing example, not a traffic forecast. Repeat calculations do not fetch the solver again. Check requests, transfer and builds in Usage. Exceeding Hobby allowances may interrupt availability. For commercial use or higher limits, [Pro](https://vercel.com/docs/plans/pro) starts at USD 20/month plus applicable usage, seats and taxes. No plan change is part of this work.

Only fingerprinted Next assets get a one-year immutable cache. The WASM keeps its stable path and revalidates so an old engine is not pinned across releases. The worker and adapter retain default revalidation. The Rust release strips symbols and remaps local Cargo paths. Browser data is origin-specific. Export JSON before changing domains, browser profiles or devices. A public site URL opens the app, not the sender's saved project.

### Rebuild locally

Use Node.js 24.x with npm, Bash and Python 3 for the static test server. The Linux x64 and arm64 bootstrap uses curl and sha256sum. It verifies a pinned rustup installer when rustup is absent. On other hosts install rustup first. Builds require access to the npm, Rust and Cargo registries. The application itself uses local assets.

```bash
npm --prefix web ci --include=dev
npm run build:static
npm --prefix web run check
cd web
npx playwright install chromium
STUDIO_SHOTS=../screenshots STRUCTURA_STATIC=1 npm test
```

With Chromium already installed, skip its download and set `CHROMIUM_PATH` to its executable. Omit `STUDIO_SHOTS` to skip screenshots. The test command starts a loopback server on port 3142 serving only `web/out`. For manual inspection from the root use `python3 -m http.server 3142 --bind 127.0.0.1 --directory web/out`. Do not open the HTML over `file://`. A regular `npm run build` in `web` restores the Next server build for `npm start`. Local development still uses `npm run dev` in `web`.

### Release gate

No remote action is required to prepare or test this branch. Only after explicit publication approval:

1. Review the branch and approved commit. A Git connection can trigger deployments on push. Check existing integrations before connecting or pushing. Avoid automatic production publication during review.
2. Use the [project settings](https://vercel.com/docs/project-configuration/vercel-json) in the root `vercel.json`. Select **Other**, root `.`, Node **24.x**, installation `npm --prefix web ci --include=dev`, build `npm run build:static`, output `web/out`. Keep the Python package, Rust sources, tests, private files and build caches outside the served directory.
3. Review a preview before approving production. Verify browser requests for `/worker.mjs`, `/solve.mjs` and `/structura.wasm` return the right assets over HTTPS. Check the binary MIME type `application/wasm`, caching and absence of redirects to a login or HTML fallback. Verify examples, language, themes, reload, export and the Warren checks below. If a release fails, retain or restore the last verified deployment.
4. After production approval, check the stable production URL in a signed-out browser and on a separate network. Verify public access without exposing protected previews. Record the URL and deployed commit. No paid plan or custom domain is needed for this check.

### Acceptance case

In English, set Warren node G's Fy from −20 to −40 kN. Expect A and E vertical reactions of 42.5 and 37.5 kN. Their sum balances 80 kN. The Members table gives BC +62.02 kN and GH −57.69 kN. The diagram rounds to one decimal. Under Deformed, read Uy of C as −5.3953 mm from Displacements. Utilization shows 41.3% and 38.5% for BC and GH with the preset area and allowable stress. These are educational results.

## Phase 2 assessment only

The simplest sequence is more teaching examples, printable reports and small share links first. Add server state only when users need durable project access or the frame solver. The estimates below are engineering planning ranges for one developer familiar with the code, including basic tests and bilingual UI. They exclude certification, ongoing support and vendor fees. They are not quotes.

| Capability | Feasibility and proposed boundary | Work and cost drivers |
|---|---|---|
| Examples and learning | High. Reuse versioned JSON fixtures and translated lessons. Require a closed-form check or independent comparison, units, accessible labels and a reproducible exercise per example. Lazy-load a larger catalog. | 2–4 days for a first small pack. Static storage and transfer only. |
| Engineering PDFs | High for a browser-generated educational report. Start with a print stylesheet, paginated tables and vector diagrams. Include inputs, solver version, units, signs, scale, assumptions, limitations and failure states. Check both locales and page sizes. | 3–6 days. Browser Save as PDF needs no hosting service. Identical rendering across browsers or digitally signed reports would require separate design. |
| Simulation links | High for small, public snapshots. Version and compress a validated model into a URL fragment. Limit encoded and decoded sizes, validate before replacing local work and recompute results. Warn about browser history and forwarding. Fall back to JSON for large models. | 3–5 days. No database for fragments. Revocation, expiry, private ACLs or short IDs require stored snapshots, opaque tokens, quotas and deletion controls. |
| Optional accounts and cloud projects | Moderate. Keep guest editing. Add managed identity plus PostgreSQL with per-owner access policies, immutable revisions, migration of the local draft by consent, optimistic locking, backups, export and deletion. Test access isolation and conflicts before launch. Never put privileged credentials in the client. | 2–4 weeks. A small pilot may fit free quotas. Budget separately for active users, email, storage, backups, egress and recovery. Provider, retention and data region remain open. |
| Python beams and frames | Moderate. Expose the existing Python package through a bounded, versioned calculation endpoint. A beam is a planar frame member with inertia. Extend the editor for rotations, inertia, distributed loads, moments and releases. Return end forces with explicit signs. Keep the browser worker for trusses. | 3–6 weeks including UI, validation and numerical regression. Prototype NumPy on [Vercel Python Functions](https://vercel.com/docs/functions/runtimes/python) and check [bundle, duration and payload limits](https://vercel.com/docs/functions/limitations). Benchmark cold starts, memory and solve time. Compute, requests and transfer are metered beyond allowances. Consider a separate service only if measurements justify it. |

For Python, keep OpenSeesPy in validation. Limit degrees of freedom and request rates, cancel stale responses and avoid logging models. Retest analytical beam cases, releases, singularities and agreement with the CLI before accepting a hosted API. For all online features, decide who may access models, retention and a monthly spending cap before selecting any paid service. Phase 1 enables none of these features.
