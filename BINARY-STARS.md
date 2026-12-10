# Binary and multiple stars: design

Status: implemented on `binary-stars`. Star systems can contain several stars, from wide pairs to
hierarchical triples and higher orders; planets orbit one component (S-type) or a pair (P-type).
Real multiples such as Sirius, α Centauri, 40 Eridani and Castor appear as one system each.
Terms follow [GLOSSARY.md](GLOSSARY.md); the tree decision is
[ADR 0001](docs/adr/0001-star-systems-are-trees.md). The [research note](docs/research/sources-binary-stars.md)
and numbered [bibliography](bibliography.md) document the physical priors.

## Decisions

| Question | Decision |
|---|---|
| Model | A star system's components form a tree of pairs; every body names its host (ADR 0001). |
| Seam | One deep module, `stellar.py`, answers every stellar question the generator asks; generation reads a body's `Host` and its `Light`, never `Star` fields for physics. |
| Single stars | The degenerate tree. Same random streams, same draws, same physics, proven by a golden test. |
| Primary | The most massive component is A, whatever order a catalogue lists them in. |
| Body host | `Body.host` (`A`, `B`, `AB`) replaces `Body.star` in payload version 2. |
| Physics authority | Python. The browser renders light sources and orbits it is given. |
| Payload | Versioned: the system lists components and hierarchy; bodies carry their host. |
| Views | Galaxy view: a schematic multiple-star glyph. System view: the animated hierarchy, focused on one host, with a zoom level for wide outer orbits. |

## 1. The model

- A **component** is a `Star` with a stable identifier (`A`, `B`, `C`, …; real stars keep their catalogue
  components). A **pair** has two parts (components or pairs) and the orbit of one part about the other
  (period, semi-major axis, eccentricity, inclination, phase). The **root** is a component (single star) or
  a pair.
- A **host** is a component (S-type bodies) or a pair (P-type bodies). Hosts are labelled by their
  components: `A`, `B`, `AB`, `(AB)C`.
- Moons keep their planet as parent; belts and dwarf planets have hosts like planets.

## 2. The seam: `stellar.py`

```python
host = Host.single(star)                     # several stars: StellarEnvironment(root).hosts
light = host.light(distance_au)              # what a body at that distance receives
```

- `Host` exposes the stars inside its orbit (dominant first), Kepler mass, luminosity,
  disk edge, stable window, outside companions and the planet-occurrence scale.
- `Light` carries the orbit-averaged flux of each star and their combined equilibrium temperature.
  The browser derives the directions from the hierarchy. Rings and ring shadows use the brightest star.
- `StellarEnvironment` lists the hierarchy and its dynamically available hosts.
- The stable window guides planning only. `light` never refuses a distance: known planets keep their
  measured orbits even where the stability fits say they should not exist.
- Generation, belts, bombardment targets, tides, climate and illumination read `Host` and `Light`.
  Population tables calibrated on single stars (survey occurrence, period bounds, atmosphere classes, the
  Kepler eccentricity sample) read `host.star`, the dominant component. `Host.single` reproduces the
  single-star formulas exactly: every golden system regenerates bit for bit.

## 3. Determinism

- A single-star system has one host, and that host uses today's streams unchanged: `name/planets`,
  `name/incidence`, `name/cold-giants`, `name/<index>`, `name/belt/<origin>`, moon and known-planet
  streams.
- Multi-star systems draw their hierarchy from `name/stars`, and each host draws from
  `name/host/<label>/…`. No multi-star draw touches a legacy stream.
- **Golden test** (before any refactor): generate fixed procedural systems, Sol, and real single stars,
  and compare every body's physics, names and view seed before and after each step.

## 4. Physics

- **Stability:** Holman & Wiegert 1999 S-type and P-type critical semi-major axes, with a margin for
  interacting planets (their own Solar System test went unstable at half the fitted S-type limit).
- **Occurrence:** S-type planet occurrence falls with separation (none below 1 au, about 15% at 10 au, no
  effect beyond 200 au; Moe & Kratter 2021).
- **Belts:** circumstellar belts inside the S-type limit, circumbinary belts outside the P-type limit.
- **Gravity:** Kepler periods and Hill radii use the host's mass.
- **Light:** climate receives the orbit-averaged sum; the renderer uses each star's colour and direction.
- **Generated companions:** solar-type and M-dwarf priors from [153] and [154]; see
  [GENERATION.md](GENERATION.md#0-determinism) for their boundaries and sampling assumptions.

## 5. Payload, identity and persistence

- Payload schema 2 carries the mass-ranked `stars`, outermost-first `pairs`, each body's `host`,
  and a per-source flux list for multiple-star illumination. The atlas regenerates older payloads;
  `python -m galactic.export` refreshes the bundled examples.
- Identity: a system code distinct from component identifiers; every body gets a stable identifier, so
  generated names stop being keys.
- Real multiples merging into one system (Sirius A and B) keep their old codes as aliases that redirect,
  and their given names move with their bodies; collisions are reported, never dropped (§5.1).

### 5.1 Identity and migration plan (accepted)

What the data holds: 10,848 real stars in 10,241 CNS5 systems, 564 of them multiples (522 pairs, 41
triples, one quadruple), 49 with a known planet. 83 catalogue rows stand for more than one star (64 `AB`,
8 `ABC`, and others): α Centauri A and B share one row and Toliman has none; Castor is two rows, `AB` and
`CD`; Capella and Alcor are single rows. The XML catalogue lists α Centauri, Sirius and 61 Cygni as two
systems under one name each, and the server's catalogue map, keyed by name, keeps only one of each. Given
names live in `names(system_code, body)`, keyed by the generated body name. The atlas already retires a
code with `systems.replaced_by`, and the server follows it.

1. **Names keyed by body identifier (built).** Given names are stored by `Body.id` and `star/<component>`;
   the server re-keys an older atlas once at start, by regenerating each named system and matching names.
   A name whose body no longer exists stays in the table as an orphan, which the names API lists. After
   this, relettering never moves a given name.
2. **Identifiers carry their host (built):** `B/p0`, `AB/p1`, `C/known/Proxima Cen b`. The primary's
   bodies stay unprefixed (`p0`), so a star that gains a companion keeps its bodies' keys, and single
   stars never change.
3. **Catalogue aliases.** The primary's code identifies the system. Companion URLs open the combined
   system and legacy body links translate to the new identifier when that body is still present.
4. **Given names follow identifiers.** A merged companion's `p0` becomes `B/p0` and its star becomes
   `star/B`. Colliding entries remain visible as orphans. Names of vanished bodies stay as orphans.
5. **Measured multiples.** Component splits use the sourced mass table; blended objects without a
   complete set of component masses remain unresolved. Published orbital elements take precedence.
   For pairs without an orbit solution, a circular orbit uses the projected catalogue separation as
   a proxy. In both cases unspecified orientation and phase serve the chart, not as an ephemeris.
6. **XML catalogue.** Each named system is loaded once, with all stars and per-star planetary hosts.
   Bundled visual binaries use the matching real-star layer's pair orbit.
7. **Atlas.** The model fingerprint includes multiplicity code and input tables. Cached systems
   regenerate on demand; the galaxy chart reports component count from the stellar layer.

## 6. Views

- **Galaxy view:** each system is one map point. Zoom in for a multiple-star glyph; hover to see its
  component count.
- **System view:** stars circle their barycentres and planets orbit their assigned host. The
  **Centre on** selector follows a component or nested pair; **Whole system** frames the hierarchy.
- **Surface render and brief:** the chart projects each source from its moving position; the browser
  and sandbox use the epoch geometry. The brief names the host and lists each star's irradiance.

## Open questions

- The white-dwarf-companion fraction by primary type has no source yet (research note, "Unresolved").
