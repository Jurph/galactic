# Binary and multiple stars: design

Status: proposed (branch `binary-stars`). Goal: star systems with several stars, from wide pairs to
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
| Seam | One deep module, `stellar.py`, answers every stellar question the generator asks; nothing else reads `Star` fields for physics. |
| Single stars | The degenerate tree. Same random streams, same draws, same physics, proven by a golden test. |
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
env = StellarEnvironment.single(star)        # or StellarEnvironment.multiple(root)
for host in env.hosts:                       # one host for a single star
    c = env.at(distance_au, host)            # Conditions for a body at that distance from that host
```

- `Host`: label, component identifiers, Kepler mass (the component's, or the pair's total), the stable
  distance window, and the planet-occurrence scale for that host.
- `Conditions`: orbit-averaged total insolation (the climate input), insolation-equivalent distance,
  disk edge, snow line, orbital speed, belt supply, and one light source per component (colour, angular
  size, flux share, direction) for rendering and the sky.
- The stable window guides planning only. `at` never refuses a distance: known planets keep their
  measured orbits even where the stability fits say they should not exist.
- Generation, belts, bombardment targets, tides, climate and illumination read `Host` and `Conditions`
  instead of `Star`. The single-star adapter is a pure wrapper with no draws: window `(0, ∞)`,
  occurrence scale 1, today's formulas.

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

- Payload schema version 2: `StarSystem.stars` (the hierarchy), `Body.host`, and
  `Illumination.sources`. One browser adapter reads it; old payloads are regenerated, not adapted.
- Identity: a system code distinct from component identifiers; every body gets a stable identifier, so
  generated names stop being keys.
- Real multiples merging into one system (Sirius A and B) keep their old codes as aliases that redirect,
  and their given names move with their bodies; collisions are reported, never dropped. A separate plan,
  reviewed before code, covers the atlas, names and URLs.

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
   - the golden test;
   - stable body identifiers;
   - `stellar.py` with the single-star adapter, and generation split around it;
   - a versioned payload with one browser adapter.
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

- `Body.star` becomes `Body.host` in payload version 2 (proposed).
- Which component is the primary when a catalogue lists them otherwise (proposed: the most massive).
- The white-dwarf-companion fraction by primary type has no source yet (research note, "Unresolved").
