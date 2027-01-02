"""Scanner registry: the one ordered tuple of every policy scanner.

The registry lives here, not in the package ``__init__``, because
no-reexport allows ``__init__.py`` nothing but a docstring.
Consumers import ``ALL_SCANNERS`` from this leaf module.
"""

from __future__ import annotations

from classifier.scanners.base import Scanner
from classifier.scanners.content.auditor_rules import (
    SCANNER as AUDITOR_RULES_SCANNER,
)
from classifier.scanners.content.cross_class import (
    SCANNER as CROSS_CLASS_SCANNER,
)
from classifier.scanners.content.denylist import SCANNER as DENYLIST_SCANNER
from classifier.scanners.content.infra_paths import SCANNER as INFRA_PATHS_SCANNER
from classifier.scanners.content.literal import SCANNER as LITERAL_SCANNER
from classifier.scanners.content.live_specifics import (
    SCANNER as LIVE_SPECIFICS_SCANNER,
)
from classifier.scanners.content.living_dates import (
    SCANNER as LIVING_DATES_SCANNER,
)
from classifier.scanners.content.negation_semantics import (
    SCANNER as NEGATION_SEMANTICS_SCANNER,
)
from classifier.scanners.content.portability import (
    SCANNER as PORTABILITY_SCANNER,
)
from classifier.scanners.content.prose_length import (
    SCANNER as PROSE_LENGTH_SCANNER,
)
from classifier.scanners.content.restatement import SCANNER as RESTATEMENT_SCANNER
from classifier.scanners.content.tracking import SCANNER as TRACKING_SCANNER
from classifier.scanners.content.typographic_separators import (
    SCANNER as TYPOGRAPHIC_SEPARATORS_SCANNER,
)
from classifier.scanners.structure.length import SCANNER as LENGTH_SCANNER
from classifier.scanners.structure.path_discipline import (
    SCANNER as PATH_DISCIPLINE_SCANNER,
)

ALL_SCANNERS: tuple[Scanner, ...] = (
    DENYLIST_SCANNER,
    LITERAL_SCANNER,
    LIVING_DATES_SCANNER,
    PORTABILITY_SCANNER,
    PROSE_LENGTH_SCANNER,
    RESTATEMENT_SCANNER,
    TRACKING_SCANNER,
    LIVE_SPECIFICS_SCANNER,
    INFRA_PATHS_SCANNER,
    TYPOGRAPHIC_SEPARATORS_SCANNER,
    PATH_DISCIPLINE_SCANNER,
    LENGTH_SCANNER,
    NEGATION_SEMANTICS_SCANNER,
    CROSS_CLASS_SCANNER,
    AUDITOR_RULES_SCANNER,
)
