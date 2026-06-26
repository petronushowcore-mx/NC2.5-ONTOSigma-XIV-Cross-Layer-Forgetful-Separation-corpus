"""
check_bundle_consistency.py — mechanical doc/code drift detector for the ONTOΣ XIV bundle.

Runs alongside finite_state_harness.py (9/9) and negative_tests.py (7/7), and as a
pre-publish gate. Catches the consistency classes below — each is a doc/code or doc/doc
drift class that a per-file edit can silently introduce, independent of memory:

  C1  signature doc<->code — a doc references a public function with a parameter the
      real inspect.signature does NOT have (e.g. `family(n, materialise=False)` in a
      README while the code is `family(n)`). Source of truth = the code signature.
  C2  assert-discipline   — an `assert` statement in a script that makes verification
      claims (assert is stripped under `python -O`, silently vacating the check; the
      bundle's discipline is check() / explicit `if not ...: raise`).
  C3  killed-phrase sweep — a curated banlist of phrases that must not appear anywhere in
      the bundle (code or docs). Append-only list; this is
      the DOC<->DOC mirror-drift guard (catches a retired term / phrasing that survives in one
      document after it was corrected in its mirror).
  C4  API-from-code     — the harness/README "## API surface" block must equal the
      inspect.signature-generated body (gen_api_doc.py); signature drift is impossible.
  C5  entrypoint smoke  — every advertised runnable script across the whole bundle must
      IMPORT cleanly (catches advertised-but-unrunnable, e.g. a benchmark whose scorer
      module is absent — an advertised-but-unrunnable drift). Import-only; running is the battery's job.
  C6  doc count + inventory + signature — pass-counts (N/N), the advertised inventory, and the
      deployment `full_admission` signature are DERIVED from code and must match README/MANIFEST,
      so a hand-edited "N/N", a missing node, or a stale signature cannot drift. (The drift classes
      this catches: a README N/N differing from what the harness prints; a stale full_admission
      signature; an advertised node absent from the inventory — none of which C1 covers.)
  C7  no-vacuum check() — a check() whose boolean constant-folds to a literal (substrate-independent)
      certifies nothing and passes regardless of correctness. C7 AST-scans every check(...) and flags it
      when the boolean folds to a substrate-independent constant — a comparison (both sides fold), a
      boolean and/or/not combination whose every leaf folds, or constant membership in a literal
      tuple/list; tag a disclosed structural identity `# vacuum-ok`.
  C8  no-hidden-char — no raw zero-width / bidi-control codepoint in any published file (invisible
      metadata / watermark / paste artefact); a deliberate fixture must use an explicit visible escape.
  C9  no-metadata-leak — published text must not reveal the development apparatus: AI-tooling /
      authorship / review-process traces, or revision / version-churn labels. The external anchor's
      version (NC2.5 v2.1) is a scholarly citation and whitelisted.
  C10 required-document inventory — the bundle's required DOCUMENTS (the MANIFEST Documents-table .md
      paths + the core README / MANIFEST / harness-README) must EXIST; presence is asserted, run BEFORE
      selftest so a missing doc is a clean finding, not a crash (deleting a required .md read '0 drift' before).

Why this file exists: doc/code and doc/doc drift after a refactor is an attention
failure (the edit anchors on the file in hand + the salient doc; sibling READMEs,
docstrings, and mirror passages fall into ambient context and get dropped). A
remembered grep-gate has the same dependency that caused the misses, so the guard is
mechanical: this program checks the WHOLE bundle on every run, independent of memory.

stdlib only, deterministic, < 1 s. Exit 0 = clean; exit 1 = drift found.

Run:  python3 check_bundle_consistency.py
"""
import ast, inspect, re, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SELF = Path(__file__).resolve()
HARNESS = SELF.parent
BUNDLE = HARNESS.parent                                   # repo root (harness/..)

def read(p):
    return p.read_text(encoding="utf-8", errors="replace")

# Whole-bundle scan: recurse the entire bundle (not just root + harness/), excluding snapshots,
# caches, and tooling indexes — so C2 (assert-discipline) and C3 (killed-phrase) reach the nested
# deployment-protocol/ and robustness-companion/ files too (a prior whole-bundle coverage gap).
_EXCLUDE_DIRS = {"_safety-net", "_notes", "__pycache__", ".cocoindex_code", ".git"}

def _excluded(p):
    return any(part in _EXCLUDE_DIRS for part in p.relative_to(BUNDLE).parts)

# This checker's OWN file is excluded from the scanned set (`p.name != SELF.name`): it necessarily
# carries the banlist tokens (the C3/C9 detection patterns) and the negative-test fixtures verbatim,
# so scanning itself would self-trip. It is a CI / hygiene tool — NOT a claim that the checker file
# itself is metadata-free; the gate covers the published corpus + harness, not its own implementation.
def doc_files():
    return [p for p in sorted(set(BUNDLE.rglob("*.md"))) if p.name != SELF.name and not _excluded(p)]

def py_files():
    return [p for p in sorted(set(BUNDLE.rglob("*.py"))) if p.name != SELF.name and not _excluded(p)]

def json_files():
    return [p for p in sorted(set(BUNDLE.rglob("*.json"))) if not _excluded(p)]

# ----------------------------------------------------------------------------- C1 signature doc<->code
import finite_state_harness as H                          # safe: __main__-guarded, no run on import

API = ["Sub", "push", "is_path", "Phi_cross_X_plus_M", "Ev", "family", "viab_hat", "check"]

def real_params(name):
    return [p for p in inspect.signature(getattr(H, name)).parameters]

def check_signatures():
    out = []
    for name in API:
        rp = set(real_params(name))
        pat = re.compile(r"(?<![\w])" + re.escape(name) + r"\(([^)]*)\)")
        for doc in doc_files():
            for ln, line in enumerate(read(doc).splitlines(), 1):
                for m in pat.finditer(line):
                    for tok in m.group(1).split(","):
                        tok = tok.strip()
                        if not tok:
                            continue
                        pname = re.split(r"[=:\s]", tok)[0].strip().lstrip("*")
                        if not re.match(r"^[A-Za-z_]\w*$", pname):
                            continue                       # literal arg (10, n, "s0") — not a param name
                        if pname not in rp:
                            out.append(f"C1 signature drift: {doc.name}:{ln} documents "
                                       f"{name}({m.group(1).strip()}) but '{pname}' is not in real "
                                       f"signature {name}({', '.join(real_params(name))})")
    return out

# ----------------------------------------------------------------------------- C2 assert-discipline
ASSERT_RE = re.compile(r"^\s*assert\s")

def check_asserts():
    out = []
    for p in py_files():
        for ln, line in enumerate(read(p).splitlines(), 1):
            if ASSERT_RE.match(line):
                out.append(f"C2 assert-discipline: {p.name}:{ln} uses `assert` (stripped under -O); "
                           f"use check() or `if not ...: raise`")
    return out

# ----------------------------------------------------------------------------- C3 killed-phrase sweep
# Append-only. Each entry: a banned phrase that must never appear in the bundle.
BANNED = [
    # family() refactor (removed materialise param + lazy stub)
    "materialise=False",
    "family(n, materialise",
    "arithmetic-only stub",
    "lazy arithmetic",
    # ν/E conflation (E forgets ℓ_i; ν is the embedding, not the forgetter)
    "whose morphism forgets",
    "what ν forgets",
    "what \\nu forgets",
    "ν strips",
    "\\nu strips",
]

def check_banned():
    out = []
    for p in doc_files() + py_files():
        for ln, line in enumerate(read(p).splitlines(), 1):
            for bad in BANNED:
                if bad in line:
                    out.append(f"C3 killed-phrase: {p.name}:{ln} contains banned phrase '{bad}'")
    return out

# ----------------------------------------------------------------------------- C4 API-from-code in sync
def check_api_block():
    import gen_api_doc as G
    if G.current_body(read(G.README)) != G.gen_body().strip():
        return ["C4 API-from-code: harness/README '## API surface' != inspect.signature "
                "(run `python gen_api_doc.py --write`)"]
    return []

# ----------------------------------------------------------------------------- C5 entrypoint smoke-test
import importlib.util as _ilu

# Advertised runnable scripts across the WHOLE bundle (the battery the READMEs / MANIFEST point at). A
# script that fails to IMPORT — e.g. a missing sibling module — is drift: advertised-but-unrunnable (the
# class an absent-sibling import creates, e.g. a scorer-less benchmark where sim_benchmark imports an absent
# deploy_score). Import-only: every advertised script is __main__-guarded, so exec_module runs its
# module-level imports, not its main()/selftest (running the suites is the battery's job); exec_module
# exercises the import chain, catching the packaging/import class.
ADVERTISED = [
    "harness/finite_state_harness.py",
    "harness/negative_tests.py",
    "harness/teeth_audit.py",
    "harness/beck_chevalley_check.py",
    "harness/gen_api_doc.py",
    "robustness-companion/harness/robustness_harness.py",
    "deployment-protocol/harness/deploy_score.py",
    "deployment-protocol/harness/sim_benchmark.py",
    "deployment-protocol/harness/ledger_family_harness.py",
    "deployment-protocol/harness/bc_portability_audit.py",
    "harness/walker_swarm_demo.py",                       # S4: advertised-runnable in MANIFEST/README — import-only smoke
    "harness/walker_swarm_continuous_pilot.py",           # (both were outside ADVERTISED → deletable without drift before)
]

def _import_file(path):
    spec = _ilu.spec_from_file_location(f"_entrypoint_{path.stem}", path)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)              # name != "__main__" -> imports run, selftest does NOT

def check_entrypoints():
    out = []
    for rel in ADVERTISED:
        path = BUNDLE / rel
        if not path.exists():
            out.append(f"C5 entrypoint: advertised script {rel} is MISSING from the bundle"); continue
        try:
            _import_file(path)
        except Exception as e:
            out.append(f"C5 entrypoint: advertised script {rel} fails to import ({type(e).__name__}: {e})")
    return out

# ----------------------------------------------------------------------------- C6 doc count + inventory + signature
# Counts / inventory / the deployment full_admission signature are DERIVED from code; the docs must
# match. A hand-edited "N/N", a missing node, or a stale signature is then mechanically impossible.
DOC_FILES_C6 = ["README.md", "MANIFEST.md"]
DEPLOY_DOC = "deployment-protocol/Deployment Protocol for Nested Substrates — Sealed Ledgers, IE Admission, and Cross-Layer Audit.md"
_COUNT_RE = re.compile(r"(\d+)/(\d+)")

def _load(rel):
    path = BUNDLE / rel
    spec = _ilu.spec_from_file_location(f"_c6_{path.stem}", path)
    mod = _ilu.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def _code_counts():
    # (line keyword -> code-derived count); MOST-SPECIFIC keyword first (robustness before the
    # generic 'propositions', since 'robustness_harness.py' also contains 'harness').
    rob = _load("robustness-companion/harness/robustness_harness.py")
    neg = _load("harness/negative_tests.py")
    fsh = _load("harness/finite_state_harness.py")
    return [("robustness", len(rob.PROPS)), ("negative", len(neg.NEG)), ("propositions", len(fsh.PROPS))]

def _scan_counts(text, name):
    """S3: flag a doc pass-count (N/N) ADJACENT to its harness anchor (the pass-count noun phrase, or the
       script basename) that disagrees with the code-derived count. Tight adjacency avoids false positives on
       distant math fractions (e.g. the FD-5 values 10000/9, 122/5). Whole-bundle (every doc), replacing the
       old README-+-MANIFEST-only ±60-char-keyword window (which both under-scoped and risked FP)."""
    cc = dict(_code_counts())
    # (regex, expected-count, basename_anchored): noun-anchored claims flag any N/M (tight noun anchor, no FP);
    # basename-anchored claims flag ONLY equal fractions (a==b) — so a math fraction near a harness name
    # (1/2, 10000/9 — the F2 over-rejection) is not mistaken for a pass-count.
    claims = [
        (re.compile(r"(\d+)/(\d+)\s+propositions?\b", re.I), cc["propositions"], False),
        (re.compile(r"(\d+)/(\d+)\s+negative[ -]?(?:controls?|tests?)\b", re.I), cc["negative"], False),
        (re.compile(r"(\d+)/(\d+)\s+robustness\b", re.I), cc["robustness"], False),
        (re.compile(r"finite_state_harness.{0,30}?(\d+)/(\d+)", re.I), cc["propositions"], True),
        (re.compile(r"(\d+)/(\d+).{0,30}?finite_state_harness", re.I), cc["propositions"], True),
        (re.compile(r"negative_tests.{0,30}?(\d+)/(\d+)", re.I), cc["negative"], True),
        (re.compile(r"(\d+)/(\d+).{0,30}?negative_tests", re.I), cc["negative"], True),
        (re.compile(r"robustness_harness.{0,30}?(\d+)/(\d+)", re.I), cc["robustness"], True),
        (re.compile(r"(\d+)/(\d+).{0,30}?robustness_harness", re.I), cc["robustness"], True),
    ]
    out, seen = [], set()
    for ln, line in enumerate(text.splitlines(), 1):
        for rx, n, bn in claims:
            for m in rx.finditer(line):
                a, b = m.group(1), m.group(2)
                if (a, b) == (str(n), str(n)):
                    continue                                  # correct count
                if bn and a != b:
                    continue                                  # basename-anchored: a≠b is a math fraction, not a pass-count (F2)
                if (ln, a, b, n) not in seen:
                    seen.add((ln, a, b, n))
                    out.append(f"C6 doc-count drift: {name}:{ln} states {a}/{b} for a {n}/{n} harness count")
    return out

def check_doc_counts():
    out = []
    for p in doc_files():                                     # S3: whole bundle, not just README/MANIFEST
        out += _scan_counts(read(p), p.name)
    # full_admission signature (scan FULL text so a multi-line signature is still covered)
    ds = _load("deployment-protocol/harness/deploy_score.py")
    real = set(inspect.signature(ds.full_admission).parameters)
    sig_re = re.compile(r"full_admission\(([^)]*)\)")
    for rel in DOC_FILES_C6 + [DEPLOY_DOC]:
        if not (BUNDLE / rel).exists():
            continue
        for m in sig_re.finditer(read(BUNDLE / rel)):
            for tok in m.group(1).split(","):
                name = re.split(r"[=:\s]", tok.strip())[0].strip()
                if name and re.match(r"^[A-Za-z_]\w*$", name) and name not in real:
                    out.append(f"C6 signature drift: {rel} documents full_admission(...{name}...) "
                               f"but '{name}' is not a real parameter {tuple(sorted(real))}")
    # advertised inventory must be listed in MANIFEST
    man = read(BUNDLE / "MANIFEST.md") if (BUNDLE / "MANIFEST.md").exists() else ""
    for rel in ADVERTISED:
        if f"`{rel}`" not in man:                        # full relative path (not basename) — a path-drifted entry must NOT pass
            out.append(f"C6 inventory: advertised script {rel} is not listed in MANIFEST.md (full-path check)")
    # robustness-witness inventory: the robustness companion §6 must list EVERY witness by name,
    # the names DERIVED from robustness_harness.PROPS (so a missing/renamed/mis-counted bullet drifts —
    # the "five vs six" class, structurally; cf. gen_api_doc deriving the API surface from signatures).
    rcomp = next((BUNDLE / r for r in ("robustness-companion/Robustness of the Cross-Layer Separation — "
                  "Margin, Ledger-Invariance, and Portability.md",) if (BUNDLE / r).exists()), None)
    if rcomp is not None:
        rtxt = read(rcomp)
        for nm in [name for name, _ in _load("robustness-companion/harness/robustness_harness.py").PROPS]:
            if f"**{nm}**" not in rtxt:
                out.append(f"C6 robustness-witness drift: robustness companion does not list '**{nm}**' "
                           f"(witness name derived from robustness_harness.PROPS) — §6 witness list is stale vs code")
    return out

# ----------------------------------------------------------------------------- C6b harness/README inventory
# Every runnable harness/*.py must be enumerated (backtick-listed) in harness/README.md, the directory's
# own reference doc. A script present in harness/ but absent from harness/README is inventory-drift the
# count-checks miss (live: teeth_audit.py was advertised by root README + MANIFEST yet undocumented in
# harness/README). The `txt` override is for the selftest tooth; default reads the live file.
def check_harness_readme(txt=None):
    readme = HARNESS / "README.md"
    if txt is None:
        if not readme.exists():
            return ["C6 harness/README.md is MISSING"]
        txt = read(readme)
    return [f"C6 harness-README inventory: {p.name} present in harness/ but not backtick-listed in "
            f"harness/README.md — every runnable harness script must be documented there"
            for p in sorted(HARNESS.glob("*.py")) if f"`{p.name}`" not in txt]

# ----------------------------------------------------------------------------- C7 vacuum (substrate-independent check())
# A check() whose boolean constant-folds to a literal — no dependence on the declared substrate —
# certifies nothing: it passes regardless of correctness. This is the class that produced the old
# P4 `Fr(1,1)==1`, P9 `2==2`, and the deleted P9 `M_default==Fr(1)`. (A vacuum gives a skeptic room to
# discredit the whole battery.) C7 AST-scans every `check(...)` and flags it when the boolean folds to a
# substrate-independent constant — a comparison (both sides fold), a boolean `and`/`or`/`not` combination
# whose EVERY leaf folds, or constant membership in a literal tuple/list. Folding covers literals,
# Fr/Fraction, len(<tuple-shape>), arithmetic, a tuple/list of constants, and locals proven constant in
# source order. Conservative: only PROVABLE constants are flagged (near-zero false positive);
# it does NOT chase the harder "substrate-derived but constant at this baseline" class (handled by
# deletion + teeth_audit per-prop mutation). A `check(...)` tagged `# vacuum-ok` on its line is
# whitelisted (a disclosed structural identity, e.g. a generic Galois fact).
_FR_NAMES = {"Fr", "Fraction"}

def _unwrap_slice(s):
    return s.value if s.__class__.__name__ == "Index" else s   # py3.8 ast.Index compat

def _shape(node, env):
    """Structural element-list of a tuple/list (independent of element VALUES); else None."""
    if isinstance(node, (ast.Tuple, ast.List)):
        return list(node.elts)
    if isinstance(node, ast.Name):
        return env["_shapes"].get(node.id)
    if isinstance(node, ast.Subscript):
        base = _shape(node.value, env); sl = _unwrap_slice(node.slice)
        if base is not None and isinstance(sl, ast.Constant) and isinstance(sl.value, int):
            i = sl.value
            if -len(base) <= i < len(base):
                return _shape(base[i], env)
    return None

def _fold(node, env):
    """(is_const, value): conservative fold over literals, Fr/Fraction, len(tuple-shape), +−*/ // , unary −, const locals."""
    from fractions import Fraction
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, bool)):
        return True, node.value
    if isinstance(node, ast.Name):
        return (True, env["_consts"][node.id]) if node.id in env["_consts"] else (False, None)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        ok, v = _fold(node.operand, env); return (True, -v) if ok else (False, None)
    if isinstance(node, ast.BinOp):
        (lo, lv), (ro, rv) = _fold(node.left, env), _fold(node.right, env)
        if lo and ro:
            try:
                o = node.op
                if isinstance(o, ast.Add): return True, lv + rv
                if isinstance(o, ast.Sub): return True, lv - rv
                if isinstance(o, ast.Mult): return True, lv * rv
                if isinstance(o, ast.Div): return True, Fraction(lv) / Fraction(rv)
                if isinstance(o, ast.FloorDiv): return True, lv // rv
            except Exception:
                return False, None
        return False, None
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        if node.func.id in _FR_NAMES:
            a = [_fold(x, env) for x in node.args]
            if a and all(ok for ok, _ in a):
                try: return True, Fraction(*[v for _, v in a])
                except Exception: return False, None
        if node.func.id == "len" and len(node.args) == 1:
            sh = _shape(node.args[0], env)
            if sh is not None:
                return True, len(sh)
    if isinstance(node, (ast.Tuple, ast.List)):                # tuple/list of constants folds (constant membership)
        a = [_fold(x, env) for x in node.elts]
        if a and all(ok for ok, _ in a):
            return True, tuple(v for _, v in a)
    return False, None

def _vacuous(node, env):
    """True iff the check()'s boolean folds to a substrate-INDEPENDENT constant (certifies nothing):
       a top-level comparison whose both sides fold (incl. constant membership `c in (c1, c2)`), or a
       boolean and/or/not combination whose EVERY leaf is itself such a folding comparison. Conservative:
       a BARE `check(False, ...)` / `check(True)` (the unreachable-guard idiom inside a try/except) and any
       substrate-dependent leaf keep the check green, so a real teeth-bearing check() is never falsely
       flagged."""
    if isinstance(node, ast.BoolOp):
        return all(_vacuous(v, env) for v in node.values)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return _vacuous(node.operand, env)
    if isinstance(node, ast.Compare):
        return all(ok for ok, _ in (_fold(p, env) for p in [node.left] + list(node.comparators)))
    return False                                          # bare constant / Name / Call → not a folding compare (no false-positive on check(False, ...))

def _tainted_names(fn):
    """Names bound by ANYTHING other than a simple `Name = <expr>` Assign — AugAssign (e.g. a runtime
       counter `nondegen += 1`), tuple/list unpack, for-/with-/comprehension-targets, function params —
       are NEVER treated as constant (avoids a false positive on a runtime-mutated local)."""
    bad = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.AugAssign):
            for t in ast.walk(n.target):
                if isinstance(t, ast.Name): bad.add(t.id)
        elif isinstance(n, (ast.For, ast.AsyncFor)):
            for t in ast.walk(n.target):
                if isinstance(t, ast.Name): bad.add(t.id)
        elif isinstance(n, ast.Assign):
            for tgt in n.targets:
                if not isinstance(tgt, ast.Name):             # unpack / subscript / attribute target
                    for t in ast.walk(tgt):
                        if isinstance(t, ast.Name): bad.add(t.id)
        elif isinstance(n, ast.comprehension):
            for t in ast.walk(n.target):
                if isinstance(t, ast.Name): bad.add(t.id)
        elif isinstance(n, ast.withitem) and n.optional_vars is not None:
            for t in ast.walk(n.optional_vars):
                if isinstance(t, ast.Name): bad.add(t.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            aa = n.args
            for a in getattr(aa, "posonlyargs", []) + aa.args + aa.kwonlyargs:
                bad.add(a.arg)
    return bad

def _scan_block(stmts, env, out, name, lines):
    for st in stmts:
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue                                          # scanned independently with its own fresh env
        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
            t = st.targets[0].id
            env["_consts"].pop(t, None); env["_shapes"].pop(t, None)
            if t not in env["_tainted"]:                      # runtime-mutated locals never count as const
                ok, v = _fold(st.value, env)
                if ok: env["_consts"][t] = v
                sh = _shape(st.value, env)
                if sh is not None: env["_shapes"][t] = sh
        elif (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
              and isinstance(st.value.func, ast.Name) and st.value.func.id == "check"
              and st.value.args and _vacuous(st.value.args[0], env)):
            ln = st.value.lineno; line = lines[ln - 1] if 0 <= ln - 1 < len(lines) else ""
            if "vacuum-ok" not in line:
                out.append(f"C7 vacuum: {name}:{ln} check(...) constant-folds (substrate-independent, "
                           f"certifies nothing) — make it teeth-bearing, delete, or tag `# vacuum-ok`")
        for attr in ("body", "orelse", "finalbody"):
            sub = getattr(st, attr, None)
            if sub:
                _scan_block(sub, env, out, name, lines)

def check_vacuous():
    out = []
    for p in py_files():
        src = read(p)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        lines = src.splitlines()
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                _scan_block(fn.body, {"_consts": {}, "_shapes": {}, "_tainted": _tainted_names(fn)}, out, p.name, lines)
        # also scan MODULE-LEVEL statements (e.g. a check() under `if __name__ == "__main__":`) — these are
        # not inside any FunctionDef and were previously unscanned. _scan_block skips nested defs/classes, so
        # function bodies are not double-scanned; it recurses into if/for/with blocks, catching __main__ checks.
        _scan_block(tree.body, {"_consts": {}, "_shapes": {}, "_tainted": _tainted_names(tree)}, out, p.name, lines)
    return out

# ----------------------------------------------------------------------------- C8 hidden chars (zero-width / bidi)
# No raw zero-width / bidi-control codepoint in any published file — a hidden char is invisible metadata
# (watermark / paste artefact). A deliberate test fixture needing such a char must use a visible \uXXXX
# escape in source, never a raw invisible byte.
_HIDDEN_CPS = {0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2060, 0x2061, 0x2062, 0x2063, 0x2064,
               0xFEFF, 0x00AD, 0x180E, 0x2028, 0x2029, 0x202A, 0x202B, 0x202C, 0x202D, 0x202E,
               0x2066, 0x2067, 0x2068, 0x2069}

def check_hidden():
    out = []
    for p in doc_files() + py_files() + json_files():
        for ln, line in enumerate(read(p).splitlines(), 1):
            cp = next((ord(ch) for ch in line if ord(ch) in _HIDDEN_CPS), None)
            if cp is not None:
                out.append(f"C8 hidden char: {p.name}:{ln} contains U+{cp:04X} (zero-width/bidi) — remove it, "
                           f"or use a visible \\uXXXX escape for a deliberate fixture")
    return out

# ----------------------------------------------------------------------------- C9 metadata leak (tooling / version-churn)
# Published text must not reveal the development apparatus: AI-tooling/authorship traces, or
# revision / version-churn labels. Citation of the EXTERNAL anchor's version — NC2.5 v2.1 — is
# scholarly and whitelisted (any vX.Y in an NC2.5/axiomatic/DOI context).
_TOOLING = ("claude", "anthropic", "openai", "chatgpt", "copilot", " codex",
            "ai-generated", "llm-assisted", "language-model-assisted", "generated by claude", "developed by")
_CHURN_SUB = ("for lineage", "prior fix", "after the fix", "fixed crutch", "regression that re-introduce",
              "removed in a prior fix", "removed in prior fixes", "consolidation in preparation",
              "in preparation", "future consolidation", "consolidating revision", "v2.1 mark",
              "original v2", "stable across companion")
_CHURN_RE = [re.compile(r"\b(companion|trifecta) v\d"), re.compile(r"\bv\d note\b"),
             re.compile(r"\bv\d (sketch|alternative|extension)\b")]
_VER_RE = re.compile(r"(?<![\w.])v\d+\.\d+\b")            # dotted version label (v1.0 / v2.0 / v2.1 / v3.0)
_CITE_CTX = ("nc2.5", "navigational cybernetics", "axiomatic", "doi 10.17605", "core anchor")
# Review-process / verification-infrastructure vocabulary: published text must not reveal the internal
# review process — review-tier labels, severity tallies, round counts, process dates/claims, internal
# tooling names. Factual code-behaviour pass-counts ("9/9 propositions verified") are PERMITTED and do
# not match these patterns.
_RULE28_CS = [re.compile(p) for p in (                   # case-sensitive (severity-tally casing IS the signal)
    r"\b\d+ HIGH\b", r"\bMEDIUM\s*[×x]\s*\d", r"\bLOW\s*[×x]\s*\d", r"\bPlan v\d")]
_RULE28_CI = [re.compile(p, re.I) for p in (             # case-insensitive process vocabulary
    r"\btier[ -]?[1-9]\b", r"\btier[ -]?1[ab]\b", r"\bmeta-q\b",     # Tier-1 / Tier 3 / tier 1 / Tier-1B (F1: hyphen/3+/case)
    r"post-audit", r"external review", r"cards-first", r"wt-append", r"tier-protocol", r"cascade-audit",
    r"\bpassports?\b",     # internal tooling name (verification-infrastructure)
    r"\b(?:ten|\d+) rounds?\b", r"kind:(?:card|tier_seal|coherence_map|fix|finding|decision)")]

def check_metadata():
    out = []
    for p in doc_files() + py_files() + json_files():
        for ln, line in enumerate(read(p).splitlines(), 1):
            low = line.lower()
            t = next((t for t in _TOOLING if t in low), None)
            if t:
                out.append(f"C9 tooling-leak: {p.name}:{ln} contains '{t.strip()}'")
            c = next((rx.pattern for rx in _CHURN_RE if rx.search(low)), None) or \
                next((s for s in _CHURN_SUB if s in low), None)
            if c:
                out.append(f"C9 fix-history/roadmap-version leak: {p.name}:{ln} matches '{c}'")
            for m in _VER_RE.finditer(low):
                i = m.start(); win = low[max(0, i - 40): i + 40]
                if not any(cc in win for cc in _CITE_CTX):
                    out.append(f"C9 version leak: {p.name}:{ln} version token '{m.group()}' outside an NC2.5 citation context")
                    break
            r28 = next((rx.pattern for rx in _RULE28_CS if rx.search(line)), None) or \
                  next((rx.pattern for rx in _RULE28_CI if rx.search(line)), None)
            if r28:
                out.append(f"C9 audit-metadata leak (Rule 28): {p.name}:{ln} matches /{r28}/")
    return out

# ----------------------------------------------------------------------------- C10 required-document inventory
# S1: the gate must assert the bundle's required DOCUMENTS exist. Before this, deleting any required .md
# (root README, a corpus work, the deployment doc) still reported "0 drift" — every check read a doc only
# `if it exists`, and presence was never asserted. The required set is SINGLE-SOURCED from MANIFEST's
# `Documents` table (every backtick-quoted *.md path) plus the always-required core, so it cannot drift from
# MANIFEST. (S8: running this BEFORE selftest turns a missing doc into a clean finding instead of a
# FileNotFoundError stack-trace from selftest's hardcoded reads.)
def _required_docs():
    core = ["README.md", "MANIFEST.md", "harness/README.md"]
    man = BUNDLE / "MANIFEST.md"
    derived = re.findall(r"`([^`]+\.(?:md|json))`", read(man)) if man.exists() else []
    seen, docs = set(), []
    for rel in core + [d.strip() for d in derived]:
        if rel and rel not in seen:
            seen.add(rel); docs.append(rel)
    return docs

def check_required_docs(required=None):
    docs = _required_docs() if required is None else required
    return [f"C10 required-doc: {rel} is MISSING from the bundle" for rel in docs if not (BUNDLE / rel).exists()]

# ----------------------------------------------------------------------------- self-test (proves teeth)
def selftest():
    def need(cond, msg):
        if not cond:                                     # NOT `assert`: survives `python -O` — the
            raise AssertionError(msg)                     # very assert-discipline C2 enforces on other files
    # C2 detector must flag an assert line
    need(ASSERT_RE.match("    assert x == y"), "selftest: C2 regex does not catch assert")
    # C3 banlist must contain the family drift and the nu/E conflation
    need(any(b in "x family(n, materialise=False) y" for b in BANNED), "selftest: C3 misses family drift")
    need(any(b in "axis whose morphism forgets" for b in BANNED), "selftest: C3 misses nu/E conflation")
    # C1 source-of-truth: family's real signature has no 'materialise' — a documented one would flag
    need("materialise" not in set(real_params("family")), "selftest: family real signature drifted")
    # C5 entrypoint: advertised list maintained (every path present) + the prior-incident module
    # (deploy_score, whose absence let a scorer-less benchmark slip review) imports clean — absent or
    # un-importable advertised script => this selftest itself fails.
    need(ADVERTISED and all((BUNDLE / r).exists() for r in ADVERTISED),
         "selftest: C5 advertised list stale — an advertised script is missing from the bundle")
    _import_file(BUNDLE / "deployment-protocol/harness/deploy_score.py")
    # C2/C3 whole-bundle coverage: the scan must REACH the nested deployment + robustness trees,
    # not just root + harness/ (a function-local assert / banned phrase there must be scannable).
    pyf = py_files()
    need(any("deployment-protocol" in str(p) for p in pyf), "selftest: py_files must recurse into deployment-protocol")
    need(any("robustness-companion" in str(p) for p in pyf), "selftest: py_files must recurse into robustness-companion")
    need(all(not _excluded(p) for p in pyf), "selftest: excluded dirs (_safety-net/__pycache__) must be filtered out")
    # C6: counts + signature are code-derived (a drift in either reds the gate)
    cc = dict(_code_counts())
    need(cc["robustness"] == 6 and cc["negative"] == 7 and cc["propositions"] == 9,
         f"selftest: C6 code-derived counts must be robustness 6 / negative 7 / propositions 9, got {cc}")
    _ds = _load("deployment-protocol/harness/deploy_score.py")
    need(set(inspect.signature(_ds.full_admission).parameters) == {"decl", "observable_audit", "bc_audit"},
         "selftest: C6 full_admission signature drifted from (decl, observable_audit, bc_audit)")
    # C6 count teeth (S3): a stale pass-count adjacent to its anchor is flagged; correct counts are not;
    # and distant math fractions (FD-5 values) are NOT mistaken for pass-counts.
    need(_scan_counts("verified: 5/5 propositions", "x.md"), "selftest: C6 must flag a stale 5/5 propositions")
    need(_scan_counts("robustness_harness.py (5/5)", "x.md"), "selftest: C6 must flag a stale 5/5 robustness_harness count")
    need(not _scan_counts("9/9 propositions; 7/7 negative controls; 6/6 robustness witnesses", "x.md"),
         "selftest: C6 must NOT flag the correct code counts")
    need(not _scan_counts("the FD-5 gap value x^2 -> 10000/9 and 3x+1 -> 122/5", "robustness.md"),
         "selftest: C6 must NOT flag distant math fractions as pass-counts (FP guard)")
    need(not _scan_counts("the finite_state_harness.py toy uses ratio 1/2 at the threshold", "robustness.md"),
         "selftest: C6 must NOT flag a math fraction (a≠b) adjacent to a harness basename (F2 over-rejection guard)")
    # C6 robustness-witness teeth: every PROPS name is listed in the companion §6 (live), and the
    # detector distinguishes a present name from an absent one (so a dropped/renamed witness drifts).
    _rprops = [name for name, _ in _load("robustness-companion/harness/robustness_harness.py").PROPS]
    _rtxt = read(BUNDLE / "robustness-companion/Robustness of the Cross-Layer Separation — "
                          "Margin, Ledger-Invariance, and Portability.md")
    need(all(f"**{nm}**" in _rtxt for nm in _rprops),
         "selftest: C6 robustness companion §6 must list every PROPS witness by name")
    need("**finite-reduction (Thm R)**" in _rtxt and "**NONEXISTENT-WITNESS**" not in _rtxt,
         "selftest: C6 robustness-witness detector must distinguish present from absent")
    # C7 vacuum detector teeth: a constant-folding compare is flagged; a substrate compare is not;
    # and the LIVE bundle must currently be vacuum-free (CH-1 deleted the P9 vacuums).
    def _vac(expr):
        return _vacuous(ast.parse(expr, mode="eval").body, {"_consts": {}, "_shapes": {}})
    need(_vac("2 == 2") and _vac("Fr(1, 1) == 1"), "selftest: C7 must flag a constant-folding check()")
    need(not _vac("S.tau(g) == 0"), "selftest: C7 must NOT flag a substrate compare")
    need(_vac("2 == 2 and 3 == 3") and _vac("1 in (1, 2)"),
         "selftest: C7 must flag a constant-folding BoolOp / constant membership (BoolOp + Tuple coverage)")
    need(not _vac("S.C == 3 and S.tau(g) == 0"),
         "selftest: C7 must NOT flag a BoolOp with a substrate-dependent leaf")
    _livevac = check_vacuous()
    need(_livevac == [], f"selftest: C7 finds a live vacuum (bundle must be 0 after CH-1): {_livevac}")
    # C7 MODULE-LEVEL coverage tooth: a check() at module scope (e.g. under `if __name__`) must be caught,
    # not only checks inside function bodies (check_vacuous now scans tree.body, not just FunctionDefs).
    def _modvac(src):
        t = ast.parse(src); o = []
        _scan_block(t.body, {"_consts": {}, "_shapes": {}, "_tainted": _tainted_names(t)}, o, "<mod>", src.splitlines())
        return o
    need(_modvac('if __name__ == "__main__":\n    check(2 == 2)\n'), "selftest: C7 must catch a MODULE-LEVEL vacuum (under if __name__)")
    need(not _modvac('Z = run()\nif __name__ == "__main__":\n    check(Z == 0)\n'), "selftest: C7 must NOT flag a substrate module-level check")
    # C8 teeth: the hidden set covers ZWSP/BOM; the live bundle has no raw hidden char.
    need(0x200B in _HIDDEN_CPS and 0xFEFF in _HIDDEN_CPS, "selftest: C8 hidden-set must include ZWSP/BOM")
    _liveh = check_hidden()
    need(_liveh == [], f"selftest: C8 finds a live hidden char (must be 0): {_liveh}")
    # C8/C9 JSON coverage tooth: published .json files are in the scanned set (deployment_schema.json).
    need(any(p.suffix == ".json" for p in json_files()), "selftest: C8/C9 must scan published .json (e.g. deployment_schema.json)")
    # C9 teeth: a roadmap version label and a tooling trace are flagged; the NC2.5 v2.1 citation is NOT.
    def _meta_hits(line):
        low = line.lower(); h = []
        if any(t in low for t in _TOOLING): h.append("tool")
        if any(rx.search(low) for rx in _CHURN_RE) or any(s in low for s in _CHURN_SUB): h.append("churn")
        for m in _VER_RE.finditer(low):
            i = m.start()
            if not any(cc in low[max(0, i - 40): i + 40] for cc in _CITE_CTX):
                h.append("ver"); break
        return h
    need(_meta_hits("deferred to companion v2.0"), "selftest: C9 must flag a roadmap version label")
    need(_meta_hits("developed by the assistant"), "selftest: C9 must flag a tooling trace")
    need(not _meta_hits("anchored to NC2.5 v2.1, DOI 10.17605/OSF.IO/NHTC5"),
         "selftest: C9 must NOT flag the NC2.5 v2.1 citation anchor")
    need(_meta_hits("a consolidating revision of NC2.5 is in preparation; remains compatible with that future consolidation"),
         "selftest: C9 must flag a forthcoming-revision roadmap leak (in preparation / future consolidation / consolidating revision)")
    # S2 teeth: C9 now catches the Rule-28 review-process vocabulary (Tier / rounds / severity / process
    # names); a factual code-behaviour pass-count is NOT flagged (the permitted carve-out).
    def _r28(s):
        return any(rx.search(s) for rx in _RULE28_CS) or any(rx.search(s) for rx in _RULE28_CI)
    need(_r28("This passed Tier 1 verification across ten rounds.") and _r28("0 HIGH after a cards-first pass"),
         "selftest: C9 must flag Rule-28 vocabulary (Tier / rounds / HIGH / cards-first)")
    need(not _r28("9/9 propositions verified by direct enumeration; 6/6 robustness witnesses"),
         "selftest: C9 must NOT flag a factual code-behaviour pass-count")
    need(_r28("Earlier passport metadata or working-drafts"),
         "selftest: C9 must flag the Corpus-Passport tooling token (passport / passports)")
    _livem = check_metadata()
    need(_livem == [], f"selftest: C9 finds a live metadata leak (must be 0): {_livem}")
    # C10 teeth (S1): a missing required doc is flagged; the live bundle has all required docs; the required
    # set is derived from MANIFEST (the 6 docs + 3 core => >= 9).
    need(check_required_docs(["does-not-exist.md"]) and "MISSING" in check_required_docs(["does-not-exist.md"])[0],
         "selftest: C10 must flag a missing required doc")
    need(len(_required_docs()) >= 9, "selftest: C10 required-doc set must derive the bundle docs from MANIFEST (>=9)")
    _lived = check_required_docs()
    need(_lived == [], f"selftest: C10 finds a missing required doc in the live bundle (must be 0): {_lived}")
    # C6b teeth: live harness/README enumerates every harness/*.py; dropping one from the README → flagged.
    need(check_harness_readme() == [], "selftest: C6 harness-README inventory must be clean on the live bundle")
    _hdrop = read(HARNESS / "README.md").replace("`teeth_audit.py`", "`_gone.py`")
    need(any("teeth_audit.py" in m for m in check_harness_readme(_hdrop)),
         "selftest: C6 harness-README inventory must flag a harness script dropped from the README")
    # S4 teeth: every .py advertised in MANIFEST is in the C5 ADVERTISED list (else a MANIFEST-promised script
    # could be deleted/un-importable without C5 noticing). check_bundle itself is the runner, not advertised.
    _man_py = {b.split("/")[-1] for b in re.findall(r"`([^`]+\.py)`", read(BUNDLE / "MANIFEST.md"))}
    _adv_leaf = {r.split("/")[-1] for r in ADVERTISED} | {SELF.name}
    _unadv = sorted(b for b in _man_py if b not in _adv_leaf)
    need(not _unadv, f"selftest: S4 — MANIFEST advertises .py not in C5 ADVERTISED: {_unadv}")
    print("selftest: all detectors have teeth (C1 sig, C2 assert, C3 banlist whole-bundle, C5 entrypoints, "
          "C6 doc-count+signature+inventory, C7 vacuum-check, C8 hidden-char, C9 metadata-leak+Rule-28, "
          "C10 required-docs).")

if __name__ == "__main__":
    _docs_missing = check_required_docs()                    # S1/S8: a missing required doc → clean finding,
    if _docs_missing:                                        # reported BEFORE selftest (whose hardcoded reads
        print(f"DRIFT DETECTED ({len(_docs_missing)}):")     # would otherwise crash with a FileNotFoundError)
        for f in _docs_missing:
            print("  - " + f)
        sys.exit(1)
    selftest()
    findings = (check_signatures() + check_asserts() + check_banned() + check_api_block()
                + check_entrypoints() + check_doc_counts() + check_harness_readme() + check_vacuous()
                + check_hidden() + check_metadata() + check_required_docs())
    if findings:
        print(f"\nDRIFT DETECTED ({len(findings)}):")
        for f in findings:
            print("  - " + f)
        sys.exit(1)
    print(f"bundle consistency: OK — C1 signatures, C2 assert-discipline, C3 killed-phrases, "
          f"C4 API-from-code, C5 {len(ADVERTISED)}/{len(ADVERTISED)} advertised entrypoints import, "
          f"C6 doc-count+signature+inventory, C7 no-vacuum check(), C8 no-hidden-char, C9 no-metadata-leak, "
          f"C10 {len(_required_docs())} required docs present: 0 drift (stdlib only, whole-bundle scan).")
