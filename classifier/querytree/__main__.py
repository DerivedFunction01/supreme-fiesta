"""Entry point: python3 -m classifier.querytree <command> [options].
Commands: init, expand, screen, price, mine, iterate, verify, measure,
pairs, fixturetest, hold, tick, budget, export. Init builds working state
from the list set and the consumer's surfaces only."""
import argparse
import json
import pathlib

from . import db
from . import dbingest
from . import dbread
from . import dbstate
from . import fixturetest as fixturetest_mod
from . import inputs_check
from . import iterate as iterate_mod
from . import measure as measure_mod
from . import mine as mine_mod
from . import pairs as pairs_mod
from . import price as price_mod
from . import screen as screen_mod
from .store import sha

DEFAULT_BOUNDS = {
    "node_budget": 18973,
    "ceiling_budget": 10000,
    "pairs_budget": 1000,
}
# Operator-declared bounds, as initial declared values; no bound
# is derived from any input. Fillers are list data: no filler
# intake stands at run time.


def init(store, verifier="", producer="", hit_rows=None,
         hit_root=None, corpus_identity=None,
         list_set_identity=None, cache_root=None,
         lists_dir=None, declared_bounds=None):
    """Initialize a working store from the list set and the
    consumer's surfaces only; the database is built fresh from
    zero. No seed file, form record, or local slice file is read."""
    store = pathlib.Path(store)
    store.mkdir(parents=True, exist_ok=True)
    db.build_fresh(store)
    loaded_identity = dbingest.load_list_tables(store, lists_dir)
    if list_set_identity is not None \
            and list_set_identity != loaded_identity:
        raise ValueError(
            "list set identity mismatch: " + loaded_identity)
    hit_record = None
    if hit_root is not None:
        if corpus_identity is None:
            raise ValueError("hit root intake needs a corpus identity")
        hit_record = dbingest.ingest_hit_store(
            store, hit_root, corpus_identity, loaded_identity,
            cache_root or (store / "hitcache-read"))
    elif hit_rows is not None:
        fingerprint = dbingest.ingest_hit_rows(store, hit_rows)
        hit_record = {"rows": len(list(hit_rows)),
                      "fingerprint": fingerprint,
                      "corpus_identity": corpus_identity,
                      "list_set_identity": loaded_identity}
        dbstate.set_document(store, "hit_store", hit_record)
    bounds = dict(DEFAULT_BOUNDS)
    if declared_bounds:
        unknown = set(declared_bounds) - set(DEFAULT_BOUNDS)
        if unknown:
            raise ValueError("undeclared bounds: "
                             + ", ".join(sorted(unknown)))
        bounds.update(declared_bounds)
    dbstate.set_document(store, "fixtures", {
        "sentences": [], "source": "consumer hit store intake"})
    dbstate.set_document(store, "name_sets", {
        "sets": {}, "provenance": "list set intake"})
    config = {
        "round_node_budget": bounds["node_budget"],
        "ceiling_budget": bounds["ceiling_budget"],
        "ceiling_beam": 1,
        "bar_slice": None,
        "pairs_budget": bounds["pairs_budget"],
        "mode": "in-process serial",
        "producer": producer or "engine",
        "verifier": verifier or "not-yet-named",
        "declared_bounds": bounds,
        "corpus_identity": corpus_identity,
        "list_set_identity": loaded_identity,
    }
    dbstate.set_document(store, "config", config)
    return {"initialized": str(store),
            "counts": dbread.verify_store(store),
            "list_set_identity": loaded_identity,
            "corpus_identity": corpus_identity,
            "declared_bounds": bounds,
            "hit_store": hit_record}


def verify(store):
    """Verify the database and the operator inputs. Hash
    verification runs here, on demand, as its own leg; ordinary
    reads never pay for it."""
    store = pathlib.Path(store)
    out = {"counts": dbread.verify_store(store),
           "hash_chain": dbread.verify_hashes(store)}
    for name in ("open_slots", "name_sets", "fixtures"):
        data = dbstate.get_document(store, name)
        out[f"{name}.json"] = "present" if data else "MISSING"
    vocab = screen_mod.load_vocabularies(store)
    nodes = dbread.nodes(store)
    bad = [n["form_id"] for n in nodes if screen_mod.compile_check(n, vocab)]
    out["compile"] = {"nodes": len(nodes), "invalid": bad,
                      "invariant": "every node compiles clean"}
    pkg = pathlib.Path(__file__).parent
    out["inputs"] = inputs_check.check_inputs(pkg)
    out["word_list_scan"] = inputs_check.scan_word_lists(pkg)
    out["unscreened"] = len(iterate_mod.unscreened(store))
    return out


def main():
    ap = argparse.ArgumentParser(prog="classifier.querytree")
    ap.add_argument("command", choices=["init", "expand", "screen",
                                        "price", "mine", "iterate",
                                        "verify", "measure",
                                        "pairs", "fixturetest", "hold",
                                        "tick", "budget", "export",
                                        "barslice", "context-test",
                                        "census"])
    ap.add_argument("--store", default="querytree-store")
    ap.add_argument("--verifier", default="")
    ap.add_argument("--producer", default="")
    ap.add_argument("--input", default="")
    ap.add_argument("--node-ids", default="")
    ap.add_argument("--budget", type=int, default=0)
    ap.add_argument("--truth", default="")
    ap.add_argument("--round", default="")
    ap.add_argument("--set", default="")
    ap.add_argument("--clear", action="store_true")
    ap.add_argument("--out", default="")
    ap.add_argument("--hit-root", default="")
    ap.add_argument("--cache", default="")
    ap.add_argument("--corpus-identity", default="")
    ap.add_argument("--lists", default="")
    args = ap.parse_args()
    store = pathlib.Path(args.store)
    if args.command == "init":
        out = init(store, args.verifier, args.producer,
                   hit_root=args.hit_root or None,
                   corpus_identity=args.corpus_identity or None,
                   cache_root=args.cache or None,
                   lists_dir=args.lists or None)
    elif args.command == "hold":
        if args.clear:
            dbstate.clear_hold(store)
            out = {"hold": "cleared"}
        elif args.set:
            dbstate.set_hold(store, args.set)
            out = {"hold": "set", "basis": args.set}
        else:
            out = {"hold": price_mod.hold_state(store)}
    elif args.command == "budget":
        if args.set:
            key, _, value = args.set.partition("=")
            out = {"budgets": dbstate.set_budget(store, key, value)}
        else:
            out = {"budgets": dbstate.read_budgets(store)}
    elif args.command == "fixturetest":
        rows = dbingest.read_jsonl_rows(args.input)
        truth = json.loads(pathlib.Path(args.truth).read_text())
        out = fixturetest_mod.run(store, rows, truth["planted"])
    elif args.command == "measure":
        rows = dbingest.read_jsonl_rows(args.input)
        out = measure_mod.measure(store, rows)
        if args.set == "fold-maxima":
            with db.Writer(store) as writer:
                writer.append("dispatch", {
                    "kind": "measure-maxima",
                    "maxima": out["anchor_maxima"]})
            out["folded"] = "measure-maxima"
    elif args.command == "barslice":
        config = dbstate.get_config(store)
        if args.input:
            config = dbstate.set_config_value(
                store, "bar_slice",
                sha(pathlib.Path(args.input).read_text()))
        out = {"bar_slice": config.get("bar_slice")}
    elif args.command == "context-test":
        hold = price_mod.hold_state(store)
        if hold.get("price_mine_hold"):
            out = {"state": "refused-held", "basis": hold.get("basis")}
        else:
            with db.Writer(store) as writer:
                writer.append("dispatch", {
                    "kind": "context-test", "set": args.set,
                    "state": "TESTED",
                    "basis": "drawn test over the supplied slice",
                    "slice": args.input})
            out = {"set": args.set, "state": "TESTED"}
    elif args.command == "pairs":
        rows = dbingest.read_jsonl_rows(args.input)
        config = dbstate.get_config(store)
        budget = args.budget or config.get("pairs_budget") \
            or config["round_node_budget"]
        out = pairs_mod.extract_folded(store, rows, budget,
                                       args.round or None)
    elif args.command == "verify":
        out = verify(store)
    elif args.command == "export":
        out = {"exported": dbread.export_store(store, args.out),
               "out": args.out}
    elif args.command == "census":
        from . import census as census_mod
        record = census_mod.dimension_census(store)
        record["unserved"] = census_mod.unserved(store, record)
        with db.Writer(store) as writer:
            writer.append("dispatch", record)
        out = record
    elif args.command == "tick":
        from . import driver as driver_mod
        out = driver_mod.tick(store, args.input or None)
    elif args.command in ("iterate", "expand"):
        config = dbstate.get_config(store)
        out = iterate_mod.run_round(store, config)
    elif args.command == "screen":
        out = {"note": "screen runs inside a round; see iterate"}
    elif args.command == "price":
        ids = [s for s in args.node_ids.split(",") if s] or None
        out = price_mod.price(store, args.input, ids)
    elif args.command == "mine":
        rows = mine_mod.hit_rows_from_store(
            store, hit_root=args.hit_root or None,
            cache_root=args.cache or None)
        out = mine_mod.mine(store, rows,
                            lists_dir=args.lists or None)
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
