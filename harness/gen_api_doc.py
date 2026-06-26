"""
gen_api_doc.py — single-source API documentation generator for the harness.

The "## API surface" section of harness/README.md is GENERATED from the live
`inspect.signature` of the harness functions. Signatures therefore cannot drift from
code: any hand-edit to the section is caught by `--check` (also invoked by
check_bundle_consistency.py / the test battery). This eliminates the signature-drift
class structurally (the doc IS the code's signature), rather than merely detecting it.

Prose descriptions are curated (stable) in DESC; the SIGNATURE string is always taken
from `inspect.signature`, so it is the single source of truth.

Usage:
  python gen_api_doc.py --check    # silent + exit 0 when in sync; stderr message + exit 1 on drift
  python gen_api_doc.py --write    # rewrite the README section from code (source of truth)
  (an unknown argument is an error — exit 2 — never a silent fallback to --check)
"""
import inspect, re, sys
from pathlib import Path
import finite_state_harness as H                          # safe: __main__-guarded

HARNESS = Path(__file__).resolve().parent
README = HARNESS / "README.md"
AUTO_NOTE = "<!-- generated from inspect.signature by `python gen_api_doc.py --write` — do not edit by hand -->"

ORDER = ["Sub", "push", "is_path", "Phi_cross_X_plus_M", "Ev", "family", "viab_hat", "check"]
DESC = {
    "Sub": "substrate object (Definition 2.1): finite labelled transition system",
    "push": "pushforward of a trajectory along the nesting map ν",
    "is_path": "edge-path well-formedness predicate (Definition 2.1): True iff every consecutive state pair is a declared edge of `sub`; Adm guards on it first, so a non-edge-path whose states all lie in K is rejected rather than accepted on state-membership alone (cf. negative_tests NC7)",
    "Phi_cross_X_plus_M": "raw per-event evaluation of the X+M structural law L_{X+M} (Definition 9.1) on a single ν-coupled event — the caller supplies a valid Ev event (not itself Ev-validating); `nu` mirrors the Def 9.1 kernel signature M(ν,e) and is unused by the default kernel M_i = |γ_i|−1 (§9.2); returns the **un-normalised** coordinates (a1, a2) — the symbols π₁, π₂ of Definition 7.6' denote the *normalised* Φ× coordinates and are not re-used here (Theorem 7); normalise by (C_S, C_{S_i}) to recover π",
    "Ev": "cross-layer event object (Definition 7.6, full prefix-coupling): admissible pairs (σ_S, σ_i) with ν_*σ_i a prefix of σ_S",
    "family": "§7.7 parametric pair, fully materialised (states + edges); intended for n ≤ 1000 — there is no lazy-stub branch and no `materialise` parameter; the ∀ε universality at larger n is P4's arithmetic family certificate plus the companion's analytic proof",
    "viab_hat": "backward-reachability greatest-fixed-point on a finite graph (Algorithm 11.7)",
    "check": "unconditional verification (raises on failure); survives `python -O`, unlike `assert`",
}

def gen_body():
    lines = [AUTO_NOTE, ""]
    for name in ORDER:
        sig = str(inspect.signature(getattr(H, name)))
        lines.append(f"- `{name}{sig}` — {DESC[name]}")
    return "\n".join(lines)

def _section_bounds(text):
    hm = re.search(r"(?m)^## API surface[^\n]*$", text)
    if not hm:
        return None
    body_start = hm.end()
    nm = re.search(r"\n## ", text[body_start:])
    body_end = body_start + nm.start() if nm else len(text)
    return body_start, body_end

def current_body(text):
    b = _section_bounds(text)
    return text[b[0]:b[1]].strip() if b else None

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--check"
    if mode not in ("--check", "--write"):                   # S7: a typo'd mode must error, not silently --check
        print(f"gen_api_doc: unknown argument {mode!r}; use --check or --write", file=sys.stderr)
        sys.exit(2)
    text = README.read_text(encoding="utf-8")
    b = _section_bounds(text)
    if b is None:
        print("gen_api_doc: '## API surface' section not found in harness/README.md", file=sys.stderr)
        sys.exit(2)
    body = gen_body()
    if mode == "--write":
        new = text[:b[0]] + "\n\n" + body + "\n\n" + text[b[1]:].lstrip("\n")
        README.write_text(new, encoding="utf-8")
        print("API surface section regenerated from inspect.signature.")
    else:  # --check
        if current_body(text) != body.strip():
            print("API-from-code DRIFT: harness/README '## API surface' != inspect.signature. "
                  "Run `python gen_api_doc.py --write`.", file=sys.stderr)
            sys.exit(1)
        # S5: silent on success (exit 0) — MANIFEST documents "(no output on --check when in sync)".

if __name__ == "__main__":
    main()
