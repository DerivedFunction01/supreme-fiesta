# G-17 growth III branch gate

TREE_SHA 5a513681b245f6c84ada356aab56e1302af79d8e
CHECK_EXIT 1
REPROOF_EXIT 1
VERDICT RED

## check leg tail
```
10 | | from generator2 import quantities
11 | | from generator2.records import UnresolvedReference
12 | | from generator2.stock import arrays
   | |___________________________________^
help: Organize imports
   |
9  | import pytest
10 +
11 | from generator2 import quantities
   |

I001 [*] Import block is un-sorted or un-formatted
  --> generator2/tests/test_state.py:3:1
   |
 1 |   """StateRecord computation and projections (spec §3.4)."""
 2 |
 3 | / from __future__ import annotations
 4 | |
 5 | | import pytest
 6 | | from generator2.contracts import (
 7 | |     ActionKind,
 8 | |     ActionLeg,
 9 | |     ActionPlan,
10 | |     NonuseSemantics,
11 | |     PositionState,
12 | |     RiskClass,
13 | | )
14 | | from generator2.records import Refusal
15 | | from generator2.state import (
16 | |     Corroboration,
17 | |     DesignationStatus,
18 | |     ListSlotProof,
19 | |     build_state,
20 | | )
   | |_^
help: Organize imports
  |
5 | import pytest
6 +
7 | from generator2.contracts import (
  |

I001 [*] Import block is un-sorted or un-formatted
  --> generator2/tests/test_table_engine.py:5:1
   |
 3 |   cells from placed pairs' facts; an unattested era refuses."""
 4 |
 5 | / from __future__ import annotations
 6 | |
 7 | | import random
 8 | | import re
 9 | | from dataclasses import replace as dc_replace
10 | |
11 | | import pytest
12 | | from generator2 import composer, engine, table_engine
13 | | from generator2.contracts import (
14 | |     ActionKind,
15 | |     ActionLeg,
16 | |     ActionPlan,
17 | |     EraId,
18 | |     Persona,
19 | |     RiskClass,
20 | | )
21 | | from generator2.records import UnattestedCrossing
22 | | from generator2.stock import tables
   | |___________________________________^
23 |
24 |   _YEAR_PAIR_RE = re.compile(r"\byear\s+year\b", re.I)
   |
help: Organize imports
   |
11 | import pytest
12 +
13 | from generator2 import composer, engine, table_engine
   |

Found 15 errors.
[*] 15 fixable with `--fix`.
==> ruff format check
==> ruff lint check
```

## check re-proof tail
```
10 | | from generator2 import quantities
11 | | from generator2.records import UnresolvedReference
12 | | from generator2.stock import arrays
   | |___________________________________^
help: Organize imports
   |
9  | import pytest
10 +
11 | from generator2 import quantities
   |

I001 [*] Import block is un-sorted or un-formatted
  --> generator2/tests/test_state.py:3:1
   |
 1 |   """StateRecord computation and projections (spec §3.4)."""
 2 |
 3 | / from __future__ import annotations
 4 | |
 5 | | import pytest
 6 | | from generator2.contracts import (
 7 | |     ActionKind,
 8 | |     ActionLeg,
 9 | |     ActionPlan,
10 | |     NonuseSemantics,
11 | |     PositionState,
12 | |     RiskClass,
13 | | )
14 | | from generator2.records import Refusal
15 | | from generator2.state import (
16 | |     Corroboration,
17 | |     DesignationStatus,
18 | |     ListSlotProof,
19 | |     build_state,
20 | | )
   | |_^
help: Organize imports
  |
5 | import pytest
6 +
7 | from generator2.contracts import (
  |

I001 [*] Import block is un-sorted or un-formatted
  --> generator2/tests/test_table_engine.py:5:1
   |
 3 |   cells from placed pairs' facts; an unattested era refuses."""
 4 |
 5 | / from __future__ import annotations
 6 | |
 7 | | import random
 8 | | import re
 9 | | from dataclasses import replace as dc_replace
10 | |
11 | | import pytest
12 | | from generator2 import composer, engine, table_engine
13 | | from generator2.contracts import (
14 | |     ActionKind,
15 | |     ActionLeg,
16 | |     ActionPlan,
17 | |     EraId,
18 | |     Persona,
19 | |     RiskClass,
20 | | )
21 | | from generator2.records import UnattestedCrossing
22 | | from generator2.stock import tables
   | |___________________________________^
23 |
24 |   _YEAR_PAIR_RE = re.compile(r"\byear\s+year\b", re.I)
   |
help: Organize imports
   |
11 | import pytest
12 +
13 | from generator2 import composer, engine, table_engine
   |

Found 15 errors.
[*] 15 fixable with `--fix`.
==> ruff format check
==> ruff lint check
```
