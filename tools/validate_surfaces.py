"""Score the surface model against what the Solar System's solid bodies are measured to be.

Run from the repository root:

    python tools/validate_surfaces.py [--out reports/surface-validation.md]

Each catalogued body is built by the generator from its catalog composition and orbit (the same Sol the
atlas holds) and scored all at once, so a rule that fixes one body cannot quietly break another:

* **Surface albedo.** The model's bare-surface albedo, Σ area × reflectance.broadband(material, Sun,
  admixture), against the body's bolometric Bond albedo. Measured values are the Sol exam's yardsticks
  (``exam.TEXTBOOK_BOND_ALBEDO``, sourced in GENERATION §10.2); rows of
  src/galactic/calibration/solar-system-surfaces.csv may add a compiled lead, flagged as such. Where an
  atmosphere sets the measured Bond albedo (Venus, Earth, Titan, Pluto, Triton) the surface albedo is
  shown but not scored. Materials without a spectrum (tholins) are left out of the area weights and their
  area is reported. A lab spectrum is a fresh powder seen at one geometry, not a phase-integrated, space-
  weathered regolith, so a systematic offset here is itself a finding.
* **Cover.** The share of the model's area made of the materials the body is measured to show
  (``expected_cover``, each row citing its source), and the expected materials the model shows none of.
  Labels the model has no material for (nitrogen ice, carbonate, dark non-ice material) count as missing.

This is a harness, not a fit: it reports how far the surface model is from the Solar System.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from galactic import reflectance  # noqa: E402
from galactic.catalog import find_body, load_catalog  # noqa: E402
from galactic.exam import TEXTBOOK_BOND_ALBEDO  # noqa: E402

TABLE = ROOT / "src" / "galactic" / "calibration" / "solar-system-surfaces.csv"
# What each measured cover label accepts from the model's materials. Dark non-ice material (Galilean
# satellites' hydrated, carbon-bearing lag) has no model material of its own; rock stands in for it.
LABELS: dict[str, frozenset[str]] = {k: frozenset(v) for k, v in {
    "basaltic": {"basaltic"}, "ultramafic": {"ultramafic"}, "feldspathic": {"feldspathic"},
    "granitoid": {"granitoid"}, "clay": {"clay"}, "fe_oxidized": {"fe_oxidized"},
    "water_ice": {"water_ice", "ice_rich"}, "sulfur": {"sulfur"}, "tholins": {"tholins"},
    "dark_nonice": {"basaltic", "ultramafic", "clay"},
    "nitrogen_ice": set[str](), "carbonate": set[str](),
}.items()}


def surface_albedo(materials: dict[str, float], admixture: dict[str, float], star_k: float) -> tuple[float, float]:
    """Area-weighted albedo over materials with spectra, and the area left out for want of one."""
    admix = tuple(admixture.items())
    scored = {m: a for m, a in materials.items() if m in reflectance.SURFACES}
    area = sum(scored.values())
    if area == 0:
        return math.nan, 1.0
    return sum(a * reflectance.broadband(m, star_k, admix) for m, a in scored.items()) / area, 1 - area


@dataclass(frozen=True)
class Row:
    body: str
    materials: dict[str, float]
    admixture: dict[str, float]
    model: float  # bare-surface albedo; nan when no material has a spectrum
    unscored: float  # area without a spectrum
    measured: float | None
    basis: str | None  # "yardstick" (exam), "lead" (compiled) or None
    graded: bool
    expected: list[str]
    cover: float
    missing: list[str]
    source: str


def score() -> list[Row]:
    sol = next(s for s in load_catalog() if s.name == "Sol System")
    rows = []
    with TABLE.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            body = find_body((sol,), row["body"])
            materials = body.surface.materials if body.surface else {}
            admixture = body.surface.admixture if body.surface else {}
            model, unscored = surface_albedo(materials, admixture, sol.star.temperature_k)
            measured = TEXTBOOK_BOND_ALBEDO.get(row["body"])
            basis = "yardstick" if measured is not None else None
            if measured is None and row["bond_albedo_lead"]:
                measured, basis = float(row["bond_albedo_lead"]), "lead"
            expected = row["expected_cover"].split(";")
            accepted = frozenset().union(*(LABELS[label] for label in expected))
            missing = [label for label in expected if not any(materials.get(m, 0) > 0 for m in LABELS[label])]
            rows.append(Row(
                body=row["body"], materials=materials, admixture=admixture, model=model, unscored=unscored,
                measured=measured, basis=basis,
                graded=measured is not None and row["atmosphere_sets_albedo"] == "no" and not math.isnan(model),
                expected=expected, cover=sum(a for m, a in materials.items() if m in accepted), missing=missing,
                source=row["cover_source"],
            ))
    return rows


def report(rows: list[Row]) -> str:
    def pct(x: float) -> str:
        return f"{100 * x:.0f}%"

    lines = ["# Surface validation", "",
             "Generated by `python tools/validate_surfaces.py`. Surface albedo is the model's bare-surface "
             "albedo under the Sun; Bond is the measured bolometric Bond albedo (lead: compiled, primary "
             "not verified). Cover is the model's area made of what the body is measured to show.", "",
             "| Body | Model materials (area) | Surface albedo | Bond | log₁₀ ratio | Expected | Cover | Missing |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        mats = ", ".join(f"{m} {pct(a)}" for m, a in sorted(r.materials.items(), key=lambda kv: -kv[1])
                         if a >= 0.005) or "none"
        if r.admixture:
            mats += " · mixed: " + ", ".join(f"{m} {100 * f:.1f} wt%" for m, f in r.admixture.items())
        model = "—" if math.isnan(r.model) else f"{r.model:.3f}"
        if r.unscored > 0.005:
            model += f" ({pct(r.unscored)} unscored)"
        bond = "—" if r.measured is None else f"{r.measured:.3f}" + (" lead" if r.basis == "lead" else "")
        ratio = f"{math.log10(r.model / r.measured):+.2f}" if r.graded and r.measured else "not scored"
        lines.append(f"| {r.body} | {mats} | {model} | {bond} | {ratio} | {', '.join(r.expected)} | "
                     f"{pct(r.cover)} | {', '.join(r.missing) or '—'} |")
    graded = [r for r in rows if r.graded]
    errs = [math.log10(r.model / r.measured) for r in graded if r.measured]
    rms = math.sqrt(sum(e * e for e in errs) / len(errs))
    bias = sum(errs) / len(errs)
    lines += ["", f"Albedo, {len(graded)} airless bodies: RMS log₁₀(model/measured) {rms:.2f} "
              f"(×{10 ** rms:.2f}), mean {bias:+.2f} (×{10 ** bias:.2f}).",
              f"Cover: mean {pct(sum(r.cover for r in rows) / len(rows))} of model area is a measured "
              f"material; {sum(bool(r.missing) for r in rows)} of {len(rows)} bodies miss one or more.", "",
              "Sources for the expected cover:", ""]
    lines += [f"- {r.body}: {r.source}" for r in rows]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the surface model against the Solar System.")
    parser.add_argument("--out", type=Path, help="write the report here as well as to stdout")
    args = parser.parse_args()
    text = report(score())
    sys.stdout.write(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
