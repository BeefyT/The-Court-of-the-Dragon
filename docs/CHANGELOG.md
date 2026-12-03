# THE COURT OF THE DRAGON
### Changelog

*Version history prior to v0.10 was not preserved as a document. The v0.6–v0.8.1 rules changes survive in the Trench Companion JSON, which is now the authoritative artifact.*

---

## v0.12.2 — Fifth Playtest

From a tester's game (Vein-Wife, Priculici, and a Voivode lost in one round). The game stacked the Court's worst case: a Blessed opponent, a scenario that switched off healing inside the ichor pools, and very hot dice. Changes are limited to what the game showed independently of that.

### Fixed

- **The Vein-Wife** played at Armour −2: her profile had −1 and her fixed Standard Armour added another −1. Her profile Armour is now 0, so she sits at −1 as intended.

### Changed

- **The Solomonar is retired.** His **Rain-Book** is now a Court Glory Item (**3☼, HELD, Limit 1**), with the same Hail and Mountain Fog effects on a Risky ACTION. A Blood-Crazed carrier cannot take the ACTION. Court Mercenaries are now three: the Vein-Wife, the Călușar and the Priculici.
- **Offer the Vein** no longer takes a Success Roll. Drinking from your own Bled simply happens: place the BLOOD MARKER, gain the Sated, then make the Injury Roll against the Bled. Feeding on any other model is still a Risky ACTION, and the Feed rule now says so.

### Feedback recorded, not acted on

- **Voivode:** −1 DICE to Melee, or Movement 6" (Ascended 8"). Not changed: he has been nerfed twice already, and one game where he died in a round is not evidence he is overtuned. If a nerf is ever needed, take the Movement option.
- **An enemy that would place BLOOD MARKERS may remove SATED MARKERS instead.** Rejected: it lets the opponent spend the faction's own fuel, the failure that sank the Order of St. Lazarus's infection markers, and it erases the line between Blood Markers (weakness) and Sated (strength).
- **The Betrayed Church as +1 DICE to hit instead of +1 INJURY DICE.** Held: the Faithful matchup is meant to be the hardest, and Unhallowed Flesh (which cancels this exact bonus) and the Draconist Collar are its answers. Revisit with Unhallowed Flesh if more Faithful games end in wipes.

### Tooling

- `gen_codex.py` now also writes `dist/site/court-of-the-dragon.json`, the rules structured for the Well Done Minis website, so the site is generated from the same source as the codex and the app.
- Fixed the rules version string, which read v0.12.2.2 after the v0.12.2 patch was run twice; the patch now sets the version instead of replacing text.

`tools/patch_v0122.py` applies the changes.

---

## v0.12.1 — Campaign Rules in Trench Companion

No rules change. The v0.12 campaign rules now use Trench Companion's own campaign data, so they appear in the app's campaign section instead of only as faction-rule text.

- **Bloodline Skill Tables:** three app skill tables (Mara, Negru Vodă, Cazimir), rollable by any vampire like the standard tables, with Elder's Choice on 2 and 12. Each Skill notes its 2D6 band and the 1 Thirst cost for a vampire pledged to another Elder; the three Elder's Gifts are listed but carry no roll. The app cannot limit a skill table to one faction, so the tables are named "(Court of the Dragon)". Seat of Command and Unquiet Body add their keywords in the app.
- **Patrons:** Mara, Negru Vodă and Cazimir are app Patrons for the Court of the Dragon. Each offers one Patron Skill, Blood of the Elder, which points to its Bloodline Skill Table, so the table is not listed twice.
- **Exploration:** Court-only options on Moonshine Stash, Survivor (a free Bled, or Drain Them), Sniper's Lair (Vein-Seeker Rifle), Esoteric Library (Study, The Scholomance Hand) and Skull of a Saint (Screaming Skull, Ground into the Grave-Soil), and A Sealed Crypt on Legendary 28, a roll the official table leaves empty. Like the official faction options, they are listed for every Warband and the app refuses them at the point of choosing for any faction but the Court.
- **Rule text in the app, not app mechanics:** the Grave-Soil Table (the app's injury table is shared by every faction), Thirst, Vintage and the Quench, and the Court rulings for Ransacked Alchemist Workshop, Abandoned Resurrection Machines, Hidden Passages, Treasure of the Holies, Patron's Visit and Sample of Holy DNA, whose app entries take no options.
- **The Embrace in the app:** four Bled upgrades, *The Embrace: Feeder / Anchor / Huntsman / Butcher (campaign, Promoted Bled only)*, at 50👑 plus that Order's cost, each swapping the Bled for a Boyar using the same mechanism as the official Martyr Penitent resurrection. The app fixes a swapped model's price, so the Order's cost is folded into the Embrace; Knight-Captain or an Elder Blood gift bought after the swap must be paid from the Strongbox by hand. The app can't check that the Bled was Promoted or that the game is a campaign; the upgrade text says so.
- **Bled fixes:** the Bled could take no melee weapon in the app; it now has an explicit Knife / Trench Club / Polearm list. It was also flagged as unable to be Promoted, which would have blocked the Embrace.
- **The Grave-Soil Table and the Exploration rulings** are now faction rules in the JSON (*Campaign: The Grave-Soil Table*, *Campaign: Exploration Rulings*), so the app shows them in full. The codex and Campaign PDF build their tables from these rules instead of from a copy in the generator.
- `tools/patch_app_campaign.py` applies the changes.

---

## v0.12 — The Long Hunger, Campaign v0.6

A full pass on campaign play, prompted by a player asking to run the Court over several games. Compared against the official campaign rules, v0.5 had rules holes, a nine-skill advancement ceiling, and a Trauma Step with no roll in it. Nothing in this release changes a one-off game except the Bled's Battlekit.

### Changed — Advancement: the Bloodlines become Skill Tables

- **The Elders are Patrons.** Each ELITE vampire's Patron is the Elder it pledged to; the Warband's Patron (for Patron's Visit) is the Voivode's Elder. Non-vampire ELITE re-roll Patron Skill results.
- **Court ELITE vampires roll on the standard Skill Tables again**, and their pledged Elder's **Bloodline Skill Table** is an additional table they may pick. The tables are 2D6 with banded results: five skills per Elder, Elder's Choice on 2 and 12. This replaces *choose, don't roll* and the three-rung ladders.
- **The Elder's Gift.** The ★ is no longer a roll result: from its 4th Advancement onward, a vampire may learn its own Elder's ★ instead of rolling.
- **Foreign blood.** A vampire may roll another Elder's table; learning a skill from it costs 1 Thirst Marker.
- **Skills.** All nine former rungs are kept. Shared Feast and The Driven Hunt no longer need another rung first. Knit the Wound caps at REGENERATE (3). Returning from the pre-v0.7 lists: Bloodscent, Voice of the Voivode, Withering Gaze, Greater Dread, Unquiet Body, Grave-Chill. New: Blood in the Water, Bottomless (the Sated-cap half of the old Red Famine), Buried Deep.
- **Elder Blood** may now be bought whenever a model pledges, not only at Warband creation, so Promoted and Embraced models can take it.

### Changed — Trauma: the Grave-Soil Table

- ELITE vampires roll **D66 on the Grave-Soil Table**, which mirrors the official Trauma Table slot for slot. Results 13–35 give 1 Thirst Marker where others take a Battle Scar. v0.5's automatic 1 Thirst per Out of Action is gone.
- New results: **Lost to the Hunger** (11, in place of Dead), **Staked** (12, a ransomable Captured), **Blood-Price** (32), **Fattened** (64). The injuries that took a limb or a body part are replaced with ones a vampire cannot regrow: **Consecrated Wound** (14), **The Counting** (26), **Sluggish Blood** (31), **Thin Blood** (34); Lost an Eye becomes **Sun-Blind**.
- Quenching removes Thirst but not its injury. 'Tis But a Scratch, War-Luck and Buried Deep interact with the table.
- **The Hunger Gives:** a vampire deploys with 1 Sated per Thirst Marker, to a maximum of 2 (not the Voivode).

### Added

- **The Embrace.** A Promoted Bled may be turned into a Boyar for 50👑 plus an Order. It keeps its Experience and begins with 1 Thirst.
- **Bled Battlekit:** one of Knife, Trench Club or Polearm.
- **Exploration rulings** for every faction-keyed Location, and seven Court options on the Legendary table, including a new Court-only result on 28, **A Sealed Crypt**.
- **Grave-Robbers:** a repeat Location yields 2 Vintage.
- **Hunted by Both Sides:** an enemy that takes a Court ELITE vampire Out of Action gains +1☼.
- **Promotions:** the Strix cannot be Promoted; a Promoted Shrike or Leech pledges when Promoted, and a Lost Promoted Shrike reverts to a standard Shrike.

### Tooling

- `docs/Court-of-the-Dragon-Campaign.md` is now **generated** by `gen_codex.py` from the same text as the codex's campaign section, so the two cannot disagree. CI commits it with the codex.
- The Grave-Soil and Exploration tables are prose constants in the generator, as the Bloodlines already were.
- `tools/patch_v012.py` applies the JSON changes.

### Planned for v0.13

- **Wake the Elders:** Vintage offered to an Elder until it Stirs, unlocking that Elder's **Emissary** as a Mercenary (Mara's Hunger-Hag, Negru Vodă's Thorn-Knight, Cazimir's Revenant). Until then, Laid Before the Elders (Legendary 16) gives 10 Vintage.
- The Throne of Thorns redesign is still held.

---

## v0.11 — Fourth Playtest: Glory Repricing & Rules Fixes

### Changed — Glory Items and Mercenaries repriced

A warband earns roughly 1–2☼ per game from Glorious Deeds (contested, first-come), plus lumpy Exploration windfalls that grow after game 5. One-off games get 6☼ in total. The v0.10 prices were set too high for both: the Solomonar and Priculici ate an entire one-off budget, and the Bucium and Forest could not be bought at all. Nothing now costs more than 6☼, so every item fits a one-off, while the late campaign's Exploration income (free items up to 9–10☼, shops up to 12☼) still makes the top tier a real save-up.

| Item | v0.10 | v0.11 |
|---|---|---|
| The Călușar | 5☼ | 2☼ |
| Nightglass Sight | 4☼ | 2☼ |
| Thirsting Rounds | 5☼ | 2☼ |
| The Solomonar | 6☼ | 3☼ |
| Draconist Collar | 5☼ | 3☼ |
| The Cup of Târgoviște | 4☼ | 3☼ |
| The Rookery | 4☼ | 3☼ |
| The Priculici | 6☼ | 4☼ |
| The Vesper Bell | 7☼ | 4☼ |
| The Bucium of the Pass | 8☼ | 5☼ |
| The Forest of the Impaled | 10☼ | 6☼ |

Unchanged: The Grey Brothers (1☼), Hailstone Phial (2☼), The Cask Cart (3☼), The Grave-Nail (3☼), The Vein-Wife (3☼).

- **Nightglass Sight** also gains +1 DICE to Ranged Attacks with the chosen weapon against targets carrying 1 or more BLOOD MARKERS. IGNORE LONG RANGE alone duplicated the Huntsman's Ascended effect; the new clause ties the sight to the Court's blood-marker engine (Bleeding Shot, Deathshriek, Censer of Grave-Soil).

### Changed — the Voivode

- **Crimson Surge** now costs **3 Sated** (was 2). He must be Ascended to afford it, and spending it can drop him out of Ascended by his next Activation.
- **Unhallowed Flesh** (Cazimir Elder Blood) is now **−1 INJURY DICE** on Injury Rolls against the bearer (was a −1 INJURY MODIFIER that stacked with worn armour). A Voivode in Reinforced Armour with Unhallowed Flesh could reach an effective −4, with REGENERATE (2), Knit the Flesh and the Pouch of Grave-Earth on top. As an INJURY DICE penalty it no longer stacks with armour, and by design it **can cancel The Betrayed Church's +1 INJURY DICE** — Cazimir's blood is the answer to Blessed attackers.

### Changed — Armoury

- **Grave-Damp Sprayer** gains **IGNORE ARMOUR**. Its −1 INJURY DICE remains the trade-off.

### Fixed

- **DOMINION** was missing from the keyword lines of the **Voivode**, the **Strigoi Witch** and the **Iele**, even though their rules (the Voivode's Leash radius, the Witch's Red Hour and the Iele's Maddening Dance) already referred to it.
- **Offer the Vein** clarified: once per Activation; the Injury Roll against the Bled happens only on a successful Feed; a failure ends the vampire's Activation as normal and the Bled is unharmed.

### Held

- **The Throne of Thorns** (Negru Vodă ★) was flagged in playtesting as having little impact. Held for a redesign pass; unchanged in v0.11.

---

## v0.10 — Glory Items, the Armoury Expansion & Reconciliation

### Fixed — the codex was four releases stale

The codex markdown was discovered to predate v0.6, having been rebuilt at some point from an older source. It was missing the entire v0.8 "Arms of the Old Country" armoury expansion and the v0.7 Bloodlines rewrite, and it contradicted the app on roughly ten data points — the Sanguine Reaver nerf, both Leash reductions, the Shrike's claws, Leech stats, Bled and Strix costs, and the Impaler's Stake price.

- **The codex is now generated from the JSON** by `gen_codex.py`. Armoury tables, Court Battlekit, all Warband Entries, Mercenaries, Glory Items, Special Rules and the campaign section are derived from the data, so the two artifacts cannot drift again. Only the opening lore and the Bloodlines ladders — neither of which the app schema can represent — are held as prose in the generator.
- Restored to the codex: the v0.8 armoury (Wheellock Culverin, The Arcan, Organ Gun, Bombard, Widow's Knives, Grave-Iron Halberd, Coffin-Lid Pavise, Grave-Soil Plate, Shroud of the Bled, A Copy of the Usages, Pouch of Grave-Earth) and the full v0.7 Bloodlines system — per-model pledge, one-pick Elder Blood, three three-rung ladders climbed bottom-up, choose-don't-roll advancement, and Limited Potential on the Shrike and the Leech.

### Added — Glory Items

Twelve entries in one open table, not gated by Elder. The pledge is the faction's customization axis; the ☼ table covers what bloodlines cannot reach — ranged, armour bypass, objective play, body count, and the campaign layer.

| Item | Stipulation | Cost |
|---|---|---|
| The Grey Brothers | Limit 1 | 1☼ |
| Hailstone Phial | Consumable, Limit 2 | 2☼ |
| The Cask Cart | Limit 1 | 3☼ |
| The Grave-Nail | Limit 2 | 3☼ |
| The Cup of Târgoviște | VAMPIRE only, Limit 1 | 4☼ |
| Nightglass Sight | VAMPIRE only, Limit 2 | 4☼ |
| The Rookery | Limit 1 | 4☼ |
| Draconist Collar | ELITE only, Limit 3 | 5☼ |
| Thirsting Rounds | VAMPIRE only, Limit 1 | 5☼ |
| The Vesper Bell | VAMPIRE only, Limit 1 | 7☼ |
| The Bucium of the Pass | DOMINION only, Limit 1 | 8☼ |
| The Forest of the Impaled | Limit 1 | 10☼ |

A Court Warband may also buy Glory Items available to any Warband, excepting the **Trench Dog** (replaced by The Grey Brothers) and the **Sniper Scope** (replaced by Nightglass Sight).

### Added — Armoury

| Item | Notes | Cost |
|---|---|---|
| Cârlig | 1-Handed Melee | 8👑 |
| Grave-Sickle | 1-Handed Melee | 10👑 |
| Herd-Bell | Reworked: *Driven Together* (was a Musical Instrument at 5👑) | 10👑 |
| Buzdugan | 1-Handed Melee, BLOCK, +1 INJURY MODIFIER | 14👑 |
| Censer of Grave-Soil | Equipment, Limit 2 | 20👑 |
| Yoke of the Herd | Equipment, Leech only | 20👑 |
| Grave-Damp Sprayer | 2-Handed, 8", FLAMETHROWER, GAS | 30👑 |
| Grave-Iron | Armour | 35👑 |

Three build axes now exist that did not before: blood-marker synergy (Censer → Cârlig → Grave-Sickle, feeding the Witch's spell costs), a REGENERATE axis (Grave-Iron), and a herd engine (Yoke + Herd-Bell + Sprayer, pulling against the Cask Cart's Vintage income).

### Added — Mercenaries

The Vein-Wife (3☼), the Călușar (5☼), the Solomonar (6☼) and the Priculici (6☼), governed by **Neither Shepherd Nor Wolf**: the Court is neither Faithful nor Fallen and may not hire the standard mercenaries. Each is 0-1.

### Added — Campaign Play

**The Long Hunger** (v0.5, provisional) replaces the Trauma Step. ELITE vampires never gain Battle Scars and instead accumulate permanent **Thirst Markers** — Fraying at 1, Slipping at 2, Lost at 3. Shrikes and Leeches enter **Torpor** rather than dying. **Vintage** (10👑 = 1, converted from Loot) quenches Thirst at 10 per marker, once per Campaign Phase. Full design commentary in `Court-of-the-Dragon-Campaign.md`.

### Fixed — two rules that existed only in prose

Both were in the old codex but had no representation in the app data, so the first generated codex dropped them. Now stated as faction rules in the JSON, which means they appear in both artifacts:

- **Blood-Crazed Behaviour** — a Blood-Crazed model may take no ACTION other than Move, Dash, Charge or Fight, and must Charge if able; The Leash determines which model. The Bucium of the Pass lifts this restriction, so it needed to exist as a rule for the Glory Item to mean anything.
- **Undead Fortitude** — a VAMPIRE relies on REGENERATE rather than medical treatment: no Medi-kit, no Treat ACTION. This matters more now that Medi-kit is in the armoury at 10👑 for the Vein-Wife's kit.

### Changed

- **Knit the Flesh** is now *X Sated: remove X BLOOD MARKERS, to a maximum of 2*, from 1 Sated for 2 markers. Playtest feedback was that regeneration plus blood-marker removal was too forgiving. Ascended sits at 3+ Sated, so a full heal usually drops the Voivode out of Ascended — the brake runs through the state ladder rather than a flat cap.
- **The Leech** may now take any Battlekit from the Court Armoury (was Melee Weapons and Equipment only).
- **CLEAVE values do not stack** — a model whose weapon would gain CLEAVE from more than one source uses the highest value. Without this, a Butcher Boyar carrying a Draconist Sabre read as CLEAVE 4, since both grant CLEAVE 2 on the same Ascended trigger.
- **Grave-Damp Sprayer** carries no IGNORE ARMOUR, unlike the official Flamethrower it is priced against. The Court pays for armour bypass through the Grave-Nail and the Vesper Bell; the Sprayer trades that keyword for GAS and the friendly-targeting clause.

### Cut or tabled

- **The Poterăș** (mortal bounty-hunter marksman) — cut, preserving the all-vampire ELITE identity. Whether the Court needs a dedicated ranged unit is now a playtest question.
- **The Vătaf** (herd overseer) — undecided, pending playtest.
- **The Tăblia** — cut on discovery that the Coffin-Lid Pavise already occupied the same slot.
- **Scholomance Seal** — cut. Would have let a vampire hold gifts from a second Elder outside its pledge.
- **Pens of the Bled** — superseded by the Cask Cart, which pays in Vintage and rewards drinking from the herd without killing it.
- **Vârcolac's Tooth** (weather version) — cut. Duplicated the Solomonar's *Rain-Book*.
- **The Eclipse-Tooth** (warband-wide Sated burst) — tabled. The eclipse concept is worth keeping; handing out Sated is not the mechanic for it.

### Considered and rejected

Recorded so they are not rediscovered: a **DOMINION-relay Strix** (a flying Leash would gut the faction's central tension), and **Seasoned Stakes** on the Forest of the Impaled (an unbreakable Impaler's Stake deletes the kill-or-keep decision the weapon is built on).

### Watch list

1. **Thirsting Rounds** — free Sated at no risk from across the table is a genuine change to an economy built on 1" Risky actions.
2. **Draconist Collar at Limit 3** — three collared lords convert the Faithful matchup from worst to best. Drop the Limit to 2 before touching the cost.
3. **The Forest of the Impaled** stacked with a Negru Vodă lord holding *The Throne of Thorns* — not unbalanced, potentially miserable to play against. Restrict the aura to the two pre-planted markers if so.
4. **Grave-Iron on a Shrike** — 105👑 for a REGENERATE (2), always-Blood-Crazed INFILTRATOR that enters from any board edge. The −1" movement barely touches something that charges every Turn.
5. **Censer of Grave-Soil** — a guaranteed BLOOD MARKER every Activation with no roll. If it becomes an auto-include across the roster, cut the Limit to 1.
6. **Coffin-Lid Pavise vs Grave-Iron vs Grave-Soil Plate** — three overlapping defensive options at 12/35/20👑. Grave-Soil Plate is arguably the best value of the three.

### Tooling

- `patch_court.py` — additive merge of v0.10 content into the app JSON. Matches by id, supersedes stale relationship rows, and leaves everything else byte-identical.
- `gen_codex.py` — generates the codex from the JSON.
- `mkpdf.py` — WeasyPrint renderer, rebuilt this session.
- **The JSON is the source of truth.** It is the only artifact carrying v0.6–v0.8.1 and must be kept outside the container.
