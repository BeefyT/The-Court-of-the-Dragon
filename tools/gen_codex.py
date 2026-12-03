#!/usr/bin/env python3
"""gen_codex.py [SRC.json] [OUT.md]

Generates the Court of the Dragon codex from the Trench Companion JSON, which is
the authoritative artifact. Mechanical sections (armoury, battlekit, warband
entries, mercenaries, glory items, special rules, campaign) are derived from the
data so codex and app cannot drift. Prose sections that have no representation in
the app schema (the opening lore, the Bloodline Skill Tables) are held here as
text. The Grave-Soil and Exploration tables come from the JSON, one faction-rule
paragraph per row, and are rebuilt into tables here.

Also writes docs/Court-of-the-Dragon-Campaign.md, the campaign supplement, from
the same campaign text plus its own header and design notes."""
import json, sys, re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else \
    os.path.join(ROOT, "data", "CourtOfTheDragon-TrenchCompanion.json")
OUT = sys.argv[2] if len(sys.argv) > 2 else \
    os.path.join(ROOT, "docs", "Court-of-the-Dragon-Codex.md")
SNAP = os.path.join(ROOT, "data", "core-keywords.json")

doc = json.load(open(SRC, encoding="utf-8"))
B = {b["type"]: {o["id"]: o for o in b["data"]} for b in doc["files"]}
ORDER = {b["type"]: [o["id"] for o in b["data"]] for b in doc["files"]}

# keyword display names: core snapshot + this homebrew
KWN = {}
try:
    KWN.update(json.load(open(SNAP, encoding="utf-8")))
except FileNotFoundError:
    print("warning: data/core-keywords.json missing; core keyword names will "
          "fall back to their ids", file=sys.stderr)
for k in B.get("keyword", {}).values():
    KWN[k["id"]] = k["name"]

DUC, GLR = "\U0001F451", "\u263C"


DISPLAY = {
    "Carlig": "C\u00e2rlig",
    "The Calusar": "The C\u0103lu\u0219ar",
    "Calusar": "C\u0103lu\u0219ar",
    "The Cup of Targoviste": "The Cup of T\u00e2rgovi\u0219te",
    "Negru Voda": "Negru Vod\u0103",
    "The Tablia": "The T\u0103blia",
}


def disp(name):
    return DISPLAY.get(name, name)


def polish(t):
    """restore typography the app-safe JSON had to flatten"""
    for a, b in DISPLAY.items():
        t = t.replace(a, b)
    t = t.replace(" - ", " \u2014 ")
    t = t.replace("star skill", "\u2605 skill")
    t = re.sub(r"\+1 Glory\b", "+1\u263c", t)
    t = re.sub(r"\b(\d+) Glory\b", "\\1\u263c", t)
    t = re.sub(r"\(\+1\u263c for", "(+1\u263c for", t)
    return t


def text(obj, joiner="\n"):
    return polish(joiner.join(d.get("content", "")
                              for d in obj.get("description", [])))


def paras(obj):
    return [polish(d.get("content", "")) for d in obj.get("description", [])]


def kwname(kid):
    return KWN.get(kid, kid.replace("kw_hb470028_", "").replace("kw_", "").upper())


def dice(n):
    return "\u2014" if n is None else (f"+{n} DICE" if n >= 0 else f"\u2212{abs(n)} DICE")


def movestr(m):
    return f"{m['movement']}\"/" + ("Flying" if m.get("movetype") == 1 else "Infantry")


def statline(m):
    s = m["stats"]
    rng = "\u2014" if s["ranged"] == 0 and not has_ranged(m["id"]) else dice(s["ranged"])
    arm = s["armour"] if s["armour"] else 0
    arm = f"\u2212{abs(arm)}" if arm < 0 else str(arm)
    return (f"| {movestr(s)} | {rng} | {dice(s['melee'])} | {arm} | {s['base'][0]}mm |")


def has_ranged(mid):
    """a model has a ranged characteristic if it can carry or is given ranged kit"""
    for r in B.get("modelequipmentrelationship", {}).values():
        if mid in r.get("model_id", []):
            for e in r.get("mandatory_equipment", []):
                if B.get("equipment", {}).get(e, {}).get("category") == "ranged":
                    return True
    m = B["model"][mid]
    restr = m.get("contextdata") or {}
    removed = (restr.get("model_equipment_restriction") or {}).get("removed", []) \
        if isinstance(restr, dict) else []
    blocked = {x["category"] for x in removed}
    return "ranged" not in blocked and m["stats"]["ranged"] != 0


def regen(m):
    c = m.get("contextdata")
    if isinstance(c, dict) and "regenerate_mod" in c:
        return c["regenerate_mod"]["value"]
    return None


def kwline(m):
    ks = [kwname(k) for k in m["keywords"]]
    r = regen(m)
    if r:
        ks.append(f"REGENERATE ({r})")
    return ", ".join(ks)


def eqcost(eid):
    for r in B["factionequipmentrelationship"].values():
        if r["equipment_id"] == eid:
            return r
    return None


def restriction_note(rel):
    c = rel.get("contextdata")
    if not isinstance(c, dict):
        return ""
    perm = (c.get("faction_eq_restriction") or {}).get("permitted", [])
    out = []
    for p in perm:
        if p["res_type"] == "keyword":
            out.append(f"{kwname(p['value'])} only")
        else:
            nm = disp(B["model"].get(p["value"], {}).get("name", p["value"]))
            out.append(f"{nm} only")
    return ", ".join(out)


def rowlabel(rel):
    eq = B["equipment"].get(rel["equipment_id"])
    name = disp(eq["name"] if eq else rel["name"])
    mark = " [\u2022]" if rel["equipment_id"].startswith("eq_dc_") else ""
    bits = []
    note = restriction_note(rel)
    if note:
        bits.append(note)
    if rel.get("limit"):
        bits.append(f"Limit {rel['limit']}")
    tail = f" \u2014 {', '.join(bits)}" if bits else ""
    return f"{name}{mark}{tail}"


# ---------------------------------------------------------------- prose blocks
LORE = """# THE COURT OF THE DRAGON
### A Warband for Trench Crusade

---

## THE DAMNED OF WALLACHIA

In the year 1573, when Byzantium had fallen and the Infernal advance crept north, the Sacred Order of the Dragon held the line in the hills of Wallachia. A million Heretics were impaled in those hills, and Heaven called it a miracle.

It was no miracle. It was a bargain.

The knights of the Order had gone to the Scholomance \u2014 the Devil's school hidden beneath the Carpathian peaks \u2014 and struck a pact for power enough to hold. Immortality. Blood-sorcery. The strength to drink the war itself. They took the loan meaning never to repay it: to turn Hell's own gift against Hell's own servants, and to keep the borrowed eternity for themselves.

Heaven named them apostates and shut its gates. Hell, whose every law is written in contracts and collateral, named them thieves \u2014 for in the theology of the Pit there is no sin worse than welshing on a debt. So the Court belongs to neither power. They are hunted by the angels they betrayed and the devils they cheated, and they answer to no master at all.

They answer only to the blood. For the power the Order stole was never truly theirs \u2014 they drank it, long ago, from three things older and hungrier that still sleep in the crypts beneath Castle Dracula. The Voivode rules the Court, deadliest of all his kind; yet even he is a child beside the Elders downstairs, from whose veins his own gift first came.

Now they march to the great war in greatcoats and grave-dust, a handful of immortal predators trailing a herd of the dominated and the bled. They are slow. They are few. And the longer the killing lasts, the stronger they become."""

BLOODLINES = """## THE BLOODLINES

The Court's power flows from three Elders sleeping in the crypts beneath Castle Dracula \u2014 the things the Voivode himself first drank from.

**Pledge.** Each **ELITE** vampire pledges to **one** Elder as its origin blood when it is recruited, or when it becomes ELITE during a campaign. This is per-model: a Warband may field a Mara Voivode beside a Cazimir Boyar. Origin blood is fixed and never changes.

**Elder Blood** \u2014 bought with ducats when the model pledges. A vampire may take **1** Elder Blood gift, from its pledged Elder only. In one-off games, the pledge and its Elder Blood gift are all the Bloodlines do.

**Patron.** In a campaign, each ELITE vampire's Patron is the Elder it pledged to.

**Bloodline Skill Tables** \u2014 campaign only. When a Court ELITE vampire makes an Advancement Roll, it picks two tables and rolls 2D6 on each as normal; its pledged Elder's Bloodline Skill Table is an additional table it may pick.

- **Patron Skill and Elder's Choice results:** choose any skill on its pledged Elder's table except the \u2605.
- **The Elder's Gift (\u2605).** From its 4th Advancement onward, when the vampire would make an Advancement Roll, it may instead learn its pledged Elder's \u2605 skill. Every Advancement counts, whichever tables it was rolled on. A vampire can only ever learn its own Elder's \u2605.
- **Foreign blood.** It may pick another Elder's table instead of its own. If it learns a skill from that table, it gains 1 Thirst Marker \u2014 power pulls the blood, and the blood takes its share.
- **Duplicates** follow the standard rule: a skill it already has becomes the next lowest skill it does not have, otherwise the next highest. Elder's Choice entries are skipped.

---

### MARA, THE RED FAMINE

*The eldest and hungriest. Her blood is appetite; it grows by killing and drinking, and it pays the whole Court back.*

**Elder Blood**

- **Glutton for Blood** *(25{DUC})* \u2014 its Feed ACTION grants 2 Sated instead of 1.

**Bloodline Skill Table**

| 2D6 | Skill | Effect |
|---|---|---|
| 2 | Elder's Choice | Choose any skill on this table except the \u2605. |
| 3\u20134 | Blood in the Water | Add 2" to its Movement when it takes a Charge ACTION against a model with 1 or more BLOOD MARKERS. |
| 5\u20136 | Sate the Kill | When this model takes an enemy Out of Action with a Melee Attack, it gains 1 Sated (no action, no roll). |
| 7 | Bloodscent | Its Feed ACTION may target a model within 2" instead of 1". |
| 8\u20139 | Shared Feast | Whenever this model gains Sated from a Feed ACTION or from Sate the Kill, one friendly VAMPIRE within 6" also gains 1 Sated. Once per Activation. |
| 10\u201311 | Bottomless | It can hold up to 8 Sated instead of 6. At 7\u20138 Sated it is Blood-Crazed. |
| 12 | Elder's Choice | Choose any skill on this table except the \u2605. |

\u2605 **The Red Famine** \u2014 while Ascended, its Melee Attacks gain +1 INJURY DICE against any model carrying 1 or more BLOOD MARKERS.

### NEGRU VOD\u0102, THE THRONE OF THORNS

*The Black Voivode who ruled these mountains first. His blood is rulership \u2014 it grows by holding the leash.*

**Elder Blood**

- **Crown of Dread** *(25{DUC})* \u2014 \u22121 DICE to all Success Rolls for enemy models within 6". With the bearer's FEAR, melee attacks against it suffer \u22122 in total. A model cannot suffer this penalty from more than one Crown of Dread.

**Bloodline Skill Table**

| 2D6 | Skill | Effect |
|---|---|---|
| 2 | Elder's Choice | Choose any skill on this table except the \u2605. |
| 3\u20134 | Withering Gaze | At the end of its Activation, choose 1 enemy model within 8" and in Line of Sight. That model adds \u22121 DICE to its next Success Roll. |
| 5\u20136 | Seat of Command | Gains the DOMINION keyword. |
| 7 | Voice of the Voivode | While this model is on the battlefield and not Down, add +1 DICE to your Warband's Morale Checks. |
| 8\u20139 | The Driven Hunt | Friendly Blood-Crazed models within 6" of this model add +1 DICE to their Melee Attacks. |
| 10\u201311 | Greater Dread | Enemy models within 3" of this model treat all their Success Rolls as Risky Success Rolls. This does not apply to Morale Checks. |
| 12 | Elder's Choice | Choose any skill on this table except the \u2605. |

\u2605 **The Throne of Thorns** \u2014 enemies treat the area within 6" of this model as Difficult terrain, and while this model is on the battlefield and not Down, your Warband ignores the Shaken rule.

### CAZIMIR, THE HUNDRED-GRAVED

*Buried a hundred times, risen from every grave. His blood is the curse that will not let the body rest. It grows by refusing to die.*

**Elder Blood**

- **Unhallowed Flesh** *(25{DUC})* \u2014 Injury Rolls against this model suffer \u22121 INJURY DICE, applied after all other modifiers; this can cancel The Betrayed Church bonus.

**Bloodline Skill Table**

| 2D6 | Skill | Effect |
|---|---|---|
| 2 | Elder's Choice | Choose any skill on this table except the \u2605. |
| 3\u20134 | Buried Deep | In the Trauma Step, make two D66 rolls on the Grave-Soil Table for this model and choose which result to use. |
| 5\u20136 | Knit the Wound | Its REGENERATE value rises by 1, to a maximum of REGENERATE (3). |
| 7 | Rise from the Mire | The first time it is taken Down each game, it immediately stands and may move 3". This does not trigger on a Grave-Law reform. |
| 8\u20139 | Unquiet Body | Gains TOUGH. A model that already has TOUGH re-rolls this result. |
| 10\u201311 | Grave-Chill | The first BLOOD MARKER that would be placed on this model each Turn is not placed. |
| 12 | Elder's Choice | Choose any skill on this table except the \u2605. |

\u2605 **The Hundred Graves** \u2014 the first time this model would be taken Out of Action each game, it is instead removed and reforms at a friendly board edge at the start of your next Turn with 2 Sated. This does not trigger if the wound was caused by a FIRE or BLESSED attack.""".replace("{DUC}", DUC)

# The campaign supplement (docs/Court-of-the-Dragon-Campaign.md) is generated
# too: its rules text is the codex's, so the two cannot disagree. Only the
# header and the design notes below are written for it alone.
CAMPAIGN_HEAD = """# THE COURT OF THE DRAGON
### Campaign Play — The Long Hunger

*Campaign v0.6 · Rules v{VER}. Everything a Court of the Dragon player needs for a Trench Crusade campaign: the Campaign Phase rules, the Grave-Soil Table, the Exploration rulings and the Bloodline Skill Tables. It has not yet been played through a full campaign; the rates flagged in the design notes are dials.*

---"""

DESIGN_NOTES = """## DESIGN NOTES

**Why the Court needs its own campaign layer.** Every other faction's campaign arc bends toward the grave — Battle Scars accumulate to Unfit for Duty at 3, and a bad roll on the Trauma Table kills outright. The Court opts out of mortality by design, so death cannot be its stake. Something else has to erode, and the only thing left is the self. The campaign question for a Court player is not *will my champion survive?* but *will he still be him?*

**Why the Grave-Soil Table mirrors the Trauma Table.** v0.5 gave a vampire 1 Thirst every time it was taken Out of Action, with no roll. That removed the most memorable moment of a Trench Crusade campaign. The Grave-Soil Table keeps the official D66, slot for slot, so anyone who knows the Trauma Table already knows this one: Thirst falls in the fifteen slots where other warbands take a Battle Scar, and most injuries keep their official effect under a new name. The injuries that took a limb or an eye are replaced, because a vampire regrows flesh; what it cannot regrow is a holy wound, the strigoi's curse, or the blood itself. Slot 11 is not death — the worst result takes the self instead.

**Why the Thirst rate is where it is.** About 0.5 Thirst per Out of Action, against 1.0 in v0.5. Each bad result now carries both an injury and a Thirst stage, where an official elite takes only the injury, and the Quench offsets that. If Court lords prove too durable in play, raise the Quench to 15 Vintage before touching the table.

**Why the Hunger Gives.** Thirst was a pure penalty, so Quenching was an errand. Starting a game with Sated per Thirst makes a lord at 1 Thirst a real choice: take the head start into Ascended, or spend the Vintage to stay safe. The Voivode is excluded because Master of the Hunger means Fraying never touches him.

**Why the Bloodlines became Skill Tables.** v0.5 replaced the standard Skill Tables with nine ladder rungs, so a lord who played most of a campaign bought nearly all of them and every Voivode ended the same. Now a vampire rolls like everyone else and its Elder is one more table to pick, the way a Patron is for other warbands. The standard tables stay open, the pledge decides what a lord can become, and the ★ arrives as the Elder's Gift from the 4th Advancement rather than as a lucky roll.

**Why the Embrace.** The herd's story was \"died, or didn't.\" Now the Bled that keeps surviving becomes a lord, which is the promise that keeps the herd marching. The Bled's three peasant weapons exist so that it can.

**Why Vintage still buys nothing else.** Ducats grow the Court; blood preserves it. Taking Loot as Vintage is a real sacrifice of roster growth. v0.13 is planned to give Vintage a second use — offering it to wake an Elder, which unlocks that Elder's Emissary as a Mercenary — so the choice becomes your lords' sanity against your Elder's waking.

**Dials, in the order I'd expect to change them:** the Quench cost (10 Vintage) and its once-per-Campaign-Phase cap; the 10:1 Loot conversion; the Elder's Gift at the 4th Advancement; the Hunger Gives cap of 2; the Embrace's 50{DUC}.

**Watch list:** The Elder Dreams (an early ★ from one Exploration find), Grace Drunk Down (one model ignores The Betrayed Church), Greater Dread alongside the Forest of the Impaled, and Consecrated Wound taking a REGENERATE (1) model to 0.""".replace("{DUC}", DUC)

WARBAND_CREATION = f"""## WARBAND CREATION

- A starting Warband has **700 ducats ({DUC})**.
- It must include exactly one **Voivode**, who is its Leader.
- It may include no more than **6 models with the ELITE keyword**.
- Each ELITE vampire pledges to one Elder Bloodline (Mara, Negru Vod\u0103, or Cazimir) when it is recruited, and may buy 1 Elder Blood gift from that Elder. A model that becomes an ELITE vampire during a campaign pledges, and may buy its gift, then.
- **Limited Potential:** the Shrike and the Leech cannot exceed 7 Experience Points, even if Promoted to ELITE.
- Mercenaries are hired with Glory ({GLR}) and follow **Neither Shepherd Nor Wolf**.
- Glory Items are purchased with Glory ({GLR}); see **Glory Items**.
- All other limits follow the standard rules of *Trench Crusade*."""

# ---------------------------------------------------------------- build
out = [LORE, "\n---\n"]

# --- special rules (core faction rules, in file order, minus the sectioned ones)
SECTIONED = {"rl_dragoncourt_longhunger", "rl_dragoncourt_gravesoil",
             "rl_dragoncourt_exploration", "rl_dragoncourt_gloryitems",
             "rl_dragoncourt_neithershepherd"}
out.append("## SPECIAL RULES\n")
out.append("These rules apply to every Court of the Dragon Warband.\n")
for rid in B["faction"]["fc_dragoncourt"]["rules"]:
    if rid in SECTIONED:
        continue
    r = B["factionrule"][rid]
    out.append(f"### {disp(r['name']).upper()}\n")
    for p in paras(r):
        out.append(p + "\n")

# --- new keywords
out.append("---\n")
out.append("## NEW KEYWORDS\n")
for kid in ORDER["keyword"]:
    k = B["keyword"][kid]
    tags = k.get("tags")
    if not (isinstance(tags, dict) and tags.get("type") == "tag"):
        continue
    out.append(f"**{disp(k['name'])}** \u2014 {text(k)}\n")

out.append("---\n")
out.append(BLOODLINES)
out.append("\n---\n")

# --- armoury
CATS = [("ranged", "Ranged Weapons"), ("melee", "Melee Weapons"),
        ("grenade", "Grenades & Indirect"), ("shield", "Shields"),
        ("armour", "Armour"), ("equipment", "Equipment")]
out.append("## ARMOURY\n")
out.append("Items marked [\u2022] are unique to the Court; their rules follow in "
           "**Court Battlekit**. Innate weapons are listed on their model's entry.\n")
INNATE = {"eq_dc_shrikeclaws", "eq_dc_deathshriek", "eq_dc_cullingknife"}
for cat, label in CATS:
    rows = [r for r in B["factionequipmentrelationship"].values()
            if r["costtype"] == 0 and r["equipment_id"] not in INNATE
            and B["equipment"].get(r["equipment_id"], {}).get("category") == cat]
    if not rows:
        continue
    rows.sort(key=lambda r: (r["cost"], rowlabel(r)))
    out.append(f"**{label}**\n")
    out.append("| Item | Cost |")
    out.append("|---|---|")
    for r in rows:
        out.append(f"| {rowlabel(r)} | {r['cost']}{DUC} |")
    out.append("")

# core equipment with no category in this file (imported ids) get their own table
misc = [r for r in B["factionequipmentrelationship"].values()
        if r["costtype"] == 0 and r["equipment_id"] not in INNATE
        and r["equipment_id"] not in B["equipment"]]
if misc:
    misc.sort(key=lambda r: (r["cost"], r["name"]))
    out.append("**From the Standard Armoury**\n")
    out.append("| Item | Cost |")
    out.append("|---|---|")
    for r in misc:
        out.append(f"| {rowlabel(r)} | {r['cost']}{DUC} |")
    out.append("")

# --- court battlekit
out.append("### Court Battlekit [\u2022]\n")
for eid in ORDER["equipment"]:
    eq = B["equipment"][eid]
    rel = eqcost(eid)
    if rel is None or rel["costtype"] == 1:
        continue
    if eid in INNATE:
        continue
    s = eq.get("stats") or {}
    bits = []
    if s.get("hands_melee"):
        bits.append(f"{s['hands_melee']}-Handed Melee")
    elif s.get("melee"):
        bits.append("Melee")
    if s.get("hands_ranged"):
        bits.append(f"{s['hands_ranged']}-Handed")
    if eq.get("distance"):
        bits.append(f"{eq['distance']}\"")
    cat = eq.get("category")
    if cat in ("shield", "armour", "equipment", "grenade") and not bits:
        bits.append(cat.capitalize())
    kws = [kwname(k) for k in eq.get("keywords", []) if not k.startswith("kw_hb")]
    head = " \u00b7 ".join(bits + kws) if (bits or kws) else cat.capitalize()
    out.append(f"**{disp(eq['name'])}** \u00b7 *{head}*  ")
    out.append(text(eq) + "\n")

out.append("---\n")

# --- warband entries
def entry_block(mid, rel):
    m = B["model"][mid]
    cost = f"{rel['cost']}{DUC}" if rel["cost_type"] == 0 else f"{rel['cost']}{GLR}"
    mx = rel["warband_maximum"]
    limit = "0\u20131 per Warband" if mx == 1 else \
        (f"0\u2013{mx} per Warband" if mx and mx > 0 else None)
    if rel["warband_minimum"] == 1 and mx == 1:
        limit = "1 per Warband"
    lines = [f"### {disp(m['name']).upper()} \u2014 {cost}\n"]
    lore = polish(" ".join(d.get("content", "") for d in m.get("lore", [])))
    intro = " ".join(x for x in [limit + "." if limit else "", lore] if x).strip()
    if intro:
        lines.append(f"*{intro}*\n")
    lines.append("| Movement | Ranged | Melee | Armour | Base |")
    lines.append("|---|---|---|---|---|")
    lines.append(statline(m) + "\n")
    desc = text(m)
    if desc:
        lines.append(f"**Battlekit:** {desc}  ")
    lines.append(f"**Keywords:** {kwline(m)}\n")
    for aid in m["abilities"]:
        a = B["ability"].get(aid)
        if not a:
            continue
        ps = paras(a)
        lines.append(f"**{disp(a['name'])}:** {ps[0]}\n")
        for extra in ps[1:]:
            lines.append(f"- {extra}\n")
    # orders / upgrades available to this model
    ups = [(u, r) for r in B.get("modelupgraderelationship", {}).values()
           if mid in r["model_id_set"]
           for u in [B["upgrade"][r["upgrade_id"]]]
           if not (isinstance(u.get("tags"), dict)
                   and u["tags"].get("special_category") == "bloodline")
           # campaign model swaps (The Embrace) are campaign rules, not Orders
           and not (isinstance(u.get("contextdata"), dict)
                    and "replace_model" in u["contextdata"])]
    if ups:
        lines.append("**Orders** \u2014 chosen when recruited.\n")
        for u, r in sorted(ups, key=lambda x: x[1]["cost"]):
            lines.append(f"- **{disp(u['name'])}** *({r['cost']}{DUC})* \u2014 {text(u)}\n")
    return "\n".join(lines)


ELITE = [mid for mid in ORDER["model"] if "kw_elite" in B["model"][mid]["keywords"]]
# only the faction's own rows: rows with no faction_id exist for the app's
# Exploration results (the Survivor's Bled) and are not roster entries
FMR = [r for r in B["factionmodelrelationship"].values()
       if "fc_dragoncourt" in r.get("faction_id", [])]
MERCS = [r["model_id"] for r in FMR if r["mercenary"]]
TROOPS = [mid for mid in ORDER["model"] if mid not in ELITE and mid not in MERCS]
RELBY = {r["model_id"]: r for r in FMR}

out.append("## ELITE WARBAND ENTRIES\n")
for mid in ELITE:
    out.append(entry_block(mid, RELBY[mid]))
out.append("---\n")
out.append("## TROOPS WARBAND ENTRIES\n")
for mid in TROOPS:
    out.append(entry_block(mid, RELBY[mid]))
out.append("---\n")

# --- mercenaries
out.append("## MERCENARIES\n")
r = B["factionrule"]["rl_dragoncourt_neithershepherd"]
out.append(f"**{r['name']}.** {text(r)}\n")
for mid in MERCS:
    out.append(entry_block(mid, RELBY[mid]))
out.append("---\n")

# --- glory items
out.append("## GLORY ITEMS\n")
gr = B["factionrule"]["rl_dragoncourt_gloryitems"]
out.append(text(gr) + "\n")
glory = [r for r in B["factionequipmentrelationship"].values() if r["costtype"] == 1]
glory.sort(key=lambda r: (r["cost"], r["name"]))
out.append("| Item | Stipulation | Cost |")
out.append("|---|---|---|")
for r in glory:
    bits = []
    note = restriction_note(r)
    if note:
        bits.append(note)
    if r.get("limit"):
        bits.append(f"Limit {r['limit']}")
    eq = B["equipment"].get(r["equipment_id"])
    nm = disp(eq["name"] if eq else r["name"])
    out.append(f"| {nm} | {', '.join(bits) or '\u2014'} | {r['cost']}{GLR} |")
out.append("")
out.append("### Glory Item Cartulary [\u2022]\n")
for r in glory:
    eq = B["equipment"].get(r["equipment_id"])
    if not eq:
        continue
    body = re.sub(r"^GLORY ITEM\.\s*", "", text(eq))
    body = re.sub(r"^(VAMPIRE only|ELITE only|DOMINION only|Consumable|Limit \d+)"
                  r"(, [^.]*)?\.\s*", "", body)
    out.append(f"**{disp(eq['name'])}**  ")
    out.append(body + "\n")

out.append("---\n")
out.append(WARBAND_CREATION)
out.append("\n---\n")

# --- campaign
lh = B["factionrule"]["rl_dragoncourt_longhunger"]
campaign = ["## CAMPAIGN PLAY \u2014 THE LONG HUNGER\n"]
for p in paras(lh):
    name, sep, rest = p.partition(": ")
    # "Name: rule text" paragraphs get a bold run-in head, as elsewhere
    if sep and len(name) <= 24 and name[:1].isupper():
        campaign.append(f"**{name}.** {rest[:1].upper()}{rest[1:]}\n")
    else:
        campaign.append(p + "\n")


def raw_paras(rid):
    return [d.get("content", "") for d in B["factionrule"][rid]["description"]]


def grave_soil_rows():
    """'<D66> - <Result>: <effect> Thirst: <n>.' -> (intro, [(d66, name, effect,
    thirst, has_own_rules)])"""
    intro, *rows = raw_paras("rl_dragoncourt_gravesoil")
    own = set(re.findall(r"\b(\d{2})\b", intro.split(";")[0]))
    out = []
    for row in rows:
        m = re.match(r"^(\d{2}(?:-\d{2})?) - (.+?): (.*) Thirst: (.+?)\.$", row)
        if not m:
            sys.exit(f"Grave-Soil row not in the expected format: {row!r}")
        d, name, eff, th = m.groups()
        eff = re.sub(r"(?<![\w])-(\d)", "\u2212\\1", polish(eff))  # -1 DICE -> \u22121
        th = (th[:1].upper() + th[1:]).replace("-", chr(8722))
        out.append((d.replace("-", chr(8211)), name, eff, th, d in own))
    return intro, out


def exploration_rows():
    """'<Table> <roll> - <Location>: <ruling>' -> (intro, [(table, roll, loc, rule)])"""
    intro, *rows = raw_paras("rl_dragoncourt_exploration")
    out = []
    for row in rows:
        m = re.match(r"^(Common|Rare|Legendary) (\d+) - (.+?): (.*)$", row)
        if not m:
            sys.exit(f"Exploration row not in the expected format: {row!r}")
        t, roll, loc, rule = m.groups()
        out.append((t, roll, disp(loc), polish(rule)))
    return intro, out


def grave_soil_table():
    """Campaign: The Grave-Soil Table, one JSON paragraph per row:
    '<D66> - <Result>: <effect> Thirst: <n>.'"""
    r = B["factionrule"]["rl_dragoncourt_gravesoil"]
    intro, rows = grave_soil_rows()
    out = [f"### {disp(r['name'])}\n", polish(intro) + "\n",
           "| D66 | Result | Effect | Thirst |", "|---|---|---|---|"]
    for d, name, eff, th, own in rows:
        name = f"**{name}**" if own else name
        out.append(f"| {d} | {name} | {eff} | {th} |")
    return "\n".join(out)


def exploration_table():
    """Campaign: Exploration Rulings, one JSON paragraph per row:
    '<Table> <roll> - <Location>: <ruling>'"""
    r = B["factionrule"]["rl_dragoncourt_exploration"]
    intro, rows = exploration_rows()
    out = [f"### {disp(r['name'])}\n", polish(intro) + "\n",
           "| Table \u00b7 Roll | Location | Court of the Dragon |", "|---|---|---|"]
    for t, roll, loc, rule in rows:
        out.append(f"| {t} \u00b7 {roll} | {loc} | {rule} |")
    return "\n".join(out)


campaign.append(grave_soil_table() + "\n")
campaign.append(exploration_table() + "\n")
out += campaign


def tidy(s):
    return re.sub(r"\n{3,}", "\n\n", s)


md = tidy("\n".join(out))
open(OUT, "w", encoding="utf-8", newline="\n").write(md + "\n")
print("wrote", OUT, "|", len(md.split("\n")), "lines")
print("  elite:", len(ELITE), "troops:", len(TROOPS), "mercs:", len(MERCS),
      "glory:", len(glory))

# --- the campaign supplement: same rules text as the codex, plus the Bloodline
# tables and the design notes, so whoever runs a campaign has one document
ver = re.search(r"Rules v([0-9.]+[0-9])", " ".join(
    d["content"] for d in doc["description"]))
CAMPAIGN_OUT = os.path.join(ROOT, "docs", "Court-of-the-Dragon-Campaign.md")
supp = [CAMPAIGN_HEAD.replace("{VER}", ver.group(1) if ver else "?"),
        "\n".join(campaign), "---\n", BLOODLINES, "\n---\n", DESIGN_NOTES]
supp = tidy("\n".join(supp))
open(CAMPAIGN_OUT, "w", encoding="utf-8", newline="\n").write(supp + "\n")
print("wrote", CAMPAIGN_OUT, "|", len(supp.split("\n")), "lines")


# ================================================================ site export
# dist/site/court-of-the-dragon.json: the same rules, structured for the Well
# Done Minis website (src/content/homebrew in that repo). Everything here is
# derived from the JSON, the prose constants above, or docs/CHANGELOG.md, so
# the site cannot drift from the codex. The site keeps only its own lore,
# images and page copy.
SITE_OUT = os.path.join(ROOT, "dist", "site", "court-of-the-dragon.json")


def plain(t):
    """markdown inline -> plain text for the site"""
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", t)
    t = t.replace("`", "")
    return t.strip()


def slug(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", plain(t)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def limit_label(rel):
    mx = rel["warband_maximum"]
    if rel["warband_minimum"] == 1 and mx == 1:
        return "1 per Warband"
    if mx == 1:
        return "0–1 per Warband"
    return f"0–{mx} per Warband" if mx and mx > 0 else ""


def stat_dict(m):
    cells = [c.strip() for c in statline(m).strip("|").split("|")]
    return dict(zip(["movement", "ranged", "melee", "armour", "base"], cells))


def site_unit(mid, rel, tier):
    m = B["model"][mid]
    unit = {
        "id": slug(disp(m["name"]).replace("The ", "", 1)),
        "name": disp(m["name"]),
        "cost": f"{rel['cost']}{DUC if rel['cost_type'] == 0 else GLR}",
        "limit": limit_label(rel),
        "flavor": polish(" ".join(d.get("content", "") for d in m.get("lore", []))),
        "stats": stat_dict(m),
        "battlekit": text(m) or None,
        "abilities": [],
        "keywords": kwline(m).split(", "),
        "tier": tier,
    }
    for aid in m["abilities"]:
        a = B["ability"].get(aid)
        if a:
            ps = paras(a)
            ab = {"name": disp(a["name"]), "text": ps[0]}
            if ps[1:]:
                ab["bullets"] = ps[1:]
            unit["abilities"].append(ab)
    ups = [(u, r) for r in B.get("modelupgraderelationship", {}).values()
           if mid in r["model_id_set"]
           for u in [B["upgrade"][r["upgrade_id"]]]
           if not (isinstance(u.get("tags"), dict)
                   and u["tags"].get("special_category") == "bloodline")
           and not (isinstance(u.get("contextdata"), dict)
                    and "replace_model" in u["contextdata"])]
    if ups:
        unit["orders"] = {"label": "Orders — chosen when recruited", "options": [
            {"name": disp(u["name"]), "cost": f"+{r['cost']}{DUC}", "text": text(u)}
            for u, r in sorted(ups, key=lambda x: x[1]["cost"])]}
    return unit


def site_bloodlines():
    """Parse the BLOODLINES prose constant (fixed format, written above)."""
    intro_md, _, elders_md = BLOODLINES.partition("\n---\n")
    intro = {"paragraphs": [], "bullets": []}
    for line in intro_md.split("\n")[1:]:
        if line.startswith("- "):
            intro["bullets"].append(plain(line[2:]))
        elif line.strip():
            intro["paragraphs"].append(plain(line))
    names = {"MARA": ("mara", "Mara, the Red Famine"),
             "NEGRU": ("negru", "Negru Vodă, the Throne of Thorns"),
             "CAZIMIR": ("cazimir", "Cazimir, the Hundred-Graved")}
    elders = []
    for block in elders_md.split("\n### ")[1:]:
        head, *lines = block.split("\n")
        bid, name = names[head.split(",")[0].split()[0]]
        e = {"id": bid, "name": name, "flavor": "", "gifts": [], "table": [], "gift": None}
        for line in lines:
            if line.startswith("*") and line.endswith("*") and not line.startswith("**"):
                e["flavor"] = line.strip("*")
            elif line.startswith("- **"):
                mm = re.match(r"- \*\*(.+?)\*\* \*\((\d+)" + DUC + r"\)\* — (.*)", line)
                if not mm:
                    sys.exit(f"Elder Blood line not in the expected format: {line!r}")
                e["gifts"].append({"name": mm[1], "cost": int(mm[2]), "text": mm[3]})
            elif line.startswith("| ") and not line.startswith("| 2D6"):
                roll, skill, effect = [c.strip() for c in line.strip("|").split("|")]
                e["table"].append({"roll": roll, "name": skill, "text": effect})
            elif line.startswith("★ **"):
                mm = re.match(r"★ \*\*(.+?)\*\* — (.*)", line)
                e["gift"] = {"name": mm[1], "text": mm[2]}
        if not (e["gifts"] and len(e["table"]) == 7 and e["gift"]):
            sys.exit(f"Bloodline block for {name} did not parse cleanly")
        elders.append(e)
    return intro, elders


def site_changelog():
    """docs/CHANGELOG.md -> [{version, title, summary, groups:[{label, items}]}]"""
    src = open(os.path.join(ROOT, "docs", "CHANGELOG.md"), encoding="utf-8").read()
    entries = []
    for sec in src.split("\n## ")[1:]:
        head, *body = sec.split("\n")
        version, _, title = head.partition(" — ")
        entry = {"version": version.strip(), "title": title.strip(), "summary": "",
                 "changes": [], "groups": []}
        cur = None
        summary = []
        for line in body:
            line = line.rstrip()
            if not line or line == "---" or re.match(r"^\|[-| ]+\|$", line):
                continue
            if line.startswith("### "):
                cur = {"label": plain(line[4:]), "items": []}
                entry["groups"].append(cur)
            elif line.startswith("|"):
                cells = [plain(c) for c in line.strip("|").split("|")]
                if cur is not None and cells[0].lower() not in ("item", "change", "table · roll"):
                    cur["items"].append(f"{cells[0]}: " + " → ".join(cells[1:]))
            elif cur is None and line.startswith("- "):
                entry["changes"].append(plain(line[2:]))
            elif cur is None:
                summary.append(plain(line))
            else:
                cur["items"].append(plain(line[2:] if line.startswith("- ") else line))
        entry["summary"] = " ".join(summary)
        for k in ("changes", "groups"):
            if not entry[k]:
                del entry[k]
        entries.append(entry)
    return entries


def site_export():
    sp = []
    for rid in B["faction"]["fc_dragoncourt"]["rules"]:
        if rid in SECTIONED:
            continue
        r = B["factionrule"][rid]
        sp.append({"id": slug(r["name"]), "title": disp(r["name"]), "paragraphs": paras(r)})
    kws = [{"keyword": disp(k["name"]), "tag": "Tag", "description": text(k)}
           for k in (B["keyword"][i] for i in ORDER["keyword"])
           if isinstance(k.get("tags"), dict) and k["tags"].get("type") == "tag"]

    tables = []
    for cat, label in CATS:
        rows = [r for r in B["factionequipmentrelationship"].values()
                if r["costtype"] == 0 and r["equipment_id"] not in INNATE
                and B["equipment"].get(r["equipment_id"], {}).get("category") == cat]
        if rows:
            rows.sort(key=lambda r: (r["cost"], rowlabel(r)))
            tables.append({"title": label, "items": [site_item(r) for r in rows]})
    if misc:
        tables.append({"title": "From the Standard Armoury", "items": [site_item(r) for r in misc]})

    kit = []
    for eid in ORDER["equipment"]:
        eq = B["equipment"][eid]
        rel = eqcost(eid)
        if rel is None or rel["costtype"] == 1 or eid in INNATE:
            continue
        kit.append({"name": disp(eq["name"]), "stats": kit_head(eq), "text": text(eq)})

    gl = []
    for r in glory:
        eq = B["equipment"].get(r["equipment_id"])
        bits = [b for b in [restriction_note(r), f"Limit {r['limit']}" if r.get("limit") else ""] if b]
        body = ""
        if eq:
            body = re.sub(r"^GLORY ITEM\.\s*", "", text(eq))
            body = re.sub(r"^(VAMPIRE only|ELITE only|DOMINION only|Consumable|Limit \d+)"
                          r"(, [^.]*)?\.\s*", "", body)
        gl.append({"name": disp(eq["name"] if eq else r["name"]),
                   "stipulation": ", ".join(bits), "cost": f"{r['cost']}{GLR}", "text": body})

    lh_intro, *lh_rest = paras(lh)
    rules = []
    for p in lh_rest:
        name, sep, rest = p.partition(": ")
        if sep and len(name) <= 24 and name[:1].isupper():
            rules.append({"id": slug(name), "title": name,
                          "paragraphs": [rest[:1].upper() + rest[1:]]})
        elif rules:
            rules[-1]["paragraphs"].append(p)
    gs_intro, gs_rows = grave_soil_rows()
    ex_intro, ex_rows = exploration_rows()
    bl_intro, elders = site_bloodlines()
    nsw = B["factionrule"]["rl_dragoncourt_neithershepherd"]

    return {
        "rulesVersion": ver.group(1) if ver else "?",
        "generatedFrom": "BeefyT/The-Court-of-the-Dragon — tools/gen_codex.py",
        "specialRules": sp,
        "newKeywords": kws,
        "bloodlines": {"intro": bl_intro, "elders": elders},
        "armoury": {
            "note": "Items marked ❖ are unique to the Court; their rules follow in Court Battlekit.",
            "restrictions": text(B["factionrule"]["rl_dragoncourt_armoury"]),
            "tables": tables, "battleKit": kit},
        "units": [site_unit(m, RELBY[m], "elite") for m in ELITE]
               + [site_unit(m, RELBY[m], "troops") for m in TROOPS],
        "mercenaries": {"rule": {"title": nsw["name"], "text": text(nsw)},
                        "units": [site_unit(m, RELBY[m], "mercenary") for m in MERCS]},
        "gloryItems": {"rule": text(gr), "items": gl},
        "warbandCreation": [plain(l[2:]).replace("Negru Vodă", "Negru Vodă")
                            for l in WARBAND_CREATION.split("\n") if l.startswith("- ")],
        "campaign": {
            "title": "The Long Hunger", "intro": lh_intro, "rules": rules,
            "graveSoil": {"title": "The Grave-Soil Table", "intro": polish(gs_intro),
                          "rows": [{"roll": d, "name": n, "effect": e, "thirst": t, "ownRule": o}
                                   for d, n, e, t, o in gs_rows]},
            "exploration": {"title": "Exploration Rulings", "intro": polish(ex_intro),
                            "rows": [{"table": t, "roll": ro, "location": lo, "ruling": ru}
                                     for t, ro, lo, ru in ex_rows]}},
        "changelog": site_changelog(),
    }


def site_item(rel):
    eq = B["equipment"].get(rel["equipment_id"])
    bits = [b for b in [restriction_note(rel), f"Limit {rel['limit']}" if rel.get("limit") else ""] if b]
    return {"name": disp(eq["name"] if eq else rel["name"]), "notes": ", ".join(bits),
            "cost": f"{rel['cost']}{DUC}", "unique": rel["equipment_id"].startswith("eq_dc_")}


def kit_head(eq):
    s = eq.get("stats") or {}
    bits = []
    if s.get("hands_melee"):
        bits.append(f"{s['hands_melee']}-Handed Melee")
    elif s.get("melee"):
        bits.append("Melee")
    if s.get("hands_ranged"):
        bits.append(f"{s['hands_ranged']}-Handed")
    if eq.get("distance"):
        bits.append(f"{eq['distance']}\"")
    cat = eq.get("category")
    if cat in ("shield", "armour", "equipment", "grenade") and not bits:
        bits.append(cat.capitalize())
    kws = [kwname(k) for k in eq.get("keywords", []) if not k.startswith("kw_hb")]
    return " · ".join(bits + kws) if (bits or kws) else (cat or "").capitalize()


os.makedirs(os.path.dirname(SITE_OUT), exist_ok=True)
site = site_export()
json.dump(site, open(SITE_OUT, "w", encoding="utf-8", newline="\n"),
          indent=1, ensure_ascii=False)
open(SITE_OUT, "a", encoding="utf-8", newline="\n").write("\n")
print("wrote", SITE_OUT, "|", len(site["units"]), "units,",
      len(site["mercenaries"]["units"]), "mercs,", len(site["gloryItems"]["items"]),
      "glory items,", len(site["changelog"]), "changelog entries")
