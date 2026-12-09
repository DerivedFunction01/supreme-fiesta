# Compiler step-7 landing gate

TREE_SHA 8aec95eacb0ac634a7cb1c25a464e78e738d16a3
SUITES_EXIT 1
REPROOF_SUITES_EXIT 1
VERDICT RED

## suites leg tail
```
unformatted: File would be reformatted
  --> derivative_user/engine/families/stagea_nodes.py:18:54
   |
17 |
   - from derivative_user.engine.families.eftsleaf import EFTSLeafIR, NearLeg, PhraseLeg, TokenLeg
18 + from derivative_user.engine.families.eftsleaf import (
19 +     EFTSLeafIR,
20 +     NearLeg,
21 +     PhraseLeg,
22 +     TokenLeg,
23 + )
24 | from derivative_user.engine.families.stagea import (
   |

unformatted: File would be reformatted
  --> derivative_user/engine/families/tests/test_proof_checklist.py:36:54
   |
35 | from derivative_user.engine.families.stageb import run_chain
   - from derivative_user.engine.families.twostage import NodeKind, TemplateNode, YearRelation
36 + from derivative_user.engine.families.twostage import (
37 +     NodeKind,
38 +     TemplateNode,
39 +     YearRelation,
40 + )
41 |
   |

unformatted: File would be reformatted
  --> derivative_user/engine/families/tests/test_stagea.py:18:54
   |
17 |
   - from derivative_user.engine.families.eftsleaf import EFTSLeafIR, NearLeg, PhraseLeg, TokenLeg
18 + from derivative_user.engine.families.eftsleaf import (
19 +     EFTSLeafIR,
20 +     NearLeg,
21 +     PhraseLeg,
22 +     TokenLeg,
23 + )
24 | from derivative_user.engine.families.stagea import (
   |

unformatted: File would be reformatted
   --> derivative_user/engine/families/tests/test_twostage.py:142:52
    |
141 |                 "past_participle": ParadigmForm("entered", "held fixture corpus"),
    -                 "present_participle": ParadigmForm(
    -                     "entering", "held fixture corpus"
    -                 ),
142 +                 "present_participle": ParadigmForm("entering", "held fixture corpus"),
143 |             },
    |

4 files would be reformatted, 191 files already formatted
==> ruff format check
```

## suites re-proof tail
```
unformatted: File would be reformatted
  --> derivative_user/engine/families/stagea_nodes.py:18:54
   |
17 |
   - from derivative_user.engine.families.eftsleaf import EFTSLeafIR, NearLeg, PhraseLeg, TokenLeg
18 + from derivative_user.engine.families.eftsleaf import (
19 +     EFTSLeafIR,
20 +     NearLeg,
21 +     PhraseLeg,
22 +     TokenLeg,
23 + )
24 | from derivative_user.engine.families.stagea import (
   |

unformatted: File would be reformatted
  --> derivative_user/engine/families/tests/test_proof_checklist.py:36:54
   |
35 | from derivative_user.engine.families.stageb import run_chain
   - from derivative_user.engine.families.twostage import NodeKind, TemplateNode, YearRelation
36 + from derivative_user.engine.families.twostage import (
37 +     NodeKind,
38 +     TemplateNode,
39 +     YearRelation,
40 + )
41 |
   |

unformatted: File would be reformatted
  --> derivative_user/engine/families/tests/test_stagea.py:18:54
   |
17 |
   - from derivative_user.engine.families.eftsleaf import EFTSLeafIR, NearLeg, PhraseLeg, TokenLeg
18 + from derivative_user.engine.families.eftsleaf import (
19 +     EFTSLeafIR,
20 +     NearLeg,
21 +     PhraseLeg,
22 +     TokenLeg,
23 + )
24 | from derivative_user.engine.families.stagea import (
   |

unformatted: File would be reformatted
   --> derivative_user/engine/families/tests/test_twostage.py:142:52
    |
141 |                 "past_participle": ParadigmForm("entered", "held fixture corpus"),
    -                 "present_participle": ParadigmForm(
    -                     "entering", "held fixture corpus"
    -                 ),
142 +                 "present_participle": ParadigmForm("entering", "held fixture corpus"),
143 |             },
    |

4 files would be reformatted, 191 files already formatted
==> ruff format check
```
