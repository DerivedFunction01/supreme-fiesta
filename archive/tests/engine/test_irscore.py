"""The IR yardstick's report faces, pinned on authored miniatures."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

from derivative_user.engine.frozen_frame import ensure_frozen_frame
from derivative_user.engine.irscore import (
    Cell,
    Claim,
    load_claims,
    load_errata,
    load_frame,
    parity_half,
    render_markdown,
    score_frame,
)
from derivative_user.foundation.hashing import file_sha256

ENGINE = Path(__file__).resolve().parents[2] / "derivative_user" / "engine"

# Accession halves under the parity construction, pinned as data
# (in CELLS order): 1, 0, 0, 1, 1, 0, 0, 1.
CELLS = [
    Cell(
        101, 2019, "000111222333444555", "asu2017", "ACTIVE_YE", False, "packet_staged"
    ),
    Cell(
        102, 2021, "123456789012345678", "asu2017", "ACTIVE_YE", True, "packet_staged"
    ),
    Cell(103, 2005, "000222333444555666", "fas133", "INACTIVE", False, "packet_staged"),
    Cell(
        104,
        2005,
        "000333444555666777",
        "fas133",
        "EXITED_YE",
        False,
        "no_packet_staged",
    ),
    Cell(
        105,
        1998,
        "000444555666777888",
        "pre133",
        "ACTIVE_YE",
        False,
        "no_packet_staged",
    ),
    Cell(
        106, 2020, "000555666777888999", "asu2017", "INACTIVE", False, "packet_staged"
    ),
    Cell(107, 2010, "000666777888999000", "fas161", "ACTIVE_YE", True, "packet_staged"),
    Cell(108, 2010, "000777888999000111", "fas161", "EXITED_YE", True, "packet_staged"),
]

CLAIMS = [
    Claim(101, 2019, None, 0.9, None, None),
    Claim(102, 2021, None, 0.5, None, True),
    Claim(103, 2005, None, 0.7, None, None),
    Claim(104, 2005, None, None, True, None),
    Claim(105, 1998, None, 0.4999, None, None),
    Claim(106, 2020, None, 0.2, None, None),
    Claim(108, 2010, None, None, False, False),
]

META = {"reachability_carried": True, "reachability_column": "reachability_basis"}


def _report(cells=CELLS, claims=CLAIMS, meta=META):
    return score_frame(
        cells,
        claims,
        frame_meta=meta,
        reachable_value="packet_staged",
        reachability_instrument="packet staged at freeze time",
    )


def test_parity_construction_pinned():
    assert parity_half("000111222333444555") == 1
    assert parity_half("123456789012345678") == 0
    assert parity_half("000777888999000111") == 1


def test_overall_block_and_fp_split():
    block = _report()["overall"]
    assert block["support"] == 8
    assert block["positives"] == 4
    assert (block["tp"], block["fp"], block["fn"], block["tn"]) == (2, 2, 2, 2)
    assert block["fp_inactive"] == 1
    assert block["fp_exited"] == 1
    assert block["precision"] == 0.5
    assert block["recall"] == 0.5


def test_threshold_edge():
    cells = [Cell(1, 2021, "123456789012345678", "asu2017", "ACTIVE_YE", False, None)]
    at = score_frame(cells, [Claim(1, 2021, None, 0.5, None, None)])
    below = score_frame(cells, [Claim(1, 2021, None, 0.4999, None, None)])
    assert at["overall"]["tp"] == 1
    assert below["overall"]["fn"] == 1


def test_parity_halves_partition_and_pool():
    report = _report()
    half0, half1 = report["parity"]["half0"], report["parity"]["half1"]
    pooled = report["parity"]["pooled"]
    assert half0["support"] == half1["support"] == 4
    assert (half0["tp"], half0["fp_inactive"]) == (1, 1)
    assert (half1["tp"], half1["fp_exited"]) == (1, 1)
    for key in ("tp", "fp", "fn", "tn", "support", "positives"):
        assert pooled[key] == half0[key] + half1[key]
    assert pooled["precision"] == report["overall"]["precision"]


def test_temporal_cut():
    block = _report()["temporal_2020plus"]
    assert block["support"] == 2
    assert block["positives"] == 1
    assert block["precision"] == 1.0
    assert block["recall"] == 1.0


def test_reachable_denominator():
    block = _report()["overall"]
    assert block["reachable_positives"] == 3
    assert block["reachable_tp"] == 2
    assert block["reachable_recall"] == pytest.approx(2 / 3)
    frame = _report()["frame"]["reachability"]
    assert frame["by_value"] == {"packet_staged": 6, "no_packet_staged": 2}
    assert frame["active_by_value"] == {"packet_staged": 3, "no_packet_staged": 1}


def test_reachability_not_carried():
    cells = [Cell(1, 2021, "123456789012345678", "asu2017", "ACTIVE_YE", False, None)]
    report = score_frame(
        cells,
        [Claim(1, 2021, None, 0.9, None, None)],
        frame_meta={"reachability_carried": False},
        reachable_value="packet_staged",
    )
    assert report["overall"]["reachable_recall"] is None
    assert "not carried" in render_markdown(report)


def test_per_era_grouping_carried_as_data():
    report = _report()
    assert set(report["per_era"]) == {"asu2017", "fas133", "pre133", "fas161"}
    asu = report["per_era"]["asu2017"]["parity"]["pooled"]
    assert (asu["support"], asu["positives"], asu["tp"]) == (3, 2, 2)
    pre = report["per_era"]["pre133"]["overall"]
    assert (pre["support"], pre["fn"]) == (1, 1)


def test_flag_line_scored_and_unscored():
    line = _report()["dedesignated_line"]
    assert line["population"] == 3
    assert line["by_state"] == {"ACTIVE_YE": 2, "INACTIVE": 0, "EXITED_YE": 1}
    assert line["flag_scored"] is True
    assert (line["tp"], line["fp"], line["fn"]) == (1, 0, 2)
    assert line["recall"] == pytest.approx(1 / 3)
    bare = score_frame(
        CELLS,
        [Claim(101, 2019, None, 0.9, None, None)],
        frame_meta=META,
        reachable_value="packet_staged",
    )
    assert bare["dedesignated_line"]["flag_scored"] is False
    assert bare["dedesignated_line"]["note"] == "no flag claims scored"


def test_claim_matching_by_accession_and_ambiguity():
    cells = [
        Cell(7, 2015, "000111222333444555", "offsetting", "ACTIVE_YE", False, None),
        Cell(7, 2015, "123456789012345678", "offsetting", "INACTIVE", False, None),
    ]
    claims = [Claim(7, 2015, "123456789012345678", 0.9, None, None)]
    report = score_frame(cells, claims)
    assert report["overall"]["fp_inactive"] == 1
    with pytest.raises(ValueError, match="ambiguous"):
        score_frame(cells, [Claim(7, 2015, None, 0.9, None, None)])


def test_claims_outside_frame_counted():
    report = score_frame(
        CELLS,
        CLAIMS + [Claim(999, 2022, None, 0.9, None, None)],
        frame_meta=META,
        reachable_value="packet_staged",
    )
    assert report["claims"]["outside_frame"] == 1
    assert report["claims"]["matched"] == len(CLAIMS)


def test_errata_excluded_and_named():
    errata_cell = Cell(109, 2014, "", "offsetting", "ACTIVE_YE", False, "packet_staged")
    cells = CELLS + [errata_cell]
    errata = {(109, 2014)}
    base = _report(cells, CLAIMS)
    assert base["overall"]["support"] == 9
    assert base["overall"]["recall"] == pytest.approx(2 / 5)
    scored = score_frame(
        cells,
        CLAIMS,
        frame_meta=META,
        reachable_value="packet_staged",
        errata=errata,
    )
    assert scored["overall"]["support"] == 8
    assert scored["overall"]["recall"] == 0.5
    assert scored["overall"]["reachable_positives"] == 3
    assert scored["errata"]["cells"] == 1
    assert scored["errata"]["keys"] == ["109_2014"]
    assert scored["errata"]["claimed_positive"] == 0
    claimed = score_frame(
        cells,
        CLAIMS + [Claim(109, 2014, None, 0.95, None, None)],
        frame_meta=META,
        reachable_value="packet_staged",
        errata=errata,
    )
    assert claimed["overall"]["tp"] == 2
    assert claimed["errata"]["claimed_positive"] == 1
    assert "Errata: 1 cells" in render_markdown(claimed)


def test_landed_frozen_frame_integrity():
    frame_path = ensure_frozen_frame()
    freeze = json.loads((ENGINE / "irscore-freeze.json").read_text("utf-8"))
    assert file_sha256(frame_path) == freeze["frame"]["sha256"]
    assert freeze["frame"]["sha256"] == (
        "25528ea08a48c02dd3c9e233780c3bc45b00a288942ae5545e9466aa0170bd0c"
    )
    cells, meta = load_frame(frame_path)
    assert len(cells) == 8671
    assert meta["reachability_carried"] is True
    by_state = Counter(c.state for c in cells)
    assert by_state == {"ACTIVE_YE": 2153, "INACTIVE": 6310, "EXITED_YE": 208}
    expected_era = {
        "pre133": (1770, 506, 1231, 33),
        "fas133": (1837, 596, 1196, 45),
        "fas161": (1617, 258, 1310, 49),
        "offsetting": (1215, 299, 883, 33),
        "asu2017": (2232, 494, 1690, 48),
    }
    for era, (total, act, inact, exited) in expected_era.items():
        sub = Counter(c.state for c in cells if c.era == era)
        assert sum(sub.values()) == total
        assert (sub["ACTIVE_YE"], sub["INACTIVE"], sub["EXITED_YE"]) == (
            act,
            inact,
            exited,
        )
    dedesig = Counter(c.state for c in cells if c.dedesignated)
    assert dedesig == {"ACTIVE_YE": 58, "EXITED_YE": 15, "INACTIVE": 1}
    reach = Counter(c.reachability for c in cells)
    assert reach == {"packet_staged": 7781, "no_packet_staged": 890}
    reach_active = Counter(c.reachability for c in cells if c.state == "ACTIVE_YE")
    assert reach_active == {"packet_staged": 1791, "no_packet_staged": 362}
    errata_keys = load_errata(ENGINE / "irscore-freeze.json")
    expected_errata = {
        (1143921, 2014),
        (1357231, 2014),
        (1470795, 2014),
        (799292, 2014),
        (1304280, 2014),
        (69891, 2014),
        (67347, 2014),
        (1366367, 2014),
        (891106, 2014),
        (1050441, 2020),
        (1518715, 2020),
    }
    expected_window16 = {
        (6176, 2013),
        (7789, 2013),
        (9389, 2013),
        (18349, 2013),
        (67347, 2013),
        (69891, 2013),
        (318673, 2013),
        (715072, 2013),
        (773141, 2013),
        (799292, 2013),
        (822416, 2013),
        (891106, 2013),
        (914138, 2013),
        (925306, 2013),
        (931015, 2013),
        (1060523, 2013),
        (1068237, 2013),
        (1077771, 2013),
        (1108134, 2013),
        (1143155, 2013),
        (1143921, 2013),
        (1176316, 2013),
        (1219601, 2013),
        (1304280, 2013),
        (1328237, 2013),
        (1357231, 2013),
        (1366367, 2013),
        (1383084, 2013),
        (1422105, 2013),
        (1423221, 2013),
        (1454389, 2013),
        (1464423, 2013),
        (1470795, 2013),
        (1479247, 2013),
        (1568669, 2013),
        (1569994, 2013),
        (6176, 2019),
        (22444, 2019),
        (67347, 2019),
        (69891, 2019),
        (95552, 2019),
        (723254, 2019),
        (850429, 2019),
        (1050441, 2019),
        (1077771, 2019),
        (1163370, 2019),
        (1209709, 2019),
        (1304280, 2019),
        (1354327, 2019),
        (1383084, 2019),
        (1419536, 2019),
        (1435508, 2019),
        (1479247, 2019),
        (1518715, 2019),
        (1530249, 2019),
        (1569994, 2019),
        (1629019, 2019),
        (1649749, 2019),
        (1676479, 2019),
        (1745916, 2019),
        (1750735, 2019),
        (22444, 2020),
        (67347, 2020),
        (723254, 2020),
        (773141, 2020),
        (1304280, 2020),
        (1435508, 2020),
    }
    assert errata_keys == expected_errata | expected_window16
    by_key = {(c.cik, c.fiscal_year): c for c in cells}
    named_three = {(1143921, 2014), (1357231, 2014), (1470795, 2014)}
    for key in expected_errata:
        cell = by_key[key]
        prior = by_key[(key[0], key[1] - 1)]
        assert cell.accession == ""
        assert (cell.state, cell.dedesignated, cell.era) == (
            prior.state,
            prior.dedesignated,
            prior.era,
        )
        if key in named_three:
            assert cell.reachability == prior.reachability
        else:
            assert cell.reachability == "packet_staged"
            assert prior.reachability == "no_packet_staged"


def test_window16_errata_and_census_note():
    freeze = json.loads((ENGINE / "irscore-freeze.json").read_text("utf-8"))
    cells, _meta = load_frame(ensure_frozen_frame())
    by_key = {(c.cik, c.fiscal_year): c for c in cells}
    errata_keys = load_errata(ENGINE / "irscore-freeze.json")
    assert len(freeze["errata"]) == 78
    original_eleven = {
        (1143921, 2014),
        (1357231, 2014),
        (1470795, 2014),
        (799292, 2014),
        (1304280, 2014),
        (69891, 2014),
        (67347, 2014),
        (1366367, 2014),
        (891106, 2014),
        (1050441, 2020),
        (1518715, 2020),
    }
    window16 = errata_keys - original_eleven
    assert window16 == {
        (6176, 2013),
        (7789, 2013),
        (9389, 2013),
        (18349, 2013),
        (67347, 2013),
        (69891, 2013),
        (318673, 2013),
        (715072, 2013),
        (773141, 2013),
        (799292, 2013),
        (822416, 2013),
        (891106, 2013),
        (914138, 2013),
        (925306, 2013),
        (931015, 2013),
        (1060523, 2013),
        (1068237, 2013),
        (1077771, 2013),
        (1108134, 2013),
        (1143155, 2013),
        (1143921, 2013),
        (1176316, 2013),
        (1219601, 2013),
        (1304280, 2013),
        (1328237, 2013),
        (1357231, 2013),
        (1366367, 2013),
        (1383084, 2013),
        (1422105, 2013),
        (1423221, 2013),
        (1454389, 2013),
        (1464423, 2013),
        (1470795, 2013),
        (1479247, 2013),
        (1568669, 2013),
        (1569994, 2013),
        (6176, 2019),
        (22444, 2019),
        (67347, 2019),
        (69891, 2019),
        (95552, 2019),
        (723254, 2019),
        (850429, 2019),
        (1050441, 2019),
        (1077771, 2019),
        (1163370, 2019),
        (1209709, 2019),
        (1304280, 2019),
        (1354327, 2019),
        (1383084, 2019),
        (1419536, 2019),
        (1435508, 2019),
        (1479247, 2019),
        (1518715, 2019),
        (1530249, 2019),
        (1569994, 2019),
        (1629019, 2019),
        (1649749, 2019),
        (1676479, 2019),
        (1745916, 2019),
        (1750735, 2019),
        (22444, 2020),
        (67347, 2020),
        (723254, 2020),
        (773141, 2020),
        (1304280, 2020),
        (1435508, 2020),
    }
    for entry in freeze["errata"]:
        if (entry["cik"], entry["fiscal_year"]) in window16:
            assert "entry window 16" in entry["ruling"]
    for key in window16:
        assert by_key[key].accession == ""
    notes = freeze["census_notes"]
    assert len(notes) == 1
    note_keys = {(k["cik"], k["fiscal_year"]) for k in notes[0]["keys"]}
    assert note_keys == {
        (1353614, 2010),
        (1491419, 2012),
        (4281, 2013),
        (24545, 2013),
        (77776, 2013),
        (91767, 2013),
        (96831, 2013),
        (791963, 2013),
        (811596, 2013),
        (850429, 2013),
        (923660, 2013),
        (949157, 2013),
        (1017793, 2013),
        (1019272, 2013),
        (1025536, 2013),
        (1044082, 2013),
        (1095007, 2013),
        (1097396, 2013),
        (1127160, 2013),
        (1209709, 2013),
        (1227265, 2013),
        (1269190, 2013),
        (1354327, 2013),
        (1369628, 2013),
        (1518715, 2013),
        (4281, 2019),
        (9389, 2019),
        (19612, 2019),
        (729986, 2019),
        (730263, 2019),
        (743367, 2019),
        (750686, 2019),
        (799292, 2019),
        (811596, 2019),
        (822416, 2019),
        (870385, 2019),
        (920112, 2019),
        (946673, 2019),
        (949157, 2019),
        (1096056, 2019),
        (1097396, 2019),
        (1219601, 2019),
        (1227265, 2019),
        (1269190, 2019),
        (1277902, 2019),
        (1283699, 2019),
        (1328237, 2019),
        (1408146, 2019),
        (1461219, 2019),
        (1461237, 2019),
        (1464423, 2019),
        (1466026, 2019),
        (1475841, 2019),
        (1481582, 2019),
        (1518587, 2019),
        (1534675, 2019),
        (1668340, 2019),
        (1675149, 2019),
        (1786431, 2019),
        (730263, 2020),
    }
    assert note_keys.isdisjoint(errata_keys)
    for key in note_keys:
        assert by_key[key].accession == ""


def test_loaders_round_trip(tmp_path):
    frame_path = tmp_path / "frame.csv"
    frame_path.write_text(
        "cik,fiscal_year,era,ir_state,dedesignated,accession,"
        "reachability_basis\n"
        "101,2019,asu2017,ACTIVE_YE,False,0001112223-33444555,"
        "packet_staged\n",
        encoding="utf-8",
    )
    cells, meta = load_frame(frame_path)
    assert cells[0].accession == "000111222333444555"
    assert meta["reachability_carried"] is True
    claims_path = tmp_path / "claims.jsonl"
    claims_path.write_text(
        json.dumps({"cik": 101, "fiscal_year": 2019, "prob_active": 0.9}) + "\n",
        encoding="utf-8",
    )
    claims = load_claims(claims_path)
    assert claims[0].positive is True
    report = score_frame(
        cells, claims, frame_meta=meta, reachable_value="packet_staged"
    )
    assert report["overall"]["tp"] == 1
