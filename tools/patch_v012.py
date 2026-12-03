#!/usr/bin/env python3
"""patch_v012.py [BASE.json] [OUT.json]

v0.12 - The Long Hunger, Campaign v0.6. Rewrites the campaign faction rule,
opens a small Battlekit list to the Bled (the Embrace needs Bled that can
survive), and bumps the rules version.

Re-running is safe: every edit sets a value by id rather than appending."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEF = os.path.join(ROOT, "data", "CourtOfTheDragon-TrenchCompanion.json")
BASE = sys.argv[1] if len(sys.argv) > 1 else DEF
OUT = sys.argv[2] if len(sys.argv) > 2 else DEF


def D(*p, t="paragraph"):
    return [{"tags": {"desc_type": t}, "content": x} for x in p]


# App-safe text: no Romanian diacritics (gen_codex.DISPLAY restores them) and
# " - " for the em dash (gen_codex.polish restores it).
LONG_HUNGER = D(
    "These rules apply when a Court of the Dragon Warband plays in a campaign. "
    "They replace the Trauma Step for ELITE vampires, change how Court ELITE "
    "vampires advance, and add rulings for the Exploration Step. Every other "
    "Campaign Phase step is unchanged. The herd - the Bled and the Strix - are "
    "mortal and follow the standard rules.",

    "Patron: each ELITE vampire's Patron is the Elder it pledged to. The "
    "Warband's Patron, used for Patron's Visit, is the Voivode's Elder; it does "
    "not change if the Voivode is Lost and replaced. A model that is not a "
    "VAMPIRE re-rolls any Patron Skill result.",

    "Advancement: Court ELITE vampires advance on the standard Skill Tables and "
    "on the Bloodline Skill Tables, and may learn their Elder's star skill from "
    "their 4th Advancement onward. See The Bloodlines.",

    "The Grave-Soil Table: an ELITE vampire never rolls on the Trauma Table and "
    "never gains Battle Scars. In the Trauma Step, make a D66 roll on the "
    "Grave-Soil Table for each ELITE vampire taken Out of Action during the "
    "game. Results 13-35 give the model 1 Thirst Marker as well as their "
    "effect. Injuries are recorded on the Warband Roster and follow the "
    "standard rules: a model suffers each injury only once, and a repeat is "
    "re-rolled. 'Tis But a Scratch re-rolls a Grave-Soil result, and War-Luck "
    "lets a model take 4 Thirst Markers before it is Lost.",

    "The Thirst: Thirst Markers stay on the model until Quenched. "
    "1 Thirst - Fraying: it becomes Blood-Crazed at 4+ Sated instead of 5+. "
    "2 Thirst - Slipping: halve its Leash ranges, both projected and received. "
    "3 Thirst - Lost: replace its entry on your Warband Roster with a Shrike; "
    "its Experience and Skills are gone and its Battlekit moves to your "
    "Arsenal. A Promoted Shrike that becomes Lost loses ELITE, its Experience "
    "and its Skills, and returns to a standard Shrike.",

    "The Hunger Gives: a vampire deploys with 1 SATED MARKER for each Thirst "
    "Marker it has, to a maximum of 2. This does not apply to the Voivode.",

    "If the Voivode is Lost, promote one Boyar to Voivode - keeping its "
    "Experience, Skills and any Battlekit it can legally carry - or recruit a "
    "new Voivode at the Quartermaster Step.",

    "Torpor: the Shrike and the Leech make Survival Rolls as normal Troops, but "
    "on a 1-2 they are not removed from your roster - they enter Torpor and "
    "miss the next battle.",

    "The Vintage: when your Warband collects Loot in the Exploration Step, you "
    "may take any portion of it as Vintage instead of ducats, at 10 ducats = 1 "
    "Vintage. Vintage cannot be spent on Battlekit, Glory Items or recruits. "
    "Quench: in the Quartermaster Step you may spend 10 Vintage to remove 1 "
    "Thirst Marker from one vampire, no more than once per Campaign Phase. "
    "Quenching does not remove the injury that came with the Thirst.",

    "Grave-Robbers: when your Warband discovers an Exploration Location it has "
    "already discovered, it gains 2 Vintage instead of nothing.",

    "Promotions: the Strix cannot be Promoted. A Shrike or Leech that is "
    "Promoted pledges to one Elder when it is Promoted; Limited Potential still "
    "applies. Any model that pledges after Warband creation may buy its Elder's "
    "Elder Blood gift in the Quartermaster Step that follows.",

    "The Embrace: a Bled may be Promoted, but does not remain a mortal ELITE. "
    "In the next Quartermaster Step, choose one. Embrace it: pay 50 ducats plus "
    "the cost of an Order, and replace its entry with a Boyar. It keeps its "
    "Experience, pledges to one Elder, may buy that Elder's Elder Blood gift, "
    "and begins with 1 Thirst Marker. Cast it back: it loses ELITE and remains "
    "a Bled.",

    "Hunted by Both Sides: when an enemy Warband takes a Court ELITE vampire "
    "Out of Action in a campaign game, that Warband gains +1 Glory. Heaven pays "
    "for apostates, and Hell collects on the debt.",

    "Exploration: the Court of the Dragon is not The Court named on the "
    "Exploration Location Tables, which is the Court of the Seven-Headed "
    "Serpent. Use the Court of the Dragon rulings and Court options below. The "
    "Court may always take an option open to any Warband instead.",
)

BLED_DESC = D("The Bled may take one of the following: a Knife, a Trench Club, "
              "or a Polearm (the pitchfork). It may take no other Battlekit.",
              t="default")
# Same shape as the official Brazen Bull: "removed" closes whole categories,
# "required" names the only items allowed in a category.
BLED_RESTRICT = {"model_equipment_restriction": {
    "removed": [{"category": c, "res_type": "all", "value": ""}
                for c in ["equipment", "ranged", "grenade", "armour", "shield"]],
    "required": [{"category": "melee", "res_type": "id", "value": e}
                 for e in ["eq_knifedagger", "eq_trenchclub", "eq_trenchpolearm"]]}}

VERSION_OLD = "Rules v0.11."
VERSION_NEW = "Rules v0.12."


def main():
    doc = json.load(open(BASE, encoding="utf-8"))
    B = {b["type"]: {o["id"]: o for o in b["data"]} for b in doc["files"]}
    report = []

    B["factionrule"]["rl_dragoncourt_longhunger"]["description"] = LONG_HUNGER
    report.append(f"Long Hunger rule: {len(LONG_HUNGER)} paragraphs")

    bled = B["model"]["md_dragoncourt_bled"]
    bled["description"] = BLED_DESC
    bled["contextdata"] = BLED_RESTRICT
    # stats.potential: 0 normal, 1 Limited Potential, 2 cannot be Promoted.
    # The Embrace needs the Bled to be Promotable.
    bled["stats"]["potential"] = 0
    report.append("Bled: Knife / Trench Club / Polearm only; can be Promoted")

    bumped = 0
    for blk in doc["description"]:
        if VERSION_OLD in blk["content"]:
            blk["content"] = blk["content"].replace(VERSION_OLD, VERSION_NEW)
            bumped += 1
    report.append(f"version string bumped: {bumped}"
                  + ("" if bumped else " (already v0.12?)"))

    json.dump(doc, open(OUT, "w", encoding="utf-8", newline="\n"),
              indent=2, ensure_ascii=False)
    print("out:", OUT)
    for line in report:
        print(" ", line)


if __name__ == "__main__":
    main()
