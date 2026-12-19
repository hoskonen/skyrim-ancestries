# Skinning and carrying modded animals

Notes for making Simple Hunting Overhaul (SHO) work with animals from other
mods. Started 2026-12-19 with Mihail's Wolves of Cyrodiil. The same steps should
apply to wolf overhauls that add their own variants.

## Status

- Built: `Simple Hunting Overhaul - Wolves of Cyrodiil - Patch`. In game, the
  skinned body shows, and the wolf is carried as SHO's normal wolf carcass.
- Not tested yet: dropping the carcass, and the meat rule (see
  [testing.md](testing.md)).
- Idea, not started: a carcass mesh for each wolf variant.

## How SHO works

Skinning:

1. The pelt taken from the corpse must be in a pelt list (`_VanillaPelts`,
   `_BrumaPelts` or `_CustomPelts`).
2. SHO looks the animal up in `_Traits` by NPC, race, then voice type.
   `_Skins`, `_SkinTime` and `_RestrictPelt` use the same position in the list,
   so all four must stay aligned.
3. The corpse puts on the matching skinned body. Its armor addon must list the
   animal's race, or the skinned body can't show.

Carrying:

1. The script `SHO_PickUpCarCass` picks the carcass item from the animal's voice
   type. This is fixed in the script.
2. Furred animals need a pelt that is in `_VanillaPelts` or `_BrumaPelts`.
3. Dropping the item places the NPC set on that item, so a shared item always
   drops the same animal.

These depend on the carcass item, so a new item needs each of them added:

- display on the back: Immersive Equipment Displays preset;
- carry animation: Open Animation Replacer conditions;
- selling: dialogue conditions and scripts in SHO's plugin;
- guards and hunting remarks: the `_Carcasses` list.

## Level 1: use SHO's carcass

Enough for any animal that shares a vanilla animal's voice and skeleton. No
scripts or new items.

1. Add the pelt to `_CustomPelts` and `_VanillaPelts` with FormList Manipulator.
2. Add the race to the skinned body's armor addon.
3. Add the animal's meat to `_IngredientsAndMeats`.

Limit: it looks like SHO's wolf when carried, and should drop as a vanilla wolf.

## Level 2: a carcass mesh for each variant

1. Mesh: pose the mod's own wolf like SHO's `WolfBlackCarcass.nif`, then save it
   as a static mesh with SHO's ropes and collision. Mihail's wolf has the same
   bones in the same positions as the vanilla wolf, so the pose should carry
   over. Unproven; try one coat and render it first.
2. One carcass item per variant, with the right NPC to drop.
3. Display, animation, selling and `_Carcasses` entries for each item.
4. Script change: choose the item by the wolf's skin. Look the forms up with
   `GetFormFromFile`, because new quest properties may stay empty on an
   existing save.

The disabled `Simple Hunting Overhaul - Animal Extensions` already has items for
the four Cyrodiil coats and the skin check. It lacks step 3, uses SHO's mesh, and
plays the pickup animation twice.

## Checking another wolf mod

- Does it add new races, or reuse `WolfRace`? Reused: skinning may already work.
- Does it use the `CrWolfVoice` voice type and the vanilla wolf skeleton?
- Does it have its own pelt and meat items?
- How are the variants made: separate NPCs, or skins swapped at runtime? Runtime
  swaps may need a different way to recognise the variant.
