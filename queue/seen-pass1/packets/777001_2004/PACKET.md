# Packet 777001 FY2004 — completed document set (re-issued at lane 13)

Accession 0001169232-05-000947 (10-K + EX-13), captured at
lane 02 (accession-direct, want [primary, ex13]) and landed at store/filings/777001-fy2004/.
Prior form: the register key (777001, 2004) stands UNRESOLVED x5 on the
incomplete set; a snapshot-era packet also stands under the filing-year
shell 777001_2005 (same report).
primary.bin: 371109 B sha256 c162c373ee9c34074397c495998bf26af238f46cc4ad0ac8cd642d1e12579570 (manifest match: True)
exhibit.bin: 1460761 B sha256 3b8e431389b811044808b846d41f3a70c45e0dfecb24c061f99e80529391fed9 (manifest match: True)
Guard: blocks=['partial-part shell: Part III/IV structure present, Part II absent — the packeted document is a partial part, not the filing unit'] alarms=[].
Content probes on the tag-stripped primary: {'item 7a': 3, 'item 8\\b': 3, 'financial statements': 24, 'part ii': 9}.
Instruction: audit-claim (777001, 2004) at lane 14 and read the completed
set whole in the standing completion form; the read supersedes the
UNRESOLVED heads.
Override (lane 13, at re-issue): the guard's part-shell block is the
convicted false-block class — on the tag-stripped primary text, Item 7A
(x3) and Item 8 (x3) markers, the financial-statements surface (x24) and
Part II (x9) verify present; the packet issues over the block on content
verification. It is NOT guard-clean.
