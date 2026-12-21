# galactic

[![CircleCI](https://dl.circleci.com/status-badge/img/gh/Jurph/galactic/tree/main.svg?style=shield)](https://dl.circleci.com/status-badge/redirect/gh/Jurph/galactic/tree/main)
[![codecov](https://codecov.io/gh/Jurph/galactic/graph/badge.svg)](https://codecov.io/gh/Jurph/galactic)

Procedural star systems where physics comes first. A star's mass, age and metallicity, and a planet's
distance from it, set everything else: what the planet is made of, whether it keeps an atmosphere,
where its oceans and ice caps lie, what hit it over billions of years, which moons it captured, and
how its rings darken with age. A browser front end draws the results in the style of 1990s
pre-rendered space games: dithered, palette-limited, ray-traced per pixel.

The galaxy is the Milky Way at full size: 10,848 catalog stars—including the complete 25 pc census and
4,848 exoplanet hosts—at measured positions, with the rest generated on demand. About 10¹¹ stars remain
addressable, and the same star always has the same planets. Systems you open are cached locally.
Some generated stars have no modeled planets. For Kepler-like hosts, generation draws whether they
have an inner system and how many planets it contains, then uses host-specific grids for sizes.
F/G/K inner systems with multiple planets use a Kepler-calibrated first-period distribution.
Stellar tidal locking accounts for host mass.
Cold planets are drawn separately from radial-velocity rates: HARPS for M-dwarf hosts and the California
Legacy Survey for F/G/K giants. Neither survey measures all planets at all separations.
Generated eccentricities depend on size for Kepler-like planets inside the calibrated domain; cold
RV planets use a broader fit. Neither draw enforces long-term stability between planets.

- **How generation works, step by step, with references:** [`GENERATION.md`](GENERATION.md)
- **Every source the code cites, numbered:** [`bibliography.md`](bibliography.md)
- **The dependency graph between generated values** (open in [yEd](https://www.yworks.com/products/yed)):
  [`generation-graph.graphml`](generation-graph.graphml)
- **Open feature work and design notes:** [`TODO.md`](TODO.md)
- **Generation steps still looking for a scientific source:** [`SCIENCE-TODO.md`](SCIENCE-TODO.md)
- **Priors no source states yet, ranked by how much they cascade:** [`MODELING-TODO.md`](MODELING-TODO.md)
- **In-progress science research (unreviewed drafts, scores, candidate sources):** [`docs/research/`](docs/research/)
- **Plan for real stars and their known exoplanets:** [`REAL-STARS.md`](REAL-STARS.md)

## The views

All four pages live in `prototypes/` and share one renderer (`render-core.js`). With the local server
running they see every system the galaxy can make; opened as plain files they show the catalog
examples only.

| Page | What it is for |
|---|---|
| **Galaxy chart** (`galaxy-view.html`) | The Milky Way, from the whole disk down to the stars around one point. Zoom, tilt and pan; click a star for its card. *Explore nearby* generates the closest unexplored systems a few at a time and lights up the ones with notable worlds (liquid water, rings, captured moons, molten surfaces, abiotic oxygen). From a star card: **Enter system** or **Browse worlds**. |
| **System Browser** (`system-browser.html`) | Choosing where to go. The left panel (drag its edge to resize) searches and filters every explored system by name, star class, features, distance from Sol, planet count and age. The **Planet Finder** tab searches individual worlds by gravity (e.g. 1 g ± 15%), atmosphere and water. The right side shows a system's worlds and a brief for the selected one: body type, life, landing, environment, solar day and seasons, physical characteristics, surface, giant interiors, age and history. |
| **System View** (`system-view.html`) | The orrery: planets and moons on their real (log-compressed) orbits, clickable for a terminal-style card. |
| **Planet Sandbox** (`planet-sandbox-v2.html`) | The rendering workbench: every art-direction knob (pixel pipeline, camera, terrain noise, clouds, rings, palettes), a raw model readout, debug layers and GIF export. Physics never comes from the knobs. |

Every page links to the others with the current system and body carried along.

### Naming systems and worlds

With the server running, the System Browser's brief has **Name this system** (on the star) and
**Name this body** (on any planet, belt or moon). Names are stored in the atlas, in a `names` table
that rebuilds and regeneration never touch, and every view shows them.

- A body's generated designation (`GX 824+0+0-0 c`, or `Earth`) never changes; links and searches keep
  working, and the brief shows it beside a given name.
- **Set names for child objects** (on by default) names everything below as you save: name a star
  *Huabian* and its planets become *Huabian I, II, …* in orbital order (belts: *Huabian Belt*), their
  moons lettered from the inside out (the third planet's fourth moon is *Huabian III d*). These are
  stored names like any other, so you can rename the star *Huabian's Star* later with the box unticked
  and the planets stay *Huabian I, …*, and you can rename each one.
- Propagation skips children that already have a name; tick **Overwrite names on child objects** to
  replace them too. Moons of a planet that kept its name are named after that name. Real catalog names
  (Earth, the Moon) are never replaced.
- **Use default name** removes a body's name and leaves the names below it; saving an empty name does
  the same. An unnamed body shows its designation.
- System dropdowns (System View, Sandbox) list a system under its star's given name, and only that:
  a system whose star is unnamed keeps its designation, however many of its planets have names.

The same rules serve a future procedural naming engine through `galactic.names.name_body` (source
`procedural`): it can never replace a name a person gave unless told to (`override_user`). The HTTP API
is `GET /api/names/<system>` and `POST /api/names/<system>` with `{"body", "name", "set_children",
"overwrite_children", "source", "override_user"}`; `GET /api/star-names` lists named stars by system.

## Install and run

You need **Python 3.11 or newer** and **[uv](https://docs.astral.sh/uv/)**, a fast Python project
manager. Nothing else: the project has no runtime dependencies.

1. **Install uv** (once):
   - Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
   - or, with an existing Python: `pip install uv`
2. **Get the code** and enter the folder:
   ```
   git clone <repository-url> galactic
   cd galactic
   ```
3. **Set up the environment** (creates `.venv/`, installs pytest for the tests):
   ```
   uv sync --group dev
   ```
4. **Start the local server:**
   ```
   uv run python -m galactic.serve
   ```
   It prints `galactic: http://127.0.0.1:8765/galaxy-view.html`. Open that address in a browser.
   Leave the terminal open while you explore; `Ctrl+C` stops the server.

The first page load compiles the planet shader, which takes a few seconds once per browser. The first
time you open a system it is generated (tens of milliseconds) and saved in
`data/atlas-milky-way-20250607.sqlite`; after that it loads from the atlas. The atlas grows by
about 12 KB per explored system (about 250 MB for 20,000 systems).

**Without the server**, double-click `prototypes/system-browser.html` (or any other page) to browse
the bundled examples: the Solar System, TRAPPIST-1, two showcase systems and one generated system per
star class.

### Server options

```
uv run python -m galactic.serve [--port 8765] [--workers N] [--atlas PATH] [--no-refresh]
```

The server keeps the atlas on the current generator by itself. It runs under a small supervisor that
watches the generator code and the real-star tables. When they change and then stay unchanged for
10 seconds, the supervisor checks that the new code imports and builds a system, then restarts the
server (about a second offline; running discovery searches stop). The server regenerates every
out-of-date system in the background whenever no page has called it for 3 seconds. An edit that does
not build yet leaves the running server alone until the next change.

- `--port` — the port to listen on. If another program already holds it, the server stops with an
  error; pick another port.
- `--workers` — processes used to generate systems in parallel.
- `--atlas` — use a different atlas file (handy for experiments).
- `--no-refresh` — serve directly: no supervisor and no background regeneration. Out-of-date systems
  are still regenerated when you open them, but the library and Planet Finder keep showing their old
  versions until `galactic.rebuild` runs.

## Command-line tools

All run from the project folder with `uv run python -m galactic.<tool>`.

| Command | What it does |
|---|---|
| `galactic.serve` | The local server behind the browser views (above). |
| `galactic.find <preset>` | Finds the nearest systems matching a preset and caches them. Presets: `earth-like`, `habitable`, `magma`, `ringed-giant`, `triton`, `oxygen-desert`, `interesting` (ranked by rarity). Options: `--count`, `--radius-pc`, `--near "GX 828+0+2-17"` or `--near x,y,z`, `--export file.js`, `--list`. |
| `galactic.exam [--draws 200] [--out report.md]` | The **Sol exam**: generates Solar System planets and major moons from scratch and grades likeness. Temperature is graded for planets only. The committed report is `reports/sol-exam.md`. |
| `galactic.real_exam [--out report.md]` | Reproduces all 6,455 committed exoplanets, verifies every supplied mass, radius and orbit value, and reports minimum-mass reclassification. The committed report is `reports/real-planets-exam.md`. |
| `galactic.export prototypes/bodies.js` | Regenerates the bundled example systems used by the pages when opened as files. |
| `galactic.rebuild` | Brings the atlas up to date after a change to the physics (below). |
| `galactic.realstars build` / `remerge` | Downloads the real-star sources (IAU names, CNS5, Gaia DR3, Hipparcos, NASA Exoplanet Archive; about 20 minutes, needs the network) and writes `data/real-stars.csv`, `data/real-planets.csv` and `data/real-stars-report.md`. `remerge` redoes the merge offline from the last download. See [`REAL-STARS.md`](REAL-STARS.md). |

Tests: `uv run --group dev pytest -q`.

### After changing the physics

Each stored system records the version of the generator that built it. When the generator changes,
stored systems become *stale*; none are deleted. A running `galactic.serve` regenerates them by
itself (above). Without it:

1. `uv run python -m galactic.rebuild --check` regenerates about 200 random stale systems and compares
   them with what is stored. If they are identical, it marks every system current in seconds. If not,
   it changes nothing and prints the first field that differs in a few systems.
2. `uv run python -m galactic.rebuild --migrate NAME` applies a registered in-place migration
   (`src/galactic/migrations.py`) for changes that only add derived fields, validated by the same
   sampled comparison.
3. `uv run python -m galactic.rebuild --workers 7 --vacuum` regenerates every stale system in place
   (about 100 systems per second on a 4-core machine, resumable if interrupted), then compacts the file.
   Stop any `--no-refresh` server first: a server on older code marks the rebuilt systems stale
   again. `--all` regenerates current systems too.
   The command reports scan counts, committed rebuild counts and ETA, and the vacuum phase.
   Run `uv run python -m galactic.rebuild --status` from another terminal to read the latest
   checkpoint without opening the atlas database. Use the same `--atlas` argument if you
   selected a different file. Checkpoint age is not a liveness check.

Changing the stellar density profile can change which procedural star codes exist, not just the
worlds they generate. To try a new census without modifying an existing atlas, launch the server
with `--atlas` pointing to a separate SQLite file.

## Project layout

```
src/galactic/
  stars.py        real catalogs plus every generated star in a 10 pc sector, seeded by its coordinates
  galaxy.py       the Milky Way model: disk, bulge, arms, gas, metallicity, night-sky setting
  generate.py     the cascade: star → planets → physical properties → moons
  population.py   Kepler occurrence grids and mass draws for procedural planets
  procgen.py      fallback planet populations and physical draws (inherited from `solar`)
  orbits.py       orbits, spin, axial tilt, tidal locking
  atmospheres.py  which atmospheres survive: escape, runaway greenhouse, oxygen
  climate.py      temperatures by latitude and season, oceans, ice caps, frost, clouds
  surface.py      surface materials, resurfacing, giant-planet weather and interiors
  bombardment.py  impacts over a system's life: flux, crater scaling, basins
  history.py      giant impacts, captured moons, lost moons, rings
  model.py        the data model (what a generated system contains)
  catalog.py      the Solar System and catalog systems, built by the same cascade with known values
  atlas.py        the SQLite cache of explored systems, search presets, the body index
  serve.py        the local web server; supervise.py restarts it on generator changes;
                  rebuild.py, migrations.py: keeping the atlas current
  find.py, exam.py, real_exam.py, export.py   command-line tools and validation exams
prototypes/       the browser views and their shared renderer
data/             the XML system catalog, real-star/exoplanet CSVs and atlas (created on first run)
reports/          the latest Sol and real-exoplanet exam reports
tests/            pytest suite
```

## Contributing

- Physics belongs in `src/galactic`; the browser only displays model fields. Rendering knobs are art
  direction and camera, never physics.
- A new literature source goes into `bibliography.md` with the next free number, cited as `[n]` in the
  code comment and in `GENERATION.md`.
- Run the tests and, for physics changes, the Sol exam before committing.

## License

galactic is licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/): share and
adapt it with credit, for non-commercial purposes, under the same license. Images and GIFs generated
with this tool are also CC BY-NC-SA 4.0. Full text in [LICENSE](LICENSE); scope in [NOTICE](NOTICE). The vendored GIF encoder
(`prototypes/vendor/`) is gifenc 1.0.3, MIT licence, included with its licence text.
