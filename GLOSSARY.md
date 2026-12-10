# galactic

Procedural star systems and real nearby stars, built from published astronomy and shown in browser
views. These are the terms the code, the docs and the views share.

## Star systems

**Star system**:
Every star and body bound together under one name: one star, or several stars and everything orbiting
them.
_Avoid_: System of stars, solar system (except for Sol's)

**Component**:
One star of a star system. A single-star system has one component.
_Avoid_: Member, sub-star

**Primary**:
The most massive component of a star system; component A.
_Avoid_: Main star

**Companion**:
Any component other than the primary.
_Avoid_: Secondary (ambiguous in triples)

**Pair**:
Two parts of a star system orbiting their common barycentre, where each part is a component or another
pair.
_Avoid_: Binary (for the node; "binary" names a two-star system)

**Hierarchy**:
The nesting of pairs in a star system: a binary is one pair; a triple is a pair whose parts are a
component and another pair.
_Avoid_: Topology, structure

**Barycentre**:
The centre of mass that the parts of a pair orbit.
_Avoid_: Centre of mass (in prose about orbits)

**Host**:
What a body orbits: one component, or a pair.
_Avoid_: Parent star (a moon's parent is a planet)

**S-type orbit**:
A body's orbit around one component, inside the reach of that component's companion.
_Avoid_: Circumstellar orbit (in code and docs)

**P-type orbit**:
A body's orbit around a pair, outside both of its parts.
_Avoid_: Circumbinary orbit (in code and docs; fine in prose)
