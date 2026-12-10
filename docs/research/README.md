# Research in progress

Working material for finding the scientific basis of generation steps. **Nothing here is accepted.**
The generator does not read these files, and no value in them is a project constant until it has been
reviewed, added to [bibliography.md](../../bibliography.md), cited in [GENERATION.md](../../GENERATION.md),
and its entry removed from [SCIENCE-TODO.md](../../SCIENCE-TODO.md) or [MODELING-TODO.md](../../MODELING-TODO.md).

| File | What it is | State |
|---|---|---|
| [SCIENCE-CANDIDATES.md](SCIENCE-CANDIDATES.md) | One candidate answer per SCIENCE-TODO question, with its evidence and citations, plus an A/B/C literature-review verdict per row | Every DOI checked against Crossref on 2026-12-06; ⚠ marks citations whose intended paper could not be found |
| [citation-support.md](citation-support.md) | Every claim in SCIENCE-CANDIDATES.md scored 0–4 against each source it cites, with method and limits | Scores are a judge model's expected level, used as thresholds; source of [MODELING-TODO.md](../../MODELING-TODO.md) |
| `research-candidates-*.md` | First-pass drafts by section, merged into SCIENCE-CANDIDATES.md | Superseded; citations **not verified**. Many DOIs in them are wrong; use the corrected list instead |
| [sources-occurrence-rates.md](sources-occurrence-rates.md) | Occurrence-rate grids by host type, radius valley, inner edge, outer regime | 7 DOIs resolve; 31/34 quotes string-match the source text, the other 3 confirmed by number search except Bryson's 0.5–2.5 R⊕ model range (text shows "≤2.5 R⊕" only) |
| [sources-mass-radius.md](sources-mass-radius.md) | Mass–radius relations and type classification | 7 DOIs resolve (Parc 2024 DOI added); 39/41 quotes match, the other 2 confirmed by number search |
| [sources-debris-belts.md](sources-debris-belts.md) | Cold/warm debris belts, exozodiacal dust, placement, age evolution, collision-made debris; includes Japan-, China- and France-led work and a record of the Japanese-, Chinese- and French-language searches | 25 DOIs Crossref-checked; every added quote re-checked against its abstract or full text (the first draft's A-star "one third", 10⁴–10⁶ yr impact-debris lifetime and Kral et al. journal were wrong and are corrected); Wyatt 2008 and Leinhardt & Stewart entries are paraphrases |
| [sources-binary-stars.md](sources-binary-stars.md) | Stellar multiplicity, binary periods/mass ratios/eccentricities, special companions, S- and P-type stability, planet suppression in close binaries, circumbinary planets, debris-belt survival, orbit-catalogue access | 17 DOIs Crossref-checked; every quote checked against its arXiv abstract, Holman & Wiegert's equations against the paper text (the first draft's Moe & Di Stefano title and DOI, WDS DOI, Winters and Kraus sample sizes and S-type μ range were wrong and are corrected); no non-English search |
| [sources-binary-components.md](sources-binary-components.md) | Component masses, radii, temperatures and luminosities for real catalogue rows that stand for several stars, and pair orbits for named nearby multiples (`data/real-star-components.csv`, `data/real-star-orbits.csv`) | 9 DOIs Crossref-checked (one wrong DOI and citation for Kervella et al. 2017 corrected); every raw number found verbatim in the fetched full text; three derived Castor values recomputed and corrected; many named pairs and Proxima's orbit left blank for lack of a fetched source |
| [sources-incidence-multiplicity.md](sources-incidence-multiplicity.md) | Host incidence, multiplicity, cold giants, remnant planets | 5 DOIs resolve (Fulton 2021 DOI added); 29/30 quotes match, the last a paraphrase of a confirmed cut (>400 d) |
| [sources-orbit-spacing.md](sources-orbit-spacing.md) | Sampleable adjacent-planet spacing models | Adopted EPOS (see its top section); one wrong DOI corrected (Steffen & Hwang is `stv104`); equation quotes checked by hand |

## Rules for adding here

- Mark each value as an observation, a model result, or a Solar System anchor. A Solar System example
  is not a population frequency, and a transit or radial-velocity count is not an intrinsic rate
  without a completeness correction.
- Cite by DOI and check that the DOI resolves to the cited author, year and title before committing.
- Say when a question has no observed answer rather than filling it with a guess.
