# Binary and multiple stars: design

Status: accepted, in progress (branch `binary-stars`). Goal: star systems with several stars, from wide pairs to
hierarchical triples; planets around one component (S-type) or a pair (P-type); the companion's effects
on stability, planet occurrence, belts, light and the sky; real multiples (Sirius, α Centauri, 40 Eridani,
Castor) as one system each. Terms follow [GLOSSARY.md](GLOSSARY.md); the tree decision is
[ADR 0001](docs/adr/0001-star-systems-are-trees.md); the science is
[docs/research/sources-binary-stars.md](docs/research/sources-binary-stars.md). Citations `[n]` refer to
[bibliography.md](bibliography.md) once rules are adopted.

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

- `Host` (built): label, the stars inside the body's orbit (dominant first), Kepler mass, luminosity,
  disk edge, and the stable window `inner_au`–`outer_au`. Still to come: the planet-occurrence scale, and
  the companions whose light and gravity reach the host's bodies.
- `Light` (built): the distance, the luminosity of the single star that would give the same flux there,
  the zero-albedo equilibrium temperature, and one `LightSource` per star (temperature, irradiance,
  angular diameter); total irradiance, insolation-equivalent distance and
  `equilibrium_temperature_k(albedo)` follow. Each source's direction comes with the light-and-sky slice.
- `StellarEnvironment` arrives with the first binary slice: built from the component tree, it lists the
  hosts and gives each host its random streams.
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

## 4. Physics (rules to adopt slice by slice; sources in the research note)

- **Stability:** Holman & Wiegert 1999 S-type and P-type critical semi-major axes, with a margin for
  interacting planets (their own Solar System test went unstable at half the fitted S-type limit).
- **Occurrence:** S-type planet occurrence falls with separation (none below 1 au, about 15% at 10 au, no
  effect beyond 200 au; Moe & Kratter 2021).
- **Belts:** circumstellar belts inside the S-type limit, circumbinary belts outside the P-type limit; a
  companion at a belt's distance removes it (no detected discs for separations of 25–135 au).
- **Gravity:** Kepler periods and Hill radii use the host's mass.
- **Light:** each component lights every body; climate uses the orbit-averaged sum; the sky shows each
  sun.
- **Companions for generated stars:** multiplicity, period, mass ratio and eccentricity by primary type
  (Raghavan 2010, Winters 2019, Moe & Di Stefano 2017), white-dwarf companions as their own channel.

## 5. Payload, identity and persistence

- Payload schema 2 (built): `StarSystem.stars` (components, primary first; `StarSystem.primary` in
  Python), `Body.host`, and `schema: 2`. In the browser, `systemStars`/`primaryStar` in `render-core.js`
  are the only readers of a payload's stars and refuse any other schema; old payloads are regenerated
  (atlas model version, `python -m galactic.export`), not adapted. Still to come with the binary slices:
  pair orbits (the hierarchy) and `Illumination.sources`.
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
3. **Real multiples become one system.** Generation groups each CNS5 system. Its code is the primary's
   code; each companion's old code gets `replaced_by` the primary's, so old URLs redirect and carry the
   selected body over by identifier. Components are lettered by mass (A the most massive).
4. **Given names follow identifiers.** A merged companion's names move to its host's identifiers
   (`p0` around Sirius B becomes `B/p0`, its star `star/B`). Known planets always survive, since their
   identifiers come from the catalogue; a name whose body no longer exists stays an orphan, never deleted.
5. **Rows that stand for several stars** are split by a sourced component table
   (`data/real-star-components.csv`) for the named and planet-hosting ones; the rest stay one component,
   marked unresolved, rather than getting invented companions.
6. **The XML catalogue** builds one system per `<system>` with all its stars, which ends the name
   collision.
7. **The atlas** regenerates on the model-version change; `systems` gains a component count for the
   galaxy glyph.

## 6. Views

- **Galaxy view:** at galactic scale a multiple system is one point. Show a schematic glyph when zoomed
  in (the pair's two dots about a common centre, an outer component on a wide ring) and the component
  count on hover; a single dot when zoomed out.
- **System view:** the pair circles its barycentre at the centre; planets orbit their host (a moving
  star for S-type, the barycentre for P-type); an outer component moves on its wide orbit. Orbits use the
  existing √AU compression; when an outer component is far beyond the planets, the camera focuses one
  host and a zoom-out level shows the whole hierarchy.
- **Sky and brief:** several suns in the sky (colour, size, direction from the light sources); the brief
  names the host and lists each star's light.

## 7. Order of work

1. Fix first, with physics unchanged:
   - the golden test (done);
   - stable body identifiers (done);
   - `stellar.py` with the single-star host, and generation rewired through it (done);
   - a versioned payload with one browser adapter, and `Body.host` (done).
2. The identity and migration plan for the atlas, names and URLs (for review).
3. Slices, each with tests and docs:
   - generated binaries with S-type planets;
   - P-type planets and circumbinary belts;
   - light and sky;
   - system-view hierarchy;
   - real-star grouping and migration;
   - generated triples;
   - galaxy-view glyph.

## Open questions

- The white-dwarf-companion fraction by primary type has no source yet (research note, "Unresolved").
