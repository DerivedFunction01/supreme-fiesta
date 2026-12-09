# Compiler step-7 landing gate

TREE_SHA 1ec28f7b0e1bbe45061cba8868550ffb5cca4bea
SUITES_EXIT 1
REPROOF_SUITES_EXIT 1
VERDICT RED

## suites leg tail
```
help: Organize imports
   |
10 |
11 + from generator2.cooccurrence import WIDTHS as GENERATOR_NEAR_WIDTHS
12 +
13 | from derivative_user.engine.families.eftsleaf import (
--------------------------------------------------------------------------------
26 | )
   - from generator2.cooccurrence import WIDTHS as GENERATOR_NEAR_WIDTHS
27 |
   |

I001 [*] Import block is un-sorted or un-formatted
  --> derivative_user/engine/families/tests/test_twostage.py:7:1
   |
 5 |   """
 6 |
 7 | / from __future__ import annotations
 8 | |
 9 | | import unittest
10 | |
11 | | from derivative_user.engine.families.twostage import (
12 | |     ATOM_KINDS,
13 | |     FORM_SLOTS,
14 | |     AnchorKind,
15 | |     NodeKind,
16 | |     ParadigmRef,
17 | |     Slot,
18 | |     SlotRole,
19 | |     StructureForm,
20 | |     StructureTemplate,
21 | |     SubjectClass,
22 | |     TemplateError,
23 | |     TemplateNode,
24 | |     YearComponent,
25 | |     YearRelation,
26 | |     substitute,
27 | | )
28 | | from generator2.contracts import RiskClass
29 | | from generator2.cooccurrence import (
30 | |     AndExpr,
31 | |     CooccurrenceSpec,
32 | |     LegExpr,
33 | |     NearPair,
34 | |     NotExpr,
35 | | )
36 | | from generator2.stock.paradigms import ParadigmForm, ParadigmRecord
   | |___________________________________________________________________^
help: Organize imports
   |
10 |
11 + from generator2.contracts import RiskClass
12 + from generator2.cooccurrence import (
13 +     AndExpr,
14 +     CooccurrenceSpec,
15 +     LegExpr,
16 +     NearPair,
17 +     NotExpr,
18 + )
19 + from generator2.stock.paradigms import ParadigmForm, ParadigmRecord
20 +
21 | from derivative_user.engine.families.twostage import (
--------------------------------------------------------------------------------
37 | )
   - from generator2.contracts import RiskClass
   - from generator2.cooccurrence import (
   -     AndExpr,
   -     CooccurrenceSpec,
   -     LegExpr,
   -     NearPair,
   -     NotExpr,
   - )
   - from generator2.stock.paradigms import ParadigmForm, ParadigmRecord
38 |
   |

Found 2 errors.
[*] 2 fixable with `--fix`.
==> ruff format check
==> ruff lint check
```

## suites re-proof tail
```
help: Organize imports
   |
10 |
11 + from generator2.cooccurrence import WIDTHS as GENERATOR_NEAR_WIDTHS
12 +
13 | from derivative_user.engine.families.eftsleaf import (
--------------------------------------------------------------------------------
26 | )
   - from generator2.cooccurrence import WIDTHS as GENERATOR_NEAR_WIDTHS
27 |
   |

I001 [*] Import block is un-sorted or un-formatted
  --> derivative_user/engine/families/tests/test_twostage.py:7:1
   |
 5 |   """
 6 |
 7 | / from __future__ import annotations
 8 | |
 9 | | import unittest
10 | |
11 | | from derivative_user.engine.families.twostage import (
12 | |     ATOM_KINDS,
13 | |     FORM_SLOTS,
14 | |     AnchorKind,
15 | |     NodeKind,
16 | |     ParadigmRef,
17 | |     Slot,
18 | |     SlotRole,
19 | |     StructureForm,
20 | |     StructureTemplate,
21 | |     SubjectClass,
22 | |     TemplateError,
23 | |     TemplateNode,
24 | |     YearComponent,
25 | |     YearRelation,
26 | |     substitute,
27 | | )
28 | | from generator2.contracts import RiskClass
29 | | from generator2.cooccurrence import (
30 | |     AndExpr,
31 | |     CooccurrenceSpec,
32 | |     LegExpr,
33 | |     NearPair,
34 | |     NotExpr,
35 | | )
36 | | from generator2.stock.paradigms import ParadigmForm, ParadigmRecord
   | |___________________________________________________________________^
help: Organize imports
   |
10 |
11 + from generator2.contracts import RiskClass
12 + from generator2.cooccurrence import (
13 +     AndExpr,
14 +     CooccurrenceSpec,
15 +     LegExpr,
16 +     NearPair,
17 +     NotExpr,
18 + )
19 + from generator2.stock.paradigms import ParadigmForm, ParadigmRecord
20 +
21 | from derivative_user.engine.families.twostage import (
--------------------------------------------------------------------------------
37 | )
   - from generator2.contracts import RiskClass
   - from generator2.cooccurrence import (
   -     AndExpr,
   -     CooccurrenceSpec,
   -     LegExpr,
   -     NearPair,
   -     NotExpr,
   - )
   - from generator2.stock.paradigms import ParadigmForm, ParadigmRecord
38 |
   |

Found 2 errors.
[*] 2 fixable with `--fix`.
==> ruff format check
==> ruff lint check
```
