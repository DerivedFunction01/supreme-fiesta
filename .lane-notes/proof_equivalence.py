"""Pre-edit equivalence proofs for the battery cutover, second pass.

Compares the private loaders' outputs against the finalized seam's
outputs on the real inputs, BEFORE any consumer is edited. A FAIL
here stops the corresponding re-point.
"""

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "mining"))
sys.path.insert(0, str(ROOT / "harvest"))

import types  # noqa: E402

# The families package __init__ re-exports all seven families and
# resolves only on the Phase B union tree; stub the package path so
# families.battery loads standalone on this branch (pass-1 form).
_pkg = types.ModuleType("families")
_pkg.__path__ = [str(ROOT / "families")]
sys.modules["families"] = _pkg

from families.battery import battery_phrases, load_leaves, load_phrase_extract  # noqa: E402

LEAVES = ROOT / "harvest" / "build_leaves.py"
results = {}


def old_module_load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- Proof 1: residue 1, phrase sets (kmeans_extract vs seam) --------
import kmeans_extract as km  # noqa: E402

old_phrases = km.load_battery_phrases(str(LEAVES))
new_phrases = battery_phrases(load_leaves(LEAVES))
results["proof1_phrases_equal"] = old_phrases == new_phrases
results["proof1_old_n"] = len(old_phrases)
results["proof1_new_n"] = len(new_phrases)
results["proof1_symdiff"] = sorted(old_phrases ^ new_phrases)[:10]

# --- Proof 2: residue 2, leaves module + defs_census forms -----------
mod_old = old_module_load(LEAVES, "build_leaves")
lb = load_leaves(LEAVES)
results["proof2_L_equal"] = mod_old.L == lb.module.L
results["proof2_LEAVES_equal"] = list(mod_old.LEAVES) == list(lb.leaves)
results["proof2_entries_equal"] = [
    (e.id, e.cls, e.kind, e.query, e.source, e.role) for e in lb.entries
] == [tuple(str(x) for x in row) for row in mod_old.L]

import defs_census as dc  # noqa: E402

forms_old, per_old = dc.battery_forms(mod_old)
forms_new, per_new = dc.battery_forms(lb.module)
results["proof2_defs_forms_equal"] = forms_old == forms_new
results["proof2_defs_per_class_equal"] = dict(per_old) == dict(per_new)

# --- Proof 3a: residue 3, parsed-extract equality --------------------
eq_path = ROOT / "battery" / "eq.json"
eq_old = json.loads(eq_path.read_text())
eq_new = load_phrase_extract(eq_path).data
results["proof3_eq_data_equal"] = eq_old == eq_new
results["proof3_eq_comp_terms_equal"] = [e["term"] for e in eq_old["named_lists"]["EQUITY_COMP_KEYWORDS"]] == [
    e["term"] for e in eq_new["named_lists"]["EQUITY_COMP_KEYWORDS"]
]
results["proof3_eq_val_terms_equal"] = [e["term"] for e in eq_old["named_lists"]["VALUATION_MODELS"]] == [
    e["term"] for e in eq_new["named_lists"]["VALUATION_MODELS"]
]

core_path = ROOT / "battery" / "core.json"
with open(core_path) as fh:
    core_old = json.load(fh)
core_new = load_phrase_extract(core_path).data
results["proof3_core_data_equal"] = core_old == core_new

# --- Proof 3b: residue 3, acct_cik_diff generator_pool_gaps ----------
import acct_cik_diff as acd  # noqa: E402

sys.path.insert(0, str(ROOT / "harvest"))
from build_leaves import LEAVES as BL_LEAVES  # noqa: E402

leaf_q = " ".join(l["query"].lower() for l in BL_LEAVES)
gaps_old = acd.generator_pool_gaps(leaf_q)

import inspect  # noqa: E402

src = inspect.getsource(acd.generator_pool_gaps)
old_block = '''    battery_text = ""
    for bp in _glob.glob(str(REPO / "battery" / "*.json")):
        battery_text += Path(bp).read_text(errors="ignore").lower()
'''
new_block = '''    battery_text = ""
    for bp in _glob.glob(str(REPO / "battery" / "*.json")):
        battery_text += json.dumps(load_phrase_extract(bp).data).lower()
'''
assert old_block in src, "acct_cik_diff block not found verbatim"
src_new = src.replace(old_block, new_block)
ns = dict(vars(acd))
ns["load_phrase_extract"] = load_phrase_extract
exec(src_new, ns)
gaps_new = ns["generator_pool_gaps"](leaf_q)
results["proof3_acct_gaps_equal"] = gaps_old == gaps_new
results["proof3_acct_gaps_n"] = len(gaps_old)
if gaps_old != gaps_new:
    results["proof3_acct_only_old"] = [g for g in gaps_old if g not in gaps_new][:10]
    results["proof3_acct_only_new"] = [g for g in gaps_new if g not in gaps_old][:10]

print(json.dumps(results, indent=1, default=str))
fails = [k for k, v in results.items() if k.endswith("_equal") and v is not True]
print("FAILS:", fails if fails else "none")
