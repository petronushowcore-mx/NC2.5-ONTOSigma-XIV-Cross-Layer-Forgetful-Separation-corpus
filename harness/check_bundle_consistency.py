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
  C6  doc count + inventory + parameter names — pass-counts (N/N) and witness names are
      derived from code; advertised paths must occur in the manifest. Documented full_admission
      parameter names must exist in its live signature, and a separate selftest pins the live
      parameter-name set. This does not compare argument order, kinds, annotations or defaults;
      full generated-signature equality is C4's separate finite-state API contract.
  C7  no-vacuum check() — a conservative AST scan of standalone check(...) statements.
      It flags comparisons and Boolean combinations whose leaves fold independently of the substrate,
      and truthy values recognized by the supported constant folder. Bare falsy values remain allowed
      as unconditional failure guards; disclose structural identities with `# vacuum-ok`.
      The supported folding and statement-block traversal are specified below.
  C8  declared-codepoint scan — report raw members of the declared zero-width, bidi and
      line-separator set in the selected text files; deliberate fixtures use visible escapes.
      This detector reports findings only; it never rewrites source files or watermarks.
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

# This checker excludes its own implementation from the scanned set: C3 carries
# the retired phrases and their negative fixtures verbatim. The file is still
# part of the distributed bundle; this scan does not check its own contents.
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
def _scan_asserts(src, name):
    """Report executable assert nodes; text in strings/comments is not a statement."""
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return [f"C2 assert-discipline: {name}:{exc.lineno} cannot parse Python ({exc.msg})"]
    nodes = sorted((n for n in ast.walk(tree) if isinstance(n, ast.Assert)),
                   key=lambda n: (n.lineno, n.col_offset))
    return [f"C2 assert-discipline: {name}:{n.lineno} uses `assert` (stripped under -O); "
            f"use check() or `if not ...: raise`" for n in nodes]

def check_asserts():
    return [finding for p in py_files() for finding in _scan_asserts(read(p), p.name)]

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

def _manifest_unadvertised(text):
    """Compare complete, case-sensitive backtick .py tokens with repository paths.

    POSIX paths are literal: no basename collapse or slash/dot normalization.
    Only this runner also permits its existing leaf-name prose reference.
    """
    paths = set(re.findall(r"`([^`\r\n]+\.py)`", text))
    allowed = set(ADVERTISED) | {"harness/" + SELF.name, SELF.name}
    return sorted(paths - allowed)


def check_entrypoints():
    out = [f"C5 inventory: MANIFEST script {rel} is not in ADVERTISED"
           for rel in _manifest_unadvertised(read(BUNDLE / "MANIFEST.md"))]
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
# Counts and witness names are code-derived. Advertised paths must be listed in MANIFEST.
# The signature check is one-way documented-name membership; the selftest separately pins
# the live name set. Parameter order, kinds, annotations and defaults are not compared.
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
        (re.compile(r"(\d+)/(\d+)\s+(?:propositions?|core checks)\b", re.I), cc["propositions"], False),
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
# A constant-only check does not measure correctness of the declared substrate.
# Truthy constant values always pass; bare falsy values serve as failure guards. This is the class that produced the old
# P4 `Fr(1,1)==1`, P9 `2==2`, and the deleted P9 `M_default==Fr(1)`. (A vacuum gives a skeptic room to
# discredit the whole battery.) C7 scans standalone `check(...)` expression statements in function/module
# bodies and nested body/else/finally blocks. It flags constant-only comparisons, Boolean trees whose
# every leaf folds, and truthy values recognized by _fold. Folding covers numeric/Boolean literals,
# positional Fr/Fraction and len(<tuple-shape>) calls without keywords, arithmetic,
# a tuple/list of constants, and supported simple local bindings in source order.
# Annotated assignments and assignment expressions taint their targets; those names are not folded. Nested blocks keep separate environments; names assigned there are forgotten at the
# join. This is a limited static analysis, not a proof about arbitrary Python execution;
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
    """(is_const, value): conservative fold over literals, positional Fr/Fraction and len, +−*/ // , unary −, supported locals."""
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
        if node.keywords:
            return False, None  # unsupported call syntax must not lose runtime inputs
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
    """Detect supported constant checks, retaining bare falsy failure guards.

    Comparisons and Boolean trees are flagged when every leaf is a supported constant.
    Other expressions are flagged only when _fold proves a truthy value, including a
    constant local. Thus check(False) remains an unconditional failure guard while
    check(True) is detected. Unknown or substrate-dependent leaves remain unflagged.
    This is conservative folding, not complete Python control-flow analysis.
    """
    if isinstance(node, ast.BoolOp):
        return all(_fold(v, env)[0] or _vacuous(v, env) for v in node.values)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return _fold(node.operand, env)[0] or _vacuous(node.operand, env)
    if isinstance(node, ast.Compare):
        return all(ok for ok, _ in (_fold(p, env) for p in [node.left] + list(node.comparators)))
    known, value = _fold(node, env)
    return known and bool(value)

def _tainted_names(fn):
    """Names bound by ANYTHING other than a simple `Name = <expr>` Assign — AugAssign (e.g. a runtime
       counter `nondegen += 1`), annotated assignments, assignment expressions, tuple/list unpack, for-/with-/comprehension-targets, function params —
       are NEVER treated as constant (avoids a false positive on a runtime-mutated local)."""
    bad = set()
    for n in ast.walk(fn):
        if isinstance(n, (ast.AugAssign, ast.AnnAssign, ast.NamedExpr)):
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
        has_blocks = False
        for attr in ("body", "orelse", "finalbody"):
            sub = getattr(st, attr, None)
            if sub:
                has_blocks = True
                child = dict(env, _consts=dict(env["_consts"]), _shapes=dict(env["_shapes"]))
                _scan_block(sub, child, out, name, lines)
        if has_blocks:
            # A branch's assignments are not facts about the following statement.
            # Forget them at the join; constants remain available inside their block.
            for node in ast.walk(st):
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                    env["_consts"].pop(node.id, None)
                    env["_shapes"].pop(node.id, None)

def _scan_vacuous(src, name):
    out = []
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return out                                        # C2 reports parse failures in the bundle gate
    lines = src.splitlines()
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            _scan_block(fn.body, {"_consts": {}, "_shapes": {}, "_tainted": _tainted_names(fn)}, out, name, lines)
    # Module statements are separate: _scan_block skips nested definitions, so
    # function bodies are not double-scanned. Nested body/else/finally blocks are visited.
    _scan_block(tree.body, {"_consts": {}, "_shapes": {}, "_tainted": _tainted_names(tree)}, out, name, lines)
    return out

def check_vacuous():
    return [finding for p in py_files() for finding in _scan_vacuous(read(p), p.name)]

# ----------------------------------------------------------------------------- C8 hidden chars (zero-width / bidi)
# Report the declared codepoints without modifying the inspected text. Deliberate fixtures
# use visible Unicode escapes. LF separates diagnostic lines; other Unicode separators
# remain in the scanned text. The scan is limited to doc_files/py_files/json_files.
_HIDDEN_CPS = {0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2060, 0x2061, 0x2062, 0x2063, 0x2064,
               0xFEFF, 0x00AD, 0x180E, 0x2028, 0x2029, 0x202A, 0x202B, 0x202C, 0x202D, 0x202E,
               0x2066, 0x2067, 0x2068, 0x2069}

def _scan_hidden(text, name):
    """Report the first declared codepoint per LF-delimited line, preserving Unicode separators."""
    out = []
    for ln, line in enumerate(text.split("\n"), 1):
        cp = next((ord(ch) for ch in line if ord(ch) in _HIDDEN_CPS), None)
        if cp is not None:
            out.append(f"C8 hidden char: {name}:{ln} contains U+{cp:04X} "
                       "(declared invisible/control/separator codepoint); inspect its provenance")
    return out


def check_hidden():
    return [row for p in doc_files() + py_files() + json_files()
            for row in _scan_hidden(read(p), p.name)]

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
    # C2 sees Python statements, including same-line forms, but not quoted source.
    a_src = "assert(False)\nif ready: assert ready\nready = True; assert ready\nassert ready\n"
    a_rows = _scan_asserts(a_src, "<forms>")
    need(len(a_rows) == 4 and all(f"<forms>:{ln} uses `assert`" in row
                                for ln, row in enumerate(a_rows, 1)),
         "C2.AST_FORMS: every executable assert form must be found at its source line")
    need(not _scan_asserts('text = """\nassert False\n"""\n# assert False\n', "<text>"),
         "C2.TEXT_ONLY: strings and comments must not be assert statements")
    a_bad = _scan_asserts("def broken(:\n", "<invalid>")
    need(len(a_bad) == 1 and "C2 assert-discipline: <invalid>:1 cannot parse Python" in a_bad[0],
         "C2.PARSE_ERROR: unreadable Python must not be reported clean")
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
    need(_scan_counts("verified: 8/8 core checks", "x.md"),
         "C6.core-count-stale: must flag a stale core-check count")
    need(not _scan_counts("9/9 core checks", "x.md"),
         "C6.core-count-correct: must accept the code-derived core-check count")
    need(not _scan_counts("a core ratio of 1/2; nine checks", "x.md"),
         "C6.core-count-fraction: unrelated arithmetic must not be a pass-count")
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
    # Unsupported binding/call forms must not retain stale constant knowledge.
    annotated = "def sample():\n    value = True\n    value: bool = measure()\n    check(value)\n"
    named = "def sample():\n    value = True\n    observe((value := measure()))\n    check(value)\n"
    need(not _scan_vacuous(annotated, "<annotated>"),
         "C7.ANNOTATED_BINDING: runtime annotation assignments must not reuse a prior constant")
    need(not _scan_vacuous(named, "<named>"),
         "C7.NAMED_BINDING: assignment expressions must not reuse a prior constant")
    need(not _scan_vacuous("check(Fr(1, denominator=measure()))\n", "<keyword>")
         and bool(_scan_vacuous("check(Fr(1, 2))\n", "<positional>")),
         "C7.CALL_KEYWORDS: unknown keyword calls are withheld; supported positional constants are found")
    # C7 source controls exercise both the predicate and the source/disclosure path.
    truth = _scan_vacuous("check(True)\ncheck(1)\ncheck(Fr(1))\ncheck((1, 2))\n"
                          "def sample():\n    accepted = True\n    check(accepted)\n", "<truth>")
    need({row.split(" check(")[0] for row in truth}
         == {f"C7 vacuum: <truth>:{ln}" for ln in (1, 2, 3, 4, 7)},
         "C7.TRUTHY_VALUES: supported truthy constants and local aliases must be found")
    logic = _scan_vacuous("check(False or True)\ncheck(True and True)\ncheck(not False)\n", "<logic>")
    need({row.split(" check(")[0] for row in logic}
         == {f"C7 vacuum: <logic>:{ln}" for ln in (1, 2, 3)},
         "C7.CONSTANT_LOGIC: Boolean trees made only of constants must be found")
    need(not _scan_vacuous("check(False)\ncheck(0)\ncheck(Fr(0))\n", "<guard>"),
         "C7.FAILURE_GUARD: bare falsy checks must remain usable as unconditional failures")
    need(not _scan_vacuous("check(S.good)\ncheck(S.good and True)\ncheck(not S.good)\n", "<model>"),
         "C7.MODEL_LEAF: an unknown or substrate-dependent leaf must not be declared constant")
    branch = "def sample(flag):\n    accepted = False\n    if flag:\n        accepted = True\n    check(accepted)\n"
    need(not _scan_vacuous(branch, "<branch>"),
         "C7.BRANCH_BINDING: a conditional assignment must not become an unconditional constant")
    inside = "def sample(flag):\n    if flag:\n        accepted = True\n        check(accepted)\n"
    need(len(_scan_vacuous(inside, "<inside>")) == 1,
         "C7.BRANCH_BINDING: known constants inside their assigning block must still be found")
    need(not _scan_vacuous("check(True)  # vacuum-ok\ncheck(2 == 2)  # vacuum-ok\n", "<identity>"),
         "C7.DISCLOSED: explicitly disclosed structural identities must remain allowed")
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
    # Literal contract list is independent of the detector's mutable membership set.
    for cp in (0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2060, 0x2061, 0x2062,
               0x2063, 0x2064, 0xFEFF, 0x00AD, 0x180E, 0x2028, 0x2029,
               0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069):
        rows = _scan_hidden("ordinary\nleft" + chr(cp) + "right", "<raw>")
        need(len(rows) == 1 and f"<raw>:2 contains U+{cp:04X}" in rows[0],
             "C8.RAW_CODEPOINTS: each declared raw codepoint must survive line handling and be reported")
    need(not _scan_hidden(r"visible \u200B \u2028 \u2029" + "\nordinary text\tand CRLF\r\n", "<visible>"),
         "C8.VISIBLE_CONTROL: visible escapes, ordinary text, tabs and CRLF must remain allowed")
    # The live selected bundle has no raw member of the declared set.
    need(0x200B in _HIDDEN_CPS and 0xFEFF in _HIDDEN_CPS, "selftest: C8 hidden-set must include ZWSP/BOM")
    _liveh = check_hidden()
    need(_liveh == [], f"selftest: C8 finds a live hidden char (must be 0): {_liveh}")
    # C8 JSON coverage tooth: published .json files are in the scanned set (deployment_schema.json).
    need(any(p.suffix == ".json" for p in json_files()), "selftest: C8 must scan published .json (e.g. deployment_schema.json)")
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
    wrong_paths = "`other/finite_state_harness.py` `other/check_bundle_consistency.py`"
    need(_manifest_unadvertised(wrong_paths)
         == ["other/check_bundle_consistency.py", "other/finite_state_harness.py"],
         "S4.PATH_IDENTITY: foreign directories must not inherit a known basename or runner exemption")
    exact_paths = " ".join(f"`{rel}`" for rel in ADVERTISED)
    exact_paths += " `harness/check_bundle_consistency.py` `check_bundle_consistency.py`"
    need(not _manifest_unadvertised(exact_paths),
         "S4.PATH_CONTROL: exact advertised paths and the runner's existing leaf reference must survive")
    _unadv = _manifest_unadvertised(read(BUNDLE / "MANIFEST.md"))
    need(not _unadv, f"selftest: S4 — MANIFEST advertises .py not in C5 ADVERTISED: {_unadv}")
    print("selftest: all detectors have teeth (C1 sig, C2 assert, C3 banlist whole-bundle, C5 entrypoints, "
          "C6 doc-count+signature+inventory, C7 vacuum-check, C8 hidden-char, "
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
                + check_hidden() + check_required_docs())
    if findings:
        print(f"\nDRIFT DETECTED ({len(findings)}):")
        for f in findings:
            print("  - " + f)
        sys.exit(1)
    print(f"bundle consistency: OK — C1 signatures, C2 assert-discipline, C3 killed-phrases, "
          f"C4 API-from-code, C5 {len(ADVERTISED)}/{len(ADVERTISED)} advertised entrypoints import, "
          f"C6 doc-count+signature+inventory, C7 no-vacuum check(), C8 no-hidden-char, "
          f"C10 {len(_required_docs())} required docs present: 0 drift (stdlib only, whole-bundle scan).")
