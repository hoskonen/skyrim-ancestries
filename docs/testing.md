# To Be Tested

Open in-game tests for our own patches and for mods that need a check, grouped
by place so several can be done in one trip. The `testing` skill maintains this
file. `tools/sync-mo2.ps1` copies the list to "To Be Tested" in the README.

- Tell Claude the result in plain words: "Ratway door works", "trapdoor is
  broken". Passed tests move to [diary.md](diary.md); failed ones stay here,
  marked as failed.
- Ask "what can I test in Riften?" to get the steps for one place.
- `Maybe tested`: the notes don't say. Confirm it or test it.
- `Waiting for`: do that first, or the test shows the old state.
- Mod-added FormIDs (like `46005FBD`) change with the load order. Claude checks
  them again when asked for the steps.

## Riften

### Ratway Vaults door

- Added: 2026-12-18
- Status: Open
- Mod: Navigator - Landscape and Water Fixes - Patch (reconnects the door to the navmesh)

1. [ ] With a follower: `coc RiftenRatway02`, then `player.moveto 000A3D84`.
2. [ ] Walk through the door and back.

Expected: the follower comes through both ways and doesn't stop at the door.

## Windhelm

### Palace of the Kings door

- Added: 2026-12-18
- Status: Open
- Mod: Navigator - Landscape and Water Fixes - Patch

1. [ ] With a follower: `player.moveto 000C0E2B`.
2. [ ] Walk through the door and back.

Expected: the follower comes through both ways.

### Yngol Barrow entrance

- Added: 2026-12-18
- Status: Open
- Mod: Navigator - Landscape and Water Fixes - Patch

1. [ ] With a follower: `player.moveto 0002E227`.
2. [ ] Enter the barrow and come back out.

Expected: the follower comes through both ways.

## Dawnstar

### The Last Bite shack terrain

- Added: 2026-12-18
- Status: Open
- Waiting for: Synthesis rerun (the current output removes the shack's terrain)
- Mod: The Last Bite - Fishing Quest Mod

1. [ ] Go to the shack: `cow Tamriel 6 27`.
2. [ ] Walk around the shack with a follower, then go in.

Expected: no floating or buried shack, no seams in the ground, and the follower
can reach the door.

## Winterhold

### College entry quest (First Lessons)

- Added: 2026-12-12
- Status: Open
- Mod: College of Winterhold - QE ICE AIO - Patch (merges three mods' changes to the quest)

1. [ ] On a save where the quest hasn't started, talk to Faralda at the bridge.
2. [ ] Do the entry test and follow the quest until Tolfdir's lesson ends.

Expected: Faralda casts her light and leads you over the bridge, the journal
updates at every step, and the next quest (Under Saarthal) starts as Quest
Expansion intends.

## Rorikstead

### Wagon camp faces

- Added: 2026-12-12
- Status: Maybe tested
- Mod: Rorikstead Wagons - FaceGen Path Fix

1. [ ] `coc Rorikstead`, then go to the wagon camp south-east of the village.
2. [ ] Look at the faces of the 6 camp NPCs.

Expected: no dark or grey faces.

## Whiterun

### Rervun starter home and Azzarian's safe

- Added: 2026-12-07
- Status: Maybe tested
- Mod: Rervun - Interesting NPCs - Patch

1. [ ] Build the house, then look inside and around the stone chimney.

Expected: no campfire inside the house. Azzarian's safe stands outside against
the chimney and can be opened.

### Grass LOD brightness

- Added: 2026-12-18
- Status: Open
- Waiting for: new `ComplexGrassBrightness` values and a DynDOLOD rerun
- Mod: DynDOLOD output

1. [ ] Stand where the dark screenshot was taken, looking towards Whiterun, by day.
2. [ ] Compare the far grass patches with the near grass.

Expected: the far patches have about the same brightness as the near grass, not
almost black.

## Solstheim

### Elynea and Milore sell disease medicines

- Added: 2026-12-18
- Status: Open
- Mod: Diseased Remastered - ARBR - Patch

1. [ ] If you visited their shops recently, wait 48 hours so they restock.
2. [ ] Milore (Raven Rock): `player.moveto 040182A2`, open her shop.
3. [ ] Elynea (Tel Mithryn): `player.moveto 040177DC`, open her shop.

Expected: both sell Diseased Remastered medicines and empty bottles. The stock
is random, so check again after another restock if something is missing.

## Anywhere

### Cyrodiil wolf skinning and carrying

- Added: 2026-12-19
- Status: Open
- Mod: Simple Hunting Overhaul - Wolves of Cyrodiil - Patch

1. [x] Outdoors: `player.placeatme FE06C803 3` (Cyrodiil wolves), then kill them.
2. [x] Take the pelt from the first one.
3. [x] Pick up the second one with its pelt still on it.
4. [ ] Drop it.
5. [ ] `player.placeatme FE06C80E` (alpha), kill it, take only the wolf meat, then try to pick it up.

Expected: the first corpse shows a skinned body and doesn't turn invisible. The
second is carried on the back as the normal wolf carcass, and drops as a vanilla
wolf. The alpha without its meat is "too damaged" to carry.

### Forsworn skinchanger transformation

- Added: 2026-12-19
- Status: Open
- Mod: Forsworn Skinchangers

1. [ ] Save first. Type `help EncForsworn03SkinchangerM1 4` to get the ID, then `player.placeatme <ID>`.
2. [ ] Let it attack and transform. Hide until it starts searching, then let it find you again.

Expected: it turns into a werewolf or werebear and still looks right after
finding you again. A leftover transformation skin is the script bug we know of.

### Trapdoor in Ariele's Cabin

- Added: 2026-12-18
- Status: Open
- Mod: Navigator - 3DNPC More Immersive Edition - Patch

1. [ ] On a save where the trapdoor hasn't been revealed yet, `coc 3DNPC50` and look around the cabin.
2. [ ] When the More Immersive Edition has revealed it, go through with a follower.

Expected: no trapdoor at first. Once revealed, it works and the follower comes
along.

### Potion of Cure Disease

- Added: 2026-12-18
- Status: Open
- Mod: Diseased Remastered - Apothecary - Patch

1. [ ] `player.additem 000AE723 1` and look at the potion in the inventory.

Expected: the value is 23.

### Draugr after the disease patch

- Added: 2026-12-18
- Status: Open
- Mod: Diseased Remastered - The Restless Dead - Patch

1. [ ] Fight draugr in any Nordic ruin (`coc BleakFallsBarrow01`) and take some power attacks.

Expected: draugr fight as before with The Restless Dead, and their power attacks
can infect you. An infection is a random roll, so a single fight may give none.

### Arkay's rite at stage 5

- Added: 2026-12-17
- Status: Open
- Mod: Diseased Remastered - Hoskopes Hardcore - Patch

1. [ ] Save first. `player.addspell 000B8780`, then `player.setav diseaseresist -100`. Wait 15 hours five times at full Health (stage 5), then `player.additem 0002E504 1`.
2. [ ] Pray at a shrine of Arkay between 20:00 and 05:00 and offer the gem.

Expected: the gem is taken and the disease is gone. By day the shrine stays
silent.

### Soul gem offering on the main character

- Added: 2026-12-17
- Status: Open
- Mod: Diseased Remastered - Hoskopes Hardcore - Patch

1. [ ] On a character with many spells and the Advanced Medicine perk (`player.addperk 46005FBD`), catch a disease.
2. [ ] Fill a petty soul gem yourself with Soul Trap.
3. [ ] Pray at any shrine and offer the gem.

Expected: the menu opens without a long pause, and the self-filled gem counts as
an offering.

### Wisp Wrappings effect with duration 0

- Added: 2026-12-12
- Status: Open
- Mod: Wounds - Apothecary - Patch

1. [ ] `player.additem 0006BC0E 1`, eat it, and check the active effects.

Expected: unknown. The question is what an effect with duration 0 does in game.

### Fishing rod picker and fishing anywhere

- Added: 2026-12-05
- Status: Maybe tested
- Mod: Streamlined Fishing - Fish Anywhere - Merge Script

1. [ ] Use a normal fishing spot with more than one rod in the inventory.
2. [ ] Then fish somewhere without a fishing spot.

Expected: the rod menu opens at the fishing spot, and fishing works in both
places with your character standing in the right spot.

### Khajiit caravan mules

- Added: 2026-12-06
- Status: Maybe tested
- Mod: Khajiit Caravan Mules - Equestrian LHBH - Patch

1. [ ] Visit a Khajiit caravan camp.

Expected: the mules are visible and don't stand inside the tents.

### Goldenhills planters

- Added: 2026-12-14
- Status: Open
- Mod: Simple Farming Overhaul, Simplicity of Seeding

1. [ ] Plant something in a planter at Goldenhills Plantation.
2. [ ] Quit the game and ask Claude to check the Papyrus log.

Expected: planting works, with no `None` errors from
`ccVSVSSE004_PlanterContainerScript`.

### Player Name Randomizer button

- Added: 2026-11-30
- Status: Maybe tested
- Mod: Player Name Randomizer - Show in UI Vanilla - Race Condition Fix

1. [ ] Open character creation several times (`showracemenu`) and go to the name entry.

Expected: the randomize button is there every time, and only once.

### SunHelm effects with Open Papyrus

- Added: 2026-12-15
- Status: Open
- Mod: Open Papyrus [SKSE]

1. [ ] Play until hunger, thirst or fatigue goes to a new stage.
2. [ ] Check the active effects right after, and again a minute later.

Expected: the new stage's effect stays and the old one is gone. If the game
crashes or scripts act oddly, ask Claude to check the logs.
