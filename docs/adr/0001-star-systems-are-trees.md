---
status: accepted
---

# A star system's stars form a tree of pairs

A star system holds its components in a tree: a leaf is a component, an inner node is a pair orbiting its
barycentre, and every body names its host (a component or a pair). Stable systems of three or more stars
are hierarchical, a close pair with a distant third orbiting it, and real systems already in the data
(α Centauri, 40 Eridani, Castor's six stars) need that nesting, so a binary is simply the one-pair case.

## Considered options

- **One system per star** (the state before this decision): each component of Sirius or α Centauri is its
  own system with independent planets. Rejected: planets land where the companion makes orbits unstable,
  belts and skies ignore the companion, and circumbinary planets cannot exist.
- **A flat list of stars, each with one orbit about the system barycentre**: simple for binaries, but it
  cannot say that Proxima orbits the α Cen A–B pair rather than α Cen A; triples would need a breaking
  change to the model, the payload and the stored atlas.

## Consequences

- Every existing single-star system is the degenerate tree (one component, no pairs) and must regenerate
  with identical physics and random streams; only multi-star systems use new stream names.
- The payload changes shape (the system lists its components and hierarchy; bodies carry a host), so it
  gets a schema version, and the atlas, names and URLs need a migration for real components that merge
  into one system.
