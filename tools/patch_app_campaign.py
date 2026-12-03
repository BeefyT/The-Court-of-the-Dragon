#!/usr/bin/env python3
"""patch_app_campaign.py [BASE.json] [OUT.json]

Puts the v0.12 campaign rules into Trench Companion's own campaign data types,
so they show in the app's campaign section rather than only as faction-rule
text. Shapes follow the app's data snapshot
(github.com/Bob-The-Seagull-King/trenchcompaniondatasnapshot):

  patron + patronrelationship   the three Elders, available to the Court only
  skill                         the Bloodline Skills (in their skillgroup), and
                                one Patron Skill per Elder pointing at its table
  skillgroup                    the three Bloodline Skill Tables, rollable by
                                any vampire like the standard tables
  explorationlocation           Court-only options on existing Locations, and
                                A Sealed Crypt on Legendary 28 (an empty roll)
  factionmodelrelationship      the Bled the Survivor Location adds
  factionrule                   the Grave-Soil Table and the Exploration rulings,
                                as text the app shows (one paragraph per row)
  upgrade + modelupgraderel.    The Embrace: a Bled upgrade that swaps it for a
                                Boyar (the app's replace_model hook)

Rules that have no app type stay as text in the Long Hunger faction rule: the
Grave-Soil Table (the app's injury table is shared by every faction), Thirst,
Vintage, the Embrace, and Locations whose app entry has no options list.

Re-running is safe: entries are matched by id and replaced."""
import json, os, sys

HB = 470028
SRC = "homebrew"
FC = "fc_dragoncourt"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEF = os.path.join(ROOT, "data", "CourtOfTheDragon-TrenchCompanion.json")
BASE = sys.argv[1] if len(sys.argv) > 1 else DEF
OUT = sys.argv[2] if len(sys.argv) > 2 else DEF


def D(*p, t="default"):
    return [{"tags": {"desc_type": t}, "content": x} for x in p]


COURT_ONLY = {"validate_location": {"allowed": [{"type": "faction", "value": [FC]}]}}


# ---------------------------------------------------------------- patrons
PATRON_NOTE = ("Court of the Dragon only. Each ELITE vampire's Patron is the "
               "Elder it pledged to; the Warband's Patron is the Voivode's Elder. "
               "A Patron Skill result lets a vampire choose any Skill of its "
               "pledged Elder except the Elder's Gift. From its 4th Advancement "
               "onward, a vampire may learn its own Elder's Gift instead of "
               "making an Advancement Roll.")


def patron(slug, name, url, lore):
    return {"id": f"pt_hb{HB}_{slug}", "name": name, "source": SRC,
            "tags": {"url_custom": url, "homebrew_id": HB}, "contextdata": {},
            "description": D(lore, PATRON_NOTE, t="paragraph")}


PATRONS = [
    patron("mara", "Mara, the Red Famine", "mara-the-red-famine",
           "The eldest and hungriest of the three Elders sleeping beneath "
           "Castle Dracula. Her blood is appetite; it grows by killing and "
           "drinking, and it pays the whole Court back."),
    patron("negruvoda", "Negru Voda, the Throne of Thorns", "negru-voda-the-throne-of-thorns",
           "The Black Voivode who ruled these mountains first. His blood is "
           "rulership; it grows by holding the leash."),
    patron("cazimir", "Cazimir, the Hundred-Graved", "cazimir-the-hundred-graved",
           "Buried a hundred times, risen from every grave. His blood is the "
           "curse that will not let the body rest; it grows by refusing to die."),
]
PATRON_RELS = [{"id": p["id"], "tags": [], "faction_id": [FC]} for p in PATRONS]


# ---------------------------------------------------------------- skills
ELDER_NAME = {"mara": "Mara", "negruvoda": "Negru Voda", "cazimir": "Cazimir"}
FOREIGN = ("A vampire pledged to another Elder may learn this Skill, but gains "
           "1 Thirst Marker when it does.")


def sg(elder):
    return f"sg_hb{HB}_{elder}"


# The three Bloodline Skill Tables, rolled like the standard tables. The app has
# no way to limit a skill table to one faction, so the name says whose it is.
SKILLGROUPS = [{"id": sg(e), "name": f"{n} Bloodline Skills (Court of the Dragon)",
                "source": SRC, "tags": {"category": "model", "homebrew_id": HB},
                "contextdata": {}} for e, n in ELDER_NAME.items()]


def roll_val(roll):
    lo, _, hi = roll.partition("-")
    return [int(lo), int(hi)] if hi else int(lo)


def skill(slug, elder, name, roll, text, ctx=None, gift=False):
    pid = f"pt_hb{HB}_{elder}"
    head = (f"{ELDER_NAME[elder]} Bloodline Skill Table: {roll}. {FOREIGN}" if roll else
            f"Elder's Gift of {ELDER_NAME[elder]}: a vampire pledged to "
            f"{ELDER_NAME[elder]} may learn this Skill instead of making an "
            "Advancement Roll, from its 4th Advancement onward. It cannot be "
            "rolled, chosen with Elder's Choice or a Patron Skill result, or "
            "learned by a vampire pledged to another Elder.")
    out = {"id": f"sk_hb{HB}_{slug}", "name": name + (" (Elder's Gift)" if gift else ""),
           "source": SRC, "tags": {"trait": True, "homebrew_id": HB},
           "contextdata": ctx or {}, "description": D(head, text), "options": [],
           "skill_group": [sg(elder)]}
    if roll:
        out["table_val"] = roll_val(roll)
    return out


def patron_skill(elder):
    """The one Skill each Elder offers as a Patron. Listing the whole table
    under the Patron as well duplicated it on the Advancement screen."""
    n = ELDER_NAME[elder]
    return {"id": f"sk_hb{HB}_bloodof{elder}", "name": f"Blood of {n}",
            "source": SRC, "tags": {"homebrew_id": HB}, "contextdata": {},
            "description": D(f"Patron Skill: choose any Skill on the {n} Bloodline "
                             "Skill Table except the Elder's Gift. A vampire "
                             f"pledged to another Elder gains 1 Thirst Marker "
                             "if it does."),
            "options": [], "skill_group": [f"pt_hb{HB}_{elder}"]}


def elders_choice(slug, val):
    return {"id": f"sk_hb{HB}_{slug}", "name": "Elder's Choice", "source": SRC,
            "tags": {"homebrew_id": HB}, "contextdata": {},
            "description": D("Choose any Skill on this Bloodline Skill Table "
                             "except the Elder's Gift. " + FOREIGN),
            "options": [], "table_val": val,
            "skill_group": [sg(e) for e in ELDER_NAME]}


SKILLS = [
    # Mara
    skill("bloodinthewater", "mara", "Blood in the Water", "3-4",
          "Add 2\" to this model's Movement when it takes a Charge ACTION against "
          "a model with 1 or more BLOOD MARKERS."),
    skill("satethekill", "mara", "Sate the Kill", "5-6",
          "When this model takes an enemy Out of Action with a Melee Attack, it "
          "gains 1 Sated (no action, no roll)."),
    skill("bloodscent", "mara", "Bloodscent", "7",
          "This model's Feed ACTION may target a model within 2\" instead of 1\"."),
    skill("sharedfeast", "mara", "Shared Feast", "8-9",
          "Whenever this model gains Sated from a Feed ACTION or from Sate the "
          "Kill, one friendly VAMPIRE within 6\" also gains 1 Sated. Once per "
          "Activation."),
    skill("bottomless", "mara", "Bottomless", "10-11",
          "This model can hold up to 8 Sated instead of 6. At 7-8 Sated it is "
          "Blood-Crazed."),
    skill("theredfamine", "mara", "The Red Famine", None,
          "While Ascended, this model's Melee Attacks gain +1 INJURY DICE "
          "against any model carrying 1 or more BLOOD MARKERS.", gift=True),
    # Negru Voda
    skill("witheringgaze", "negruvoda", "Withering Gaze", "3-4",
          "At the end of this model's Activation, choose 1 enemy model within 8\" "
          "and in Line of Sight. That model adds -1 DICE to its next Success Roll."),
    skill("seatofcommand", "negruvoda", "Seat of Command", "5-6",
          "This model gains the DOMINION keyword.",
          ctx={"keyword_add": {"value": ["kw_dominion"]}}),
    skill("voiceofthevoivode", "negruvoda", "Voice of the Voivode", "7",
          "While this model is on the battlefield and not Down, add +1 DICE to "
          "your Warband's Morale Checks."),
    skill("thedrivenhunt", "negruvoda", "The Driven Hunt", "8-9",
          "Friendly Blood-Crazed models within 6\" of this model add +1 DICE to "
          "their Melee Attacks."),
    skill("greaterdread", "negruvoda", "Greater Dread", "10-11",
          "Enemy models within 3\" of this model treat all their Success Rolls as "
          "Risky Success Rolls. This does not apply to Morale Checks."),
    skill("thethroneofthorns", "negruvoda", "The Throne of Thorns", None,
          "Enemies treat the area within 6\" of this model as Difficult terrain, "
          "and while this model is on the battlefield and not Down, your Warband "
          "ignores the Shaken rule.", gift=True),
    # Cazimir
    skill("burieddeep", "cazimir", "Buried Deep", "3-4",
          "In the Trauma Step, make two D66 rolls on the Grave-Soil Table for this "
          "model and choose which result to use."),
    skill("knitthewound", "cazimir", "Knit the Wound", "5-6",
          "This model's REGENERATE value rises by 1, to a maximum of REGENERATE (3)."),
    skill("risefromthemire", "cazimir", "Rise from the Mire", "7",
          "The first time this model is taken Down each game, it immediately "
          "stands and may move 3\". This does not trigger on a Grave-Law reform."),
    skill("unquietbody", "cazimir", "Unquiet Body", "8-9",
          "This model gains TOUGH. A model that already has TOUGH re-rolls this "
          "result.", ctx={"keyword_add": {"value": ["kw_tough"]}}),
    skill("gravechill", "cazimir", "Grave-Chill", "10-11",
          "The first BLOOD MARKER that would be placed on this model each Turn is "
          "not placed."),
    skill("thehundredgraves", "cazimir", "The Hundred Graves", None,
          "The first time this model would be taken Out of Action each game, it is "
          "instead removed and reforms at a friendly board edge at the start of "
          "your next Turn with 2 Sated. This does not trigger if the wound was "
          "caused by a FIRE or BLESSED attack.", gift=True),
    elders_choice("elderschoice", 2),
    elders_choice("elderschoice_end", 12),
] + [patron_skill(e) for e in ELDER_NAME]



# ---------------------------------------------------------------- rule text
# The two campaign tables, as faction rules so the app shows them. One
# paragraph per row in a fixed format that gen_codex.py turns back into tables:
#   "<D66> - <Result>: <effect> Thirst: <n>."
#   "<Table> <roll> - <Location>: <ruling>"
def P(*p):
    return [{"tags": {"desc_type": "paragraph"}, "content": x} for x in p]


GRAVE_SOIL_ROWS = [
    ("11", "Lost to the Hunger", "It gains Thirst Markers until it is Lost.", "to Lost"),
    ("12", "Staked", "The enemy has the head and the heart. Resolve as Captured: your "
     "opponent may ransom it back, and if the ransom is paid, treat this result as "
     "Grave-Sleep. If no ransom is paid, it misses the next game and the captor "
     "gains 2 Glory.", "2 if not ransomed"),
    ("13", "Grave-Palsy", "All Success Rolls for this model are Risky Success Rolls.", "1"),
    ("14", "Consecrated Wound", "A blessed blade's cut that will not close. Its "
     "REGENERATE is reduced by 1 (minimum 0).", "1"),
    ("15", "Sun-Blind", "-1 DICE to its Ranged Attacks; what the sun burns does not "
     "regrow. If it suffers this a second time, it is Lost.", "1"),
    ("16", "The Stake Is Still In", "+1 INJURY DICE to Injury Rolls for attacks that "
     "target it.", "1"),
    ("21", "Restless in the Coffin", "It must be the first model you deploy in any game "
     "it takes part in, and loses INFILTRATOR.", "1"),
    ("22", "A Century Forgotten", "It can no longer gain Experience. It may be assigned "
     "Promotion Dice as if it were a Troop; if one rolls a 6, it regains the ability "
     "to gain Experience.", "1"),
    ("23", "Sun-Sick", "The first time it is deployed in a game, roll a D6. On a 1-2, "
     "-1 DICE to its rolls for the rest of the game.", "1"),
    ("24", "Fear of the Slayer", "Write down the enemy Warband. -1 DICE to its Melee "
     "Attacks against models from that Warband.", "1"),
    ("25", "Solitary Hunger", "It cannot be deployed within 8\" of a friendly model.", "1"),
    ("26", "The Counting", "The strigoi's curse: it must count every spilled seed. At "
     "the start of each of its Activations, roll a D6. On a 1 it takes no ACTIONS "
     "that Activation.", "1"),
    ("31", "Sluggish Blood", "While it is in its Base state (0-2 Sated), -2\" Movement "
     "and -1 DICE to the Risky Success Roll for its Dash ACTIONS.", "1"),
    ("32", "Blood-Price", "Before you deploy it, spend 1 Vintage or 10 ducats from your "
     "Strongbox. This does not count towards your Threshold Value.", "1"),
    ("33", "The Elder's Voice", "When it is Activated more than 1\" from any enemy "
     "model, its first ACTION must be a Dash, and the first 3\" of that move must be "
     "in a straight line away from where it started. If it is Down, it stands and "
     "moves 3\" in a straight line away.", "1"),
    ("34", "Thin Blood", "-1 DICE to the Risky Success Roll for its Feed ACTION.", "1"),
    ("35", "Torpor", "It cannot be used in the next game.", "1"),
    ("36", "Grave-Robbed", "All of its Battlekit is lost, unless it cannot be removed.", "0"),
    ("41-63", "Grave-Sleep", "No effect.", "0"),
    ("64", "Fattened", "Remove 1 Thirst Marker from it.", "-1"),
    ("65", "Bitter Vintage", "It gains D3 Experience.", "0"),
    ("66", "Grudge of the Blood", "Write down the enemy Warband. +1 DICE to its Melee "
     "Attacks against models from that Warband.", "0"),
]

EXPLORATION_ROWS = [
    ("Common", 4, "Moonshine Stash", "Sell, or Cellar It: gain 3 Vintage."),
    ("Common", 9, "Survivor", "Add a Bled with no Battlekit, or Drain Them: gain 2 Vintage."),
    ("Common", 16, "Sniper's Lair", "A Vein-Seeker Rifle. If you cannot take it, gain "
     "its Cost in ducats instead."),
    ("Rare", 12, "Ransacked Alchemist Workshop", "Curative Fluids remove 1 Thirst "
     "Marker from a vampire, but not the injury that came with it. This does not "
     "count towards the once-per-Campaign-Phase Quench."),
    ("Rare", 32, "Abandoned Resurrection Machines", "The Salvaged Resurrection Machine "
     "removes 1 Thirst Marker and the injury that came with it from one vampire."),
    ("Legendary", 8, "Esoteric Library", "The Court may choose Study, or The Scholomance "
     "Hand: in the next Quartermaster Step, one ELITE vampire may buy another Elder's "
     "Elder Blood gift at its normal Cost. It gains 1 Thirst Marker."),
    ("Legendary", 10, "Hidden Passages", "Duplicate, or The Crypt Road: choose one model. "
     "In every game, it may use the Coffin of Grave-Soil's Buried Advance."),
    ("Legendary", 16, "Treasure of the Holies", "Score the D3 Campaign Victory Points as "
     "normal. Instead of the Glory Item, you may take Laid Before the Elders: gain 10 "
     "Vintage."),
    ("Legendary", 18, "Skull of a Saint", "The Screaming Skull option, or Ground into the "
     "Grave-Soil: one vampire's REGENERATE rises by 1 (maximum 3), and it loses "
     "Consecrated Wound if it has it."),
    ("Legendary", 23, "Patron's Visit", "Exchange Glory for Campaign Victory Points as "
     "normal, or The Elder Dreams: one vampire pledged to the Voivode's Elder learns "
     "that Elder's star skill now, without waiting for its 4th Advancement."),
    ("Legendary", 26, "Sample of Holy DNA", "It cannot be given to a VAMPIRE; a Bled or a "
     "Mercenary may be treated with it. Or Grace Drunk Down: one vampire drinks it, and "
     "The Betrayed Church no longer applies to attacks against it."),
    ("Legendary", 28, "A Sealed Crypt (Court only)", "A lesser tomb of the Order. Choose "
     "one. Wake the sleeper: add a Boyar to your Warband at no Cost; you pay for its "
     "Order as normal, and it has no Battlekit. Drain it: gain 15 Vintage."),
]

GRAVE_SOIL_RULE = {
    "id": "rl_dragoncourt_gravesoil", "name": "Campaign: The Grave-Soil Table",
    "source": SRC, "tags": [], "contextdata": [], "options": [],
    "description": P(
        "Roll D66 for each ELITE vampire taken Out of Action (see Campaign Play: The "
        "Long Hunger). Slots 11, 12, 14, 26, 31, 32, 34 and 64 carry rules of their "
        "own; every other result has the same effect as the standard Trauma Table "
        "result in the same slot, renamed for the dead.",
        *[f"{d} - {n}: {e} Thirst: {t}." for d, n, e, t in GRAVE_SOIL_ROWS])}

EXPLORATION_RULE = {
    "id": "rl_dragoncourt_exploration", "name": "Campaign: Exploration Rulings",
    "source": SRC, "tags": [], "contextdata": [], "options": [],
    "description": P(
        "Rulings for Locations that name a Faction or assume Battle Scars, and the "
        "Court's own options. A Court option is taken instead of the Location's other "
        "options. Where the app's Location takes options, these also appear there.",
        *[f"{t} {r} - {n}: {x}" for t, r, n, x in EXPLORATION_ROWS])}

RULES = [GRAVE_SOIL_RULE, EXPLORATION_RULE]

# ---------------------------------------------------------------- exploration
def option(base, slug, name, text, ctx=None):
    c = dict(COURT_ONLY)
    c.update(ctx or {})
    return {"id": f"{base}_hb{HB}_{slug}", "name": name, "source": SRC,
            "tags": {"location_option": base, "homebrew_id": HB},
            "contextdata": c, "description": D(text), "options": []}


BLED_EXPLORE = "rel_dragoncourt_fc_md_bled_explore"

LOCATIONS = [
    option("el_moonshinestash", "cellarit", "Cellar It (Court of the Dragon)",
           "Gain 3 Vintage."),
    option("el_survivor", "bled", "Bled (Court of the Dragon)",
           "Add a Bled with no Battlekit to your Warband.",
           {"gain_new_model_from_list": {"count": 1, "id": [BLED_EXPLORE]}}),
    option("el_survivor", "drainthem", "Drain Them (Court of the Dragon)",
           "Gain 2 Vintage instead of adding a model."),
    option("el_snipersnest", "veinseeker", "Vein-Seeker Rifle (Court of the Dragon)",
           "Add a Vein-Seeker Rifle to your Arsenal. If you cannot take it, gain "
           "its Cost in ducats instead.",
           {"gain_all_from_list": {"obey_faction": True, "obey_restriction": True,
                                   "alternate_value": True,
                                   "id": ["rel_dragoncourt_fc_eq_dc_veinseekerrifle"]}}),
    option("el_esotericlibrary", "study", "Study Esoteric Library (Court of the Dragon)",
           "At the start of each game, after deployment, you can pick 1 model "
           "(friend or foe). Place 1 BLOOD MARKER next to the model that you pick.",
           {"add_as_modifier": {}, "add_to_warband": {}}),
    option("el_esotericlibrary", "scholomancehand", "The Scholomance Hand (Court of the Dragon)",
           "In the next Quartermaster Step, one ELITE vampire may buy another "
           "Elder's Elder Blood gift at its normal Cost. It gains 1 Thirst Marker."),
    option("el_skullofasaint", "hellskull", "Hell Skull (Court of the Dragon)",
           "The skull screams as you mount it on a pole to mock God and paint it "
           "with blasphemous names. Add a Screaming Skull to your Warband's "
           "Arsenal.",
           {"gain_all_from_list": {"id": ["rel_fc_eq_hellskull"]}}),
    option("el_skullofasaint", "groundintogravesoil", "Ground into the Grave-Soil (Court of the Dragon)",
           "One vampire's REGENERATE rises by 1 (maximum 3), and it loses "
           "Consecrated Wound if it has it."),
]

# A Sealed Crypt sits on Legendary 28, a roll the official table leaves empty.
# The app lists it for every Warband (as it lists every faction's options) but
# only the Court can take its options, so other factions still find nothing.
SEALED = f"el_hb{HB}_sealedcrypt"
LOCATIONS += [
    {"id": SEALED, "name": "A Sealed Crypt (Court of the Dragon)", "source": SRC,
     "tags": {"exploration_table": "et_legendarylocations", "homebrew_id": HB},
     # no faction lock on the Location itself: no official Location has one,
     # and the app hid it from everyone. Its options carry the lock instead.
     "contextdata": {"location_rule_option": {}},
     "description": D("Court of the Dragon only. A lesser tomb of the Order, its "
                      "sleeper still waiting. Choose one of the following options. "
                      "Any other Warband discovers nothing on this roll, as the "
                      "official table has no Location on 28."),
     "location_value": 28,
     "options": [{"ref_id": f"ot_hb{HB}_sealedcrypt", "name": "", "tags": {"base_loc": True},
                  "description": [], "category": "type", "type": "text", "single": True,
                  "strictness": "strict", "predefined_options": [],
                  "option_context": {"basic_option_default": {}},
                  "data_search": {"searchtype": "complex", "searchparam": {
                      "type": "explorationlocation", "request": {
                          "operator": "and", "terms": [{
                              "item": "tags", "value": "location_option",
                              "equals": True, "strict": True, "istag": True,
                              "tagvalue": SEALED}], "subparams": []}}}}]},
    option(SEALED, "wake", "Wake the Sleeper",
           "Add a Boyar to your Warband at no Cost. You pay for its Order as "
           "normal, and it has no Battlekit."),
    option(SEALED, "drain", "Drain It", "Gain 15 Vintage."),
]

FMR = [{"id": BLED_EXPLORE, "source": SRC, "tags": [], "name": "",
        "contextdata": {"option_search_viable": {}}, "options": [],
        "faction_id": [], "model_id": "md_dragoncourt_bled", "captain": False,
        "mercenary": False, "cost": 12, "cost_type": 0, "restricted_models": [],
        "warband_minimum": 1, "warband_maximum": 1}]

# The Embrace, as a Bled upgrade that swaps the model for a Boyar. Same shape as
# the official Martyr Penitent resurrection (up_resurrection), which uses the
# app's replace_model hook. The app cannot check that the Bled was Promoted or
# that this is a campaign, so the text says so.
# After a replace_model swap the app fixes the new model's price, so an Order
# bought afterwards adds nothing to the Warband total (tested: Bled 12 + Embrace
# 50 + Feeder stayed at 62). The Order's cost is therefore folded into one
# Embrace per Order. Optional extras bought after the swap (Knight-Captain,
# Elder Blood) are also uncharged by the app; the text says to pay them by hand.
ORDERS = [("feeder", "Feeder", 20), ("anchor", "Anchor", 25),
          ("hunt", "Huntsman", 30), ("butcher", "Butcher", 40)]


def embrace(slug, order, cost):
    up = {"id": f"up_hb{HB}_embrace_{slug}",
          "name": f"The Embrace: {order} (campaign, Promoted Bled only)",
          "source": SRC, "tags": {"trait": True, "homebrew_id": HB},
          "contextdata": {"replace_model": {"new_id": "md_dragoncourt_boyar",
                                            # the model's value after the swap: the
                                            # Bled's 12 plus what the Embrace cost
                                            # (tested: new_price sets it outright)
                                            "new_price": 12 + 50 + cost,
                                            "self_discount": True}},
          "description": D(
              "Campaign only. A Bled that has been Promoted may be Embraced in the "
              f"next Quartermaster Step: it becomes a Boyar with the Order of the "
              f"{order}. The cost is 50 ducats plus the Order's {cost}. After the "
              f"swap, give the Boyar the {order} Order; it is already paid for.",
              "It keeps its Experience, pledges to one Elder, and begins with 1 "
              "Thirst Marker. The app does not charge for upgrades bought after the "
              "swap: if you add Knight-Captain (20 ducats) or an Elder Blood gift "
              "(25 ducats), take their cost from your Strongbox by hand."),
          "options": [], "keywords": [], "modifiers": []}
    rel = {"id": f"rel_dragoncourt_md_up_hb{HB}_embrace_{slug}", "source": SRC,
           "tags": [], "name": "", "contextdata": [], "options": [],
           "model_id_set": ["md_dragoncourt_bled"], "upgrade_id": up["id"],
           "cost": 50 + cost, "cost_type": 0, "restricted_upgrades": [],
           "warband_limit": 0, "required_upgrades": []}
    return up, rel


EMBRACES = [embrace(*o) for o in ORDERS]

# ids from earlier runs of this patch that are no longer used
RETIRED = {"upgrade": {f"up_hb{HB}_embrace"},
           "modelupgraderelationship": {f"rel_dragoncourt_md_up_hb{HB}_embrace"}}

ADDITIONS = {
    "factionrule": RULES,
    "upgrade": [u for u, _ in EMBRACES],
    "modelupgraderelationship": [r for _, r in EMBRACES],
    "skillgroup": SKILLGROUPS,
    "patron": PATRONS,
    "patronrelationship": PATRON_RELS,
    "skill": SKILLS,
    "explorationlocation": LOCATIONS,
    "factionmodelrelationship": FMR,
}


def main():
    doc = json.load(open(BASE, encoding="utf-8"))
    blocks = {b["type"]: b for b in doc["files"]}
    for btype, ids in RETIRED.items():
        if btype in blocks:
            n = len(blocks[btype]["data"])
            blocks[btype]["data"] = [o for o in blocks[btype]["data"] if o["id"] not in ids]
            if n - len(blocks[btype]["data"]):
                print(f"  {btype:26} -{n - len(blocks[btype]['data'])} retired")
    for btype, items in ADDITIONS.items():
        if btype not in blocks:
            blocks[btype] = {"type": btype, "data": []}
            doc["files"].append(blocks[btype])
        data = blocks[btype]["data"]
        index = {o["id"]: n for n, o in enumerate(data)}
        added = replaced = 0
        for obj in items:
            if obj["id"] in index:
                data[index[obj["id"]]] = obj
                replaced += 1
            else:
                data.append(obj)
                added += 1
        print(f"  {btype:26} +{added} added, {replaced} replaced, {len(data)} total")
    fac = blocks["faction"]["data"][0]
    for r in RULES:
        if r["id"] not in fac["rules"]:
            fac["rules"].append(r["id"])
    json.dump(doc, open(OUT, "w", encoding="utf-8", newline="\n"),
              indent=2, ensure_ascii=False)
    print("out:", OUT)


if __name__ == "__main__":
    main()
