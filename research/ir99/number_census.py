#!/usr/bin/env python3
"""Census of number alternations across the finalized counts list (338)
plus the entity forms. Enumerates the templates exactly as the finalized
plan states them and classifies every content word's number behaviour."""
import json
from collections import defaultdict

phrases = {}  # phrase -> family/class label

def add(p, label):
    phrases[p] = label

# general
for n in ["contract","instrument","financial instrument","position","asset",
          "liability","expense","gain","loss"]:
    add(f"derivative {n}", "general core")
for p in ["change in fair value of derivative",
          "gain on derivative","loss on derivative","hedge",
          "designated as a hedge","designated as hedges",
          "instruments are designated","contracts are designated",
          "hedge of the net investment","net investment hedge",
          "cash flow hedge","fair value hedge","ineffective portion",
          "notional","embedded derivative","forward contract",
          "futures contract","call option","call contract","put option",
          "put contract","option contract","swap","swaption",
          "cap agreement","lock agreement"]:
    add(p, "general core")
# IR
for i in ["contract","derivative","instrument","forward","future","option",
          "cap","floor","collar","swap","lock","swaption"]:
    add(f"interest rate {i}", "IR")
for q in ["zero coupon","single currency basis","basis"]:
    add(f"{q} swap", "IR")
# FX
for a in ["foreign exchange","foreign exchange rate","currency","currency rate"]:
    for i in ["contract","derivative","instrument","forward","future",
              "option","cap","floor","collar","swap","swaption"]:
        add(f"{a} {i}", "FX")
for i in ["agreement","contract","option"]:
    add(f"forward rate {i}", "FX")
add("forward foreign exchange", "FX")
# CP generic
for a in ["commodity","commodity price"]:
    for i in ["contract","derivative","instrument","forward","future",
              "option","cap","floor","collar","swap","swaption"]:
        add(f"{a} {i}", "CP")
# CP specific
anchors = ["crude oil","natural gas","heating oil","gasoline","propane",
           "ethanol","gold","silver","copper","aluminum","platinum",
           "palladium","corn","wheat","soybeans","soybean oil",
           "soybean meal","oats","rough rice","coffee","sugar","cocoa",
           "cotton","live cattle","feeder cattle","lean hogs","lumber"]
swap_ok = {"crude oil","natural gas","heating oil","gasoline","gold",
           "silver","copper"}
for a in anchors:
    for c in ["derivative","future","option","cap","floor","collar","swap"]:
        add(f"{a} {c}", "CP specific")
    if a in swap_ok:
        add(f"{a} swaption", "CP specific")
# CR
for i in ["swap","contract","derivative","instrument","option","index",
          "swaption","forward"]:
    add(f"credit default {i}", "CR ext")
for i in ["derivative","swap"]:
    add(f"credit {i}", "CR ext")
# EQ
for i in ["contract","derivative","instrument","forward","future","option",
          "swap","collar","swaption"]:
    add(f"equity {i}", "EQ ext")
for i in ["swap","forward","future"]:
    add(f"stock {i}", "EQ ext")

assert len(phrases) == 338, len(phrases)

# word inventory
words = defaultdict(set)
for p in phrases:
    for w in p.split():
        words[w].add(p)

def plural(w):
    if w.endswith("y") and w[-2] not in "aeiou":
        return w[:-1] + "ies"
    if w.endswith(("s","x","ch","sh")):
        return w + "es"
    return w + "s"

classes = {
    "y->ies": [], "s/es regular": [], "already plural in form": [],
    "irregular/other": [],
}
for w in sorted(words):
    if w in ("soybeans", "futures", "oats"):
        classes["already plural in form"].append((w, plural(w)))
    elif w in ("index", "basis"):
        classes["irregular/other"].append((w, {"index": "indices/indexes",
                                               "basis": "bases"}[w]))
    elif w.endswith("y") and w[-2] not in "aeiou":
        classes["y->ies"].append((w, plural(w)))
    elif w.endswith(("s", "x", "ch", "sh")) or True:
        # only count words that are nouns capable of plural in phrase-final
        # or standalone position; full inventory printed for the report
        classes["s/es regular"].append((w, plural(w)))

# phrase-final (head) words: the word that actually inflects
head_words = defaultdict(list)
for p in phrases:
    head_words[p.split()[-1]].append(p)

out = {
    "n_phrases": len(phrases),
    "distinct_words": {w: len(ps) for w, ps in sorted(words.items())},
    "y_ies_words": [w for w, _ in classes["y->ies"]],
    "already_plural": [w for w, _ in classes["already plural in form"]],
    "irregular": {w: p for w, p in classes["irregular/other"]},
    "head_word_phrase_counts": {w: len(ps) for w, ps in
                                sorted(head_words.items())},
    "liability_phrases": sorted(words["liability"]),
    "currency_phrases": len(words["currency"]),
    "futures_phrases": sorted(words["futures"]),
    "future_head_phrases": [p for p in phrases if p.split()[-1] == "future"],
}
print(json.dumps(out, indent=1))
