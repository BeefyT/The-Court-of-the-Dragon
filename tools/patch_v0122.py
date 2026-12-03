#!/usr/bin/env python3
"""patch_v0122.py [BASE.json] [OUT.json]

v0.12.2 - fifth playtest. Re-running is safe: every edit sets a value by id.

- Vein-Wife: profile Armour 0 (her fixed Standard Armour already gives -1; the
  app added both and she played at -2).
- The Solomonar is retired; his Rain-Book becomes a Glory Item (3 Glory, HELD).
- Offer the Vein: drinking from your own Bled needs no Success Roll; the Feed
  rule says which feeding is Risky."""
import json, os, re, sys

HB = 470028
SRC = "homebrew"
FC = "fc_dragoncourt"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEF = os.path.join(ROOT, "data", "CourtOfTheDragon-TrenchCompanion.json")
BASE = sys.argv[1] if len(sys.argv) > 1 else DEF
OUT = sys.argv[2] if len(sys.argv) > 2 else DEF


def D(*p, t="default"):
    return [{"tags": {"desc_type": t}, "content": x} for x in p]


RAINBOOK = {
    "id": "eq_dc_rainbook", "name": "The Rain-Book", "source": SRC,
    "tags": {"trait": True, "homebrew_id": HB}, "category": "equipment",
    "distance": None, "stats": [], "contextdata": [],
    "description": D(
        "GLORY ITEM. HELD, Limit 1. Ten scholars enter the Scholomance; nine walk out. "
        "The tenth left his book behind, and the weather in it still answers. "
        "Read the Weather ACTION: take a Risky Success Roll. On a Failure the "
        "model's Activation ends. On a Success pick one of the following; on a "
        "Critical Success pick one or both. Each lasts until the start of the "
        "bearer's next Activation. Hail: -1 DICE to all Ranged Attacks made by any "
        "model. Mountain Fog: no model may be targeted by a Ranged Attack made from "
        "more than 12\" away."),
    "lore": [], "options": [], "keywords": ["kw_held"], "modifiers": [], "abilities": []}

RAINBOOK_REL = {"id": "rel_dragoncourt_fc_eq_dc_rainbook", "source": SRC, "tags": [],
                "name": "The Rain-Book", "contextdata": [], "faction_id": [FC],
                "equipment_id": "eq_dc_rainbook", "cost": 3, "costtype": 1, "limit": 1}

OFFER_THE_VEIN = D(
    "Once per Activation, a friendly VAMPIRE with the FEED keyword within 1\" of a "
    "friendly Bled may take a Feed ACTION targeting it without taking a Success "
    "Roll: the Bled is offering. Place the BLOOD MARKER on the Bled and the vampire "
    "gains its Sated as normal; then make an Injury Roll against the Bled, which may "
    "take it Out of Action.")

FEED_OLD = ("Feed is a Risky action - a failure ends the Activation - so it is "
            "usually taken last.")
FEED_NEW = ("Feed is a Risky action - a failure ends the Activation - so it is "
            "usually taken last. The exception is a friendly Bled, which offers the "
            "vein and needs no roll (see the Bled's Offer the Vein).")

RETIRE = {
    "model": {"md_dragoncourt_solomonar"},
    "factionmodelrelationship": {"rel_dragoncourt_fc_md_dragoncourt_solomonar"},
    "modelequipmentrelationship": {"rel_dragoncourt_md_eq_solomonar"},
    "ability": {"ab_dc_therainbook", "ab_dc_mistofthepasses"},
}


def main():
    doc = json.load(open(BASE, encoding="utf-8"))
    blocks = {b["type"]: b for b in doc["files"]}
    B = {t: {o["id"]: o for o in b["data"]} for t, b in blocks.items()}
    report = []

    B["model"]["md_dragoncourt_veinwife"]["stats"]["armour"] = 0
    report.append("Vein-Wife armour stat -> 0 (Standard Armour carries the -1)")

    for btype, ids in RETIRE.items():
        n = len(blocks[btype]["data"])
        blocks[btype]["data"] = [o for o in blocks[btype]["data"] if o["id"] not in ids]
        report.append(f"retired {n - len(blocks[btype]['data'])} from {btype}")

    for btype, obj in [("equipment", RAINBOOK),
                       ("factionequipmentrelationship", RAINBOOK_REL)]:
        data = blocks[btype]["data"]
        idx = {o["id"]: n for n, o in enumerate(data)}
        if obj["id"] in idx:
            data[idx[obj["id"]]] = obj
        else:
            data.append(obj)
    report.append("Rain-Book Glory Item: 3 Glory, HELD, Limit 1")

    B["ability"]["ab_dc_offerthevein"]["description"] = OFFER_THE_VEIN
    for blk in B["factionrule"]["rl_dragoncourt_satedmarkers"]["description"]:
        if blk["content"].endswith(FEED_OLD):
            blk["content"] = blk["content"][: -len(FEED_OLD)] + FEED_NEW
            report.append("Feed rule: friendly Bled exception added")

    # set, don't replace: a plain replace of "Rules v0.12." also matched inside
    # "Rules v0.12.2." on a second run and produced "v0.12.2.2"
    for blk in doc["description"]:
        new = re.sub(r"Rules v[0-9]+(?:\.[0-9]+)*\.", "Rules v0.12.2.", blk["content"])
        if new != blk["content"]:
            blk["content"] = new
            report.append("version -> v0.12.2")

    json.dump(doc, open(OUT, "w", encoding="utf-8", newline="\n"),
              indent=2, ensure_ascii=False)
    print("out:", OUT)
    for line in report:
        print(" ", line)


if __name__ == "__main__":
    main()
