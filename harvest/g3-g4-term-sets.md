# G3 / G4 leaf-forming term sets — as held in the acct-cik source

Extracted verbatim from the source modules (lane 02, 2026-11-30) so both
seats cite the same artifact. The sets are the leaf-forming input for
lane 09's G3 adoption-impact and G4 contract/documentation families.

## acct_std.py

### ADOPTION_TIMING_TYPES (7)

- 'early'
- 'late'
- 'future'
- 'current'
- 'past'
- 'prospective'
- 'retrospective'

### ADOPTION_VERBS_FUTURE (14)

- 'will\\s+adopt'
- 'plan(?:s|ned)?\\s+to\\s+adopt'
- 'expect(?:s|ed)?\\s+to\\s+adopt'
- 'required?\\s+to\\s+adopt'
- 'must\\s+adopt'
- 'shall\\s+adopt'
- 'intend(?:s|ed)?\\s+to\\s+adopt'
- 'anticipate(?:s|d)?\\s+(?:adopting|adoption)'
- 'scheduled\\s+to\\s+adopt'
- 'targeted\\s+to\\s+adopt'
- 'is\\s+required\\s+to\\s+adopt'
- 'will\\s+be\\s+required\\s+to\\s+adopt'
- '(?:is|will\\s+be)\\s+(?:eligible|required)\\s+for\\s+(?:early\\s+)?adoption'
- '(?:adopted|adoption)\\s+by'

### ADOPTION_VERBS_GENERAL (10)

- 'adopt(?:ing|ed)?'
- 'early\\s+adopt(?:ed|ing|ion)?'
- 'application\\s+of'
- 'implement(?:ing|ed|ation)'
- 'transition(?:ing|ed)?'
- 'compliance\\s+with'
- 'conform(?:ing|ed|ity)\\s+to'
- '(?:early\\s+)?application'
- 'retroactive\\s+(?:application|adoption)'
- 'prospective\\s+(?:application|adoption)'

### EFFECTIVE_DATE_PHRASES (4)

- 'effective\\s+for\\s+(?:fiscal\\s+years|annual\\s+periods)'
- 'effective\\s+(?:in|for|after)\\s+(?:fiscal\\s+)?(?:year\\s+)?\\d{4}'
- 'becomes\\s+effective'
- 'will\\s+be\\s+effective'

### EFFECT_NOUNS (13)

- 'impacts?'
- 'effects?'
- 'implications?'
- 'outcomes?'
- 'results?'
- 'consequences?'
- 'repercussions?'
- 'ramifications?'
- 'influences?'
- 'significance'
- 'aftermath'
- 'corollaries?'
- 'byproducts?'

### ASSESSMENT_VERBS (19)

- 'assess(?:es|ed|ing)?'
- '(?:re)?evaluate(?:s|d|ing)?'
- 'review(?:s|ed|ing)?'
- 'test(?:s|ed|ing)?'
- 'monitor(?:s|ed|ing)?'
- 'analyz(?:e|es|ed|ing)'
- 'apprais(?:e|es|ed|ing)'
- 'audit(?:s|ed|ing)?'
- 'examin(?:e|es|ed|ing)'
- 'inspect(?:s|ed|ing)?'
- 'scrutiniz(?:e|es|ed|ing)'
- 'stud(?:y|ies|ied|ying)'
- 'investigat(?:e|es|ed|ing)'
- 'consider(?:s|ed|ing)?'
- 'validat(?:e|es|ed|ing)'
- 'verif(?:y|ies|ied|ying)'
- 'check(?:s|ed|ing)?'
- 'measur(?:e|es|ed|ing)'
- 'weigh(?:s|ed|ing)?'

### IMPACT_PHRASES (0)


### IMPACT_RESULT_PHRASES (0)


### ADOPTION_PERMISSION_PHRASES (7)

- 'early\\s+application\\s+(?:is\\s+)?permitted'
- 'early\\s+adoption\\s+(?:is\\s+)?permitted'
- '(?:adoption|application)\\s+(?:is\\s+)?(?:permitted|allowed|optional)'
- '(?:adoption|application)\\s+(?:is\\s+)?(?:required|mandatory)'
- 'optional\\s+(?:adoption|application)'
- 'permitted\\s+(?:adoption|application)'
- 'voluntary\\s+(?:adoption|application)'

## contract.py

### CONTRACTUAL_KEYWORDS_STRICT (33)

- '\\bAgents?\\b'
- '\\b(?:Co-)?Lenders?\\b'
- '\\b(?:Co-)?Borrowers?\\b'
- '\\bGuarantors?\\b'
- '\\bPersons?\\b'
- '\\bIssuing\\s+Banks?\\b'
- '\\bSwingline\\s+Lenders?\\b'
- '\\bNoteholders?\\b'
- '\\bGrantors?\\b'
- '\\bPledgors?\\b'
- '\\bTrustees?\\b'
- '\\bRegistrars?\\b'
- '\\bCustodians?\\b'
- '\\bDepositaries?\\b'
- '\\bAssignees?\\b'
- '\\bIndemnitees?\\b'
- '\\bLiquidators?\\b'
- '\\bReceivers?\\b'
- '\\bSuccessors?(?:\\s+and\\s+Assigns?)?\\b'
- '\\b(?:any|such|no|each|another)\\s+Person\\b'
- '\\bSurviving\\s+Person\\b'
- '\\bSuccessor\\s+Person\\b'
- '\\bGlobal\\s+Notes?\\b'
- '\\bDefinitive\\s+Notes?\\b'
- '\\bSupplemental\\s+Indenture\\b'
- "\\bOfficer['’]s\\s+Certificate\\b"
- '\\bArticles?\\s+(?:[IVXLCDM]+|\\d+)\\s+(?:hereof|thereof|of\\s+the\\s+(?:Credit|Loan|Indenture|Agreement))\\b'
- '\\bArticles?\\s+[IVXLCDM]+\\b'
- '\\bSections?\\s+\\d+\\.\\d+(?:\\([a-z]\\))?\\b'
- '\\bRecitals?\\b'
- '\\bSchedules?\\s+(?:\\d+|[A-Z])\\b'
- '\\bExhibits?\\s+(?:\\d+|[A-Z])\\b'
- '\\bAnnex(?:es)?\\s+(?:\\d+|[A-Z])\\b'

### CONTRACTUAL_KEYWORDS_SINGLE (8)

- '\\bhereby\\b'
- '\\bhereof\\b'
- '\\bthereof\\b'
- '\\bthereunder\\b'
- '\\bhereunder\\b'
- '\\bwitnesseth\\b'
- '\\bwhereas\\b'
- '\\bhereto\\b'

### CONTRACTUAL_KEYWORDS_PHRASE (35)

- '\\bmutatis\\s+mutandis\\b'
- '\\binter\\s+alia\\b'
- '\\binure\\s+to\\s+the\\s+benefit\\b'
- '\\bnow\\s*,?\\s*therefore\\b'
- 'acknowledge(?:s|d)?\\s+and\\s+agree(?:s|d)?'
- 'reaffirm(?:s|ed|ing)?\\s+(?:its|their|the)\\s+obligations'
- 'ratif(?:y|ies|ied)\\s+and\\s+confirm(?:s|ed)?'
- 'constitute\\s+valid\\s+and\\s+subsisting\\s+obligations'
- 'waive(?:s|d)?\\s+any\\s+(?:defense|claim|offset)'
- 'operat(?:e|es|ed)\\s+to\\s+reduce\\s+or\\s+discharge'
- 'prior\\s+written\\s+consent'
- 'consent\\s+of\\s+the\\s+(?:Administrative\\s+Agent|Lenders?|Banks?)'
- 'without\\s+the\\s+consent\\s+of'
- 'evidenced\\s+(?:or\\s+represented\\s+)?by\\s+(?:a|an|the|any)\\s+(?:Note|Certificate|Instrument|Agreement|Contract)'
- 'the\\s+foregoing\\s+(?:recitals|definitions|provisions|conditions|covenants)'
- 'under\\s+the\\s+Credit\\s+Agreement'
- 'under\\s+the\\s+Loan\\s+Documents'
- 'under\\s+the\\s+Guarantee'
- 'terms\\s+defined\\s+in\\s+the\\s+Credit\\s+Agreement'
- 'certificate\\s+of\\s+incorporation'
- 'articles\\s+of\\s+incorporation'
- 'certificate\\s+of\\s+designation'
- 'by(?:\\s|\\-)?laws'
- 'organizational\\s+documents'
- 'delaware\\s+law'
- 'general\\s+corporation\\s+law'
- 'DGCL'
- 'anti[- ]takeover'
- 'change\\s+of\\s+control\\s+provisions?'
- 'stockholder\\s+rights\\s+plan'
- 'poison\\s+pill'
- 'shall\\s+(?:mean|refers?|have|has|do|give|get|expire|mature|settle|terminate|be)'
- 'have\\s+the\\s+meanings?\\s+(?:ascribed|assigned|given|set\\s+forth)'
- '(?:as|is|are|were|was)\\s+defined\\s+(?:in|under|by|as)'
- '[Tt]he\\s+term\\s+[\\"“].*?[\\"”]\\s+(?:means?|refers?)'
