# Skyrim Ancestries

Lightweight documentation workspace for the Ancestries Skyrim mod list.

The live Mod Organizer 2 installation is authoritative. `state/modlist.txt` is the synchronized MO2 snapshot; do not maintain it by hand.

<!-- testing:start -->
## To Be Tested

Steps and expected results: [docs/testing.md](docs/testing.md).

- Riften: [Ratway Vaults door](docs/testing.md#ratway-vaults-door)
- Windhelm: [Palace of the Kings door](docs/testing.md#palace-of-the-kings-door)
- Windhelm: [Yngol Barrow entrance](docs/testing.md#yngol-barrow-entrance)
- Dawnstar: [The Last Bite shack terrain](docs/testing.md#the-last-bite-shack-terrain) - waiting for: Synthesis rerun (the current output removes the shack's terrain)
- Winterhold: [College entry quest (First Lessons)](docs/testing.md#college-entry-quest-first-lessons)
- Rorikstead: [Wagon camp faces](docs/testing.md#wagon-camp-faces) - **Maybe tested**
- Whiterun: [Rervun starter home and Azzarian's safe](docs/testing.md#rervun-starter-home-and-azzarians-safe) - **Maybe tested**
- Whiterun: [Grass LOD brightness](docs/testing.md#grass-lod-brightness) - waiting for: new `ComplexGrassBrightness` values and a DynDOLOD rerun
- Solstheim: [Elynea and Milore sell disease medicines](docs/testing.md#elynea-and-milore-sell-disease-medicines)
- Anywhere: [Cyrodiil wolf skinning and carrying](docs/testing.md#cyrodiil-wolf-skinning-and-carrying)
- Anywhere: [Forsworn skinchanger transformation](docs/testing.md#forsworn-skinchanger-transformation)
- Anywhere: [Trapdoor in Ariele's Cabin](docs/testing.md#trapdoor-in-arieles-cabin)
- Anywhere: [Potion of Cure Disease](docs/testing.md#potion-of-cure-disease)
- Anywhere: [Draugr after the disease patch](docs/testing.md#draugr-after-the-disease-patch)
- Anywhere: [Arkay's rite at stage 5](docs/testing.md#arkays-rite-at-stage-5)
- Anywhere: [Soul gem offering on the main character](docs/testing.md#soul-gem-offering-on-the-main-character)
- Anywhere: [Wisp Wrappings effect with duration 0](docs/testing.md#wisp-wrappings-effect-with-duration-0)
- Anywhere: [Fishing rod picker and fishing anywhere](docs/testing.md#fishing-rod-picker-and-fishing-anywhere) - **Maybe tested**
- Anywhere: [Khajiit caravan mules](docs/testing.md#khajiit-caravan-mules) - **Maybe tested**
- Anywhere: [Goldenhills planters](docs/testing.md#goldenhills-planters)
- Anywhere: [Player Name Randomizer button](docs/testing.md#player-name-randomizer-button) - **Maybe tested**
- Anywhere: [SunHelm effects with Open Papyrus](docs/testing.md#sunhelm-effects-with-open-papyrus)

<!-- testing:end -->

<!-- mod-development:start -->
## Being Developed

- Rare Spell Tomes [SkyPatcher] [DEV]: `Makes spell tomes more rare`
- Goods of Ill Repute [SkyPatcher] [DEV]: `Removes lockpicks from normal merchants, removes skooma and moonsugar from normal merchants`
- Remedies Of Repute [SkyPatcher] [DEV]: `Removes cure disease from general merchants`
- Riches Of Repute [Skypatcher] [DEV]

## Patches Created

- Enb Light - Mysticism - Patch
- Post Effect Shader - Patch
- Mysticism - SC Horses - Patch
- SC Horses - AI Overhaul - Patch
- Immersive Interactions - Animation Disabler - Patch
- Mihail House Cats - Volume Slider - Patch
- Blade and Blunt - No Bow Stamina Drain - Patch
- Skills Of The Wild - Horse Speed Progression - Patch
- Weapon Armor Attribute Tweaks - Better Claws and Gauntlets - Patch
- Master Of One - Blade and Blunt - Mechanics Integration - Patch
- Ryn's Bleakfalls Tower - Beneath The Bleakfalls Tower - Patch
- Whiterun Watchtower Doesn't Start Broken - Sandbox and Fixes - Patch
- Whiterun Watchtower Navmesh Fix
- ARBR - Potion Mixer Bottle Return
- Blanket Scarf Fixes v1.0
- Elemental Weathers LITE - Fixes - Patch
- Rervun Lighting - Patch
- Rervun - Interesting NPCs - Patch
- Winterhold Smithy Ruins - ClefJ's Winterhold - Patch
- Winterhold - Expanded Ruins - No Dungeon - ClefJ Winterhold - Patch
- College of Winterhold - QE ICE AIO - Patch
- Fully Harvest Hanging Carcasses - Apothecary - Patch
- Wounds - Apothecary - Patch
- Diseased Remastered - The Restless Dead - Patch
- Diseased Remastered - Apothecary - Patch
- Diseased Remastered - ARBR - Patch
- Navigator - Landscape and Water Fixes - Patch
- Navigator - 3DNPC More Immersive Edition - Patch
- ClefJ's Winterhold - LOS2 - Patch
- ClefJ's Winterhold - Cooking in Inns - Patch
- Riverwood Trader Is A Mess - ELFX Shadows - Patch
- Happy Little Trees - Campfire Patch
- Player Name Randomizer - Show in UI Vanilla - Race Condition Fix
- Silverthorn Weaponry - Rebalance - Patch
- Alternate Perspective - OSHS - Patch
- Alchemy Requires Bottles Redux - Empty Potion - Patch
- Immersive World Encounters - USSEP - Patch
- Poisonous Bear Traps - Improved Traps - Patch
- Diseased Remastered and Extended SSE - Diseases System Overhaul - Script Fixes
- Diseased Remastered and Extended SSE - Diseases System Overhaul - Hoskopes Hardcore - Patch
- Open World Loot - ARBR - Patch
- Audio Overhaul - Crackling Fire - Patch

## Open World Loot Patches

- Open World Loot - Silverthorn Weaponry - Patch
  - `Integrates Silverthorn and Steelthorn weapons into Open World Loot's leveled-list system. Distributes Steelthorn weapons through appropriate OWL weapon lists while reserving Silverthorn weapons for Silver Hand encounters. Adds level-gated boss weapon progression with dedicated one-handed, two-handed, and heavy shield selections, allowing higher-level Silver Hand bosses to receive coordinated weapon-and-shield equipment.`
- Open World Loot - Mantle OF The Silver Hand - Patch
  - `Integrates werewolf trophy mantles into Silver Hand equipment distribution. Adds randomized mantle and helmet selection for regular hunters and archers, while providing bosses with a guaranteed mantle. Preserves the underlying OWL-based armor distribution and integrates the custom Silverthorn boss weapon progression.`
- Open World Loot - Silver Hand Equipment - Patch
  - `Overhauls Silver Hand equipment distribution using Open World Loot leveled lists. Replaces generic bandit outfits with faction-specific armor for melee fighters, archers, ambush variants, and corpses. Introduces Studded Heavy Armor for archers and level-gated Silver Armor variants for melee fighters at level 25+, while preserving OWL's equipment progression and existing NPC behavior.`

<!-- mod-development:end -->

<!-- project-status:start -->
## Project Status

### Todo

- Visit all the ponds
- Blade and Blunt and Wounds have both stamina disadvantage so stamina regen can go to negative

### Notes

- Who could use silver weapons:
  - Erikur
  - Jarl personal guards.
  - Merceneries on their way to clear out a Hagraven coven, necromancer den, or vampire nest.
  - At least one Alik'r warrior in each group.
  - College of Winterhold conjurers.
  - The Vigilants, which you probably knew but forgot to mention.

<!-- project-status:end -->

## 001 DLC

- Skyrim base DLC: Dawnguard, Dragonborn, HearthFires

## 002 Creation Content

- Creation Club content from the current MO2 snapshot

## 010 Cleaned Masters

- Cleaned Vanilla Files

## 100 SKSE

- Address Library for SKSE Plugins
- EngineFixes
  - Comments: `fSleepWaitTimeModifier = 0.6, bScrollingDoesntSwitchPOV = true`
- SKSE 2.2.8 Scripts
- SSE Display Tweaks
- powerofthree's Tweaks
- Terrain Helper
- Stay At The System Page NG
- XEMI Utility
- Smooth Terrain
- Auto Parallax
- Actor Value Generator
- Underwater NG
- No Grass In Objects
- Grass Cache Helper NG
- Leaf Animation Fix SKSE
- KreatE
- Comprehensive Attack Rate Patch
  - Comments: `Use Survival Mod - Weapon Speed Patch if you decide to use Survival Mode`
- First Person FOV and Tween Menu Fix SKSE
- Time Control
- Glow Be Gone Redone
  - Notes: `RemoveWeaponFX = false`
- Horizon Fix
- No Idle Vanity Camera SKSE
- Game Settings Override
- Game Settings Override - Collection
- ShowRaceMenu - NG
- Racemenu Enhancer NG
- Fuz Ro D-oh - Silent Voice
- Disk Cache Enabler
- Dynamic Footprints
- Wash That Blood Off 2
- Hold on a sec - Pause Dialogue Menus
- MCM Unlocked
- Don't send me there again (dosemetha)
- Hair Colour Sync
- Crafting Recipe Distributor
- Alchemy Plus
- Faster Objects
- Responsive Grounds
- Notification Tweaks
- Responsive Foliage

<details>
<summary><strong>Controller Related</strong></summary>

- Auto Input Switch
- Gamepad Button Freer

</details>

<details>
<summary><strong>Game Mechanic Related</strong></summary>

- Traceless Loot
- Name Those Ash Piles
- Skyrim Water Inertia
- Better Grabbing
- Survival Control Panel
- Animated Interactions SKSE
  - Comments: `If using with Jayserpa's Immersive Interactions (recommended), disable the conflicting options with the mod's MCM.`
- Better Third Person Selection - BTPS
  - Comments: `bIsActivationButtonEnabled = 0`
- Classic Sprinting Redone
- Recipe Auto-Learn
- DoubleTap Stealing
- Sweeping Organizes Stuff - Use Broom to Clean Mess
- Favorite Misc Items
- You Can Sleep SKSE Remake
- Enhanced Reanimation
- Throwable Weapons SKSE - Throw Any Weapon
- Smart Optimal Salves - Optimal Potion Hotkey MCM
- Smart Optimal Salves - SKSE

</details>

<details>
<summary><strong>Tools</strong></summary>

- Typing Mode
- Landscape Fixer

</details>

## 105 Debug Tools

- More Informative Console
- ConsolePlusPlus
- Crash Logger SSE AE VR - PDB support
- SSEEdit Linker
- Console Commands Extender AE
- ClickLight - Highlight Objects Clicked in Console
## 110 Frameworks

- powerofthree's Papyrus Extender
- Base Object Swapper
- SKSE Menu Framework
- SkyPatcher
  - Comments: `iAllowLeveledListsAddedToContainers=1`
- MCM Helper
- Luma Utility
- Mini's Micro-Systems Framework (MMSF)
- JContainers SE
- ConsoleUtilSSE NG
- KiLoader for Skyrim
- Sound Record Distributor
- Spell Perk Item Distributor (SPID)
- Keyword Item Distributor (KID)
- MergeMapper
- Inventory Interface Information Injector
- Inventory Interface Information Injector Improved 0.5.0
- NL_MCM - A Modular MCM Framework
- FormList Manipulator - FLM
- Object Categorization Framework
- Constructible Object Custom Keyword System
- Constructible Object Custom Keyword System NG
- SkyPrompt
- NPCs Names Distributor
- Automatic Renamer
- Lexicon SKSE
- Container Distribution Framework
- Music Type Distributor
- UIExtensions
- Variadic Collision Dynamics
- Variadic Collision Dynamics - Resources
- Description Framework
- XPMF - Extended Projected Materials Framework
- Dynamic Armor Variants
- FLICK - Fuzz's Legally Intelligible Core Kit
- Dylbills Papyrus Functions
- B612 - my little asteroid of useful UI components
- Andrealletius Papyrus Functions
- Custom Skills Framework
- AnimObject Swapper
- Dynamic Inventory Icon Injector
- Dynamic Wind Framework
- Skyrim Runtime Extender
- Enchantment Art Extender
- Open Papyrus

<details>
<summary><strong>Combat Frameworks</strong></summary>

- Accuracy (Localized Combat Damage)
- Accuracy (Localized Combat Damage) - MCM
- Accurate Projectile Collision
- Core Impact Framework
- Dynamic Bloodpool Framework

</details>

## 115 Patchers

- Acoustic Space Improvement Fixes (Corrected Reverb - Ambience - Interiors - SkyPatcher)
- ELFX - Shadows - SkyPatcher
- Automatic Renamer - Ore Veins
  - Comments: `Renames ore veins just to ore veins`
- Gems Economy Overhaul - Skypatcher V2
- Kyne's Accord - Custom Creature Behavior
- Kynes Accord - Modded Animals
- Simple Hunting Overhaul - Modded Support [KIDFLM]
- No Random Books in Crypts and Dwemer Ruins
- SB - Pressure Plate Trap Blending - Base Object Swapper [BOS]
- Merchants Have Standards - Loot Economy Rebalance [Skypatcher]
- Lightened Skyrim - Base Object Swapper edition
## 120 ENB

- ENB Light
  - Comments: `Includes Patch 1 and 2`
- ENB Light - Patch 1
- ENB Light - Patch 2
- ENB Extender and Helper Skyrim
- ENB Lights For Effect Shaders
## 200 Patches & Fixes

- Unofficial Skyrim Special Edition Patch - USSEP
- Unofficial Skyrim Creation Club Content Patches
- Scrambled Bugs
- Widescreen Scale Removed
- Native EditorID Fix
- Inertia (Floating Gear Fix)
- Disable Turn Animation NG
- Exit Sneak On Sprint
- Sprint Stuttering Fix
- Bug Fixes SSE
- Actor Limit Fix
- Water Collision Crash Fix NG
- Draw Fix - Move Equip Animation Fix
- Hunters Not Bandits
- Torch Mechanics Fixed
  - Comments: `Has ELFX Patch, loaded after Enb Light, has VMAD conflicts, which needs be sorted manually before playing`
- Equip Enchantment Fix
- Dual Casting Fix
- No Auto-Equip Behaviour
- Block Condition Freeze CTD Fix
- Mfg Fix
- Mfg Fix NG
- Stuck Underwater Visuals and Sounds Fix
- Critter Master - Script Call Reduction
- NARC Remade - No Animals Report Crimes for Skyrim SE
- NPC AI Process Position Fix - NG
- Brawling - No Hitting Bystanders
- Motionless Rocks Killing People Fix [SCRIPT]
- Shadow Scene Node Crash Fix
- Native Mesh Light Flicker Fix
- Hitch Hunter and Fixes
- Sky Reflection Fix for ENB
- Horse Save Load Fix
- Havok Solver Crash Fix
- Shadow Fixes
- Invisible Rune Explosion Fix
- Stamina of Steeds
- Opening Scene Horse Stagger
- Non-Horse Mount Animation Fix
- Skyrim Performance Solution (SPS)
- Death Idle Fix
- Loading Screen Truce AE
- Baked Goods - Skyrim Engine Fixes
- Occlusion Limit Fix
- Path Idle Crash Fix
- AI Pathing Freeze Fix
- Whiterun Basement Tiling Fix - Jorrvaskr - Dragonsreach - Honningbrew Meadery
- Unaggressive Dragon Priests Fix
- CSF Global Perk Req Fix
- True Collision Damage and True Fall Damage
- Navigator - Navmesh Fixes

<details>
<summary><strong>First Person Fixes</strong></summary>

- 1st Person Vertical Aim Fix
- Unlocked 1st Person Combat
  - Comments: `Check later slowdown esp`

</details>

<details>
<summary><strong>Lighting Fixes</strong></summary>

- No Sunlight Through Mountains
- Rim Lighting Removed

</details>

<details>
<summary><strong>Controller and Keyboard</strong></summary>

- Alt-Tab Stuck Key Fix
- Media Keys Fix SKSE
- Kontrol FPS Preset - No Quick Load Save
  - Comments: `https://hawk.bar/SkyrimControlMapper/`

</details>

## 210 Custom Patches

- Enb Light - Mysticism - Patch
- Post Effect Shader - Patch
- Mysticism - SC Horses - Patch
- SC Horses - AI Overhaul - Patch
- Immersive Interactions - Animation Disabler - Patch
- Mihail House Cats - Volume Slider - Patch
- Blade and Blunt - No Bow Stamina Drain - Patch
- Skills Of The Wild - Horse Speed Progression - Patch
- Weapon Armor Attribute Tweaks - Better Claws and Gauntlets - Patch
- Master Of One - Blade and Blunt - Mechanics Integration - Patch
- Ryn's Bleakfalls Tower - Beneath The Bleakfalls Tower - Patch
- Whiterun Watchtower Doesn't Start Broken - Sandbox and Fixes - Patch
- Whiterun Watchtower Navmesh Fix
- ARBR - Potion Mixer Bottle Return
- Blanket Scarf Fixes v1.0
- Elemental Weathers LITE - Fixes - Patch
- Khajiit Caravan Mules - Equestrian LHBH - Patch
- Rervun Lighting - Patch
- Rervun - Interesting NPCs - Patch
- Winterhold Smithy Ruins - ClefJ's Winterhold - Patch
- Winterhold - Expanded Ruins - No Dungeon - ClefJ Winterhold - Patch
- College of Winterhold - QE ICE AIO - Patch
  - Notes: `College of Winterhold - QE ICE AIO - Patch — merges MG01 (Quest Expansion + ICE + AIO), keeps USSEP bridge navmesh water flags`
- Fully Harvest Hanging Carcasses - Apothecary - Patch
- Wounds - Apothecary - Patch
- Diseased Remastered - The Restless Dead - Patch
- Diseased Remastered - Apothecary - Patch
- Diseased Remastered - ARBR - Patch
- Navigator - Landscape and Water Fixes - Patch
- Navigator - 3DNPC More Immersive Edition - Patch

## 300 Core Meshes

- Static Mesh Improvement Mod
- Static Mesh improvement Mod - SMIM - Quality Addon
## 320 NPC Enemy

- Heritage Enemies 2
- More Undying Undead
- The Restless Dead
- The Restless Dead - Believable Weapons Patch
- TS - Silver Hand Lore Overhaul
  - Comments: `Has Lawbringer Patch`
- Centurions Say Stop
  - Notes:
    - `The Avanchnzel boss centurion (Skyrim.esm 00044636) doesn't carry USSEP's Location Reference (XLRL = AvanchnzelLocation 00018EE5), so the boss loses its location link. Forwarding that one field would fix it.`
    - `In CenturionHadEnoughScript, the centurion is turned into the statue 5 seconds after OnCellAttach. If the ambush fires within those 5 seconds (OnActivate runs while doOnce is still False), the centurion wakes up normally, and then OnUpdate disables it and swaps the statue back in mid-fight. Checking whether it's already awake in OnUpdate (for example IsInCombat() or a flag set in OnActivate) would prevent that.`
- Forsworn Skinchangers

<details>
<summary><strong>Ghosts</strong></summary>

- Specters of Skyrim
- Spookier Ghosts with Ethereal Shout

</details>

<details>
<summary><strong>Dragon Cult Related</strong></summary>

- Cult of the World Eater - Dragon Priests Buff Alduin
- Defeat the Dragon Cult

</details>

## 310 NPC Animals

- Wolves of Cyrodiil - Mihail Monsters and Animals
- Wolves of Cyrodiil - Food Addon - Survival
- House Cats - Mihail
- House Cats - No HeadT - Xtudo
- House Cats - FluffyC 2K - Xtudo

<details>
<summary><strong>Horses</strong></summary>

- SC Horses
- Equestrian - An SC Horses Overhaul
- Equestrian SC Overhaul - Let Horses be Horses - Patch
- HorsePower - Modernized Horse Riding
- Horsepower - Lost Grimoire Horse Speed - Patch
- Horsepower - Skills of the Wild - Horse Speed Patch
- Immersive Khajiit Caravan Mules

</details>

## 350 Lighting

- Enhanced Volumetric Lighting and Shadows (EVLaS)
- Enhanced Lights and FX
- ELFX Shadows
- ELFX Shadows - Official Patches Hub
- Helios
- Window Emittance Consistency (WEC)
- Ancestries - Window Emittance Consistency - Additions
  - Notes: `Rorikstead Wagons`
## 400 Mesh Fixes

- Shadows Of Sunlight - In Small Exterior World Spaces
- Skyrim Landscape and Water Fixes
  - Notes:
    - `Let SLaWF meshes overwrite SMIM,Enhanced texture detail (UV-tweaks), ELFX and No Sunlight Through Mountains.`
    - `Let meshes from other WiZkiD, Majestic Mountains and Flickering Meshes Fix overwrite SLaWF.`
    - `For other mods you can decide which mod should win the conflict yourself. SLaWF meshes are fixed carefully, especially regarding collisions, therefore you can overwrite most other mesh fix mods. If it's necessary, you can let other mods overwrite SLaWF at the cost of losing our fixes for those meshes.`
- Smoother Skies - Meshes
- Flickering Meshes Fix
- Skyrim Objects SMIMed - Warmaiden's Holes
- Actually flat flat Snow Drifts
- Word Wall Transparency Fix for ENB
- Terrain Parallax Blending Fix
- Floating Ash Pile Fix
- Assorted mesh fixes
- Wood Chopping Camera Glitch Fix
- Wood Wall Trap Mesh and UV Fix
- FYX - Nordic Doors and Traps Collisions
- FYX - Nordic Doors and Traps Collisions - Trap Fix - BOS Patch
- Whiterun Objects SMIMed (and fixes too)
## 410 Mesh Overrides

<details>
<summary><strong>Roads</strong></summary>

- Snow Roads for Skyrim

</details>

<details>
<summary><strong>Weapon Meshes</strong></summary>

- LeanWolf's Better-Shaped Weapons SE[H]
  - Comments: `Hid all the meshes which conflict with Believable Weapons`
- Believable Weapons

</details>

<details>
<summary><strong>Ingridient Meshes</strong></summary>

- Chicken Butthurt Minimizer - Smaller Eggs

</details>

## 420 Core Textures

<details>
<summary><strong>Landscape</strong></summary>

- Skyland AIO
  - Comments: `No landscapes, no water`
- Skyland AIO - Complex Parallax
- Skyking Fantasia Landscapes
- Skyking Fantasia Landscapes - Green Tundra - Complex Parallax
- TB's 3D Driftwood

</details>

<details>
<summary><strong>Rock and Mountain Textures</strong></summary>

- ERM - Enhanced Rocks and Mountains - Main Meshes
- ERM - Complex Material Textures Collection - Textures
- Vanaheimr Mountains - MM - Complex Material
- Rudy HQ - Standing Stones SE
- Gleaming Glaciers - High Quality Glacier Meshes Textures and LOD
- Gleaming Glaciers - Desaturated Textures

</details>

<details>
<summary><strong>Dungeons and Caves</strong></summary>

- Skyking Imperial Forts and Dungeons

</details>

<details>
<summary><strong>Fire and Fireplaces</strong></summary>

- Embers XD
- Smoking Torches and Candles
- Skyking Ash Piles and Dust Piles

</details>

<details>
<summary><strong>Clutter Textures</strong></summary>

- Skyland Bits and Bobs - A Clutter Overhaul
- Medieval Potions
- Medieval Spirits
- Medieval Spirits - Empty Hearthfire Wine Bottles Patch
- Realistic Paper Retexture
- Basic Dining Set Replacer 2K
  - Comments: `No Tankards`
- ElSopa - Barrels Redone
- Sacks Remodeled - Mathy
- ElSopa - HD Iron Tools Redone SE 2K
- Realistic HD Baskets Remastered
- Rally's Brooms
- JS Embalming Tools SE 2K

</details>

<details>
<summary><strong>Architecture</strong></summary>

- High Quality Hearth - 3D Farmhouse Firepit
- Carts HD - Pfuscher
  - Comments: `This replaces vanilla Cart mesh and textures`
- JS Shrines of the Divines SE
- Sigils of Skyrim 2K - Banners
- Rudy HQ - Nordic Ruins SE
- Rudy HQ - Nordic Ruins SE - Patch for Smoking Torches and Candles
- Rudy HQ - Nordic Ruins SE - Ruin Levers addon SE version
- Rudy HQ - Nordic Ruins SE - Chests addon
- Weathered Farmhouses Retexture

</details>

<details>
<summary><strong>Particles Textures</strong></summary>

- Glorious Gradients
- Deadly Spell Impacts
- Deadly Spell lmpacts - Audio Overhaul Skyrim - Patch

</details>

<details>
<summary><strong>Weapon Textures</strong></summary>

- ElSopa - New Enchantment Textures
- Iron Armors and Weapons Retexture SE
- Darker Elven Weapons - Retexture

</details>

<details>
<summary><strong>Snow Textures</strong></summary>

- Simplicity of Snow - Sulfur Ash Moss
- Skyking Snowburst - 4K Complex Parallax Snow

</details>

<details>
<summary><strong>Cloud and Sky Textures</strong></summary>

- SRW0 Ancient Moons
- Skyrim Textures Redone - Stars

</details>

<details>
<summary><strong>NPC Animal Textures</strong></summary>

- Wolves of Cyrodiil - My optimized textures SE by Xtudo
- Slightly Better Small Antlers and Deer Hide
- Slightly Better Small Antlers - Dynamic Things Alternative Meshes
- Slightly Better Small Antlers - Optimized 2k textures by Xtudo
- Slightly Better Deer Pelt 2K

</details>

<details>
<summary><strong>NPC Animal Fluffy</strong></summary>

- Wolves of Cyrodiil - Fluffy

</details>

<details>
<summary><strong>Furniture and Household</strong></summary>

- Detailed Rugs
- Real Rural Beds - 3D Vanilla immersion
- Village beds
- Skyrim 3D Furniture
- Skyrim 3D Furniture - SMIM patch
- Skyrim 3D Furniture - Fixes
- Medieval Silverworks
- Medieval Silverworks - STAC Patch
- Rudy HQ - Miscellaneous SE
- Glazed Pottery - iimVampy - 2K
- Glazed Pottery - Xtudo - Optimized textures
- Glazed Pottery - Xtudo - STAC - Rudy
- Ancient Pottery - Mathy
- HFs - StrongBox Diversification 2K [BOS]
  - Comments: `Includes sound patch`
- Skyrim 3D Cooking

</details>

<details>
<summary><strong>Flora Textures</strong></summary>

- Edmond's Nature Series - Mountain Flowers Ultra HD Retexture
- ICFur's Tundra Scrubs Red 2K
- Skyking Thickets and Shrubs
- ICFur's Dead Shrubs and Thickets
  - Comments: `Uses only Thicket01`
- KG's Frost Mirriam
- KG's Elves Ear
- Thistle by Mari SE 2K
- 3D Tundra Cotton - DrJacopo
- Junipers 3D - Trees and Berries
- Junipers 3D - Retexture - Desaturated

</details>

<details>
<summary><strong>Undead Textures</strong></summary>

- Skeleton Replacer HD
- Draugrs - New models and textures 2K
- Draugrs - Believable Weapons - by Xtudo
- Draugrs - Glowing Eyes - by Xtudo
- The Restless Dead - Mandragorasprouts Draugrs - Patch

</details>

<details>
<summary><strong>Effects</strong></summary>

- Vibrant Weapons EAE
- Vibrant Weapons EAE - Particle Implementation
- Vibrant Weapons - EAE Vibrant Weapon Configs

</details>

## 440 Global Overhauls

- Skyrim Bridges
- Lanterns Of Skyrim II
  - Comments: `Don't install ClefJ's Winterhold patch - it's outdated`
- Farmhouse Chimneys SE
- Cooking Pots in Inns
- Hold Border Banners
- WiZkiD Signs
- WiZkiD Specific Signs
- Khajiit Has Tents
  - Comments: `Has patches fomod on the page`
- Animated Ships
- Nordic Ruins of Skyrim SSE
- Imperial Castles of Skyrim - Fort Battlements v2

## 450 Town Overhauls

<details>
<summary><strong>Winterhold</strong></summary>

- ClefJ's Winterhold
- ClefJ's Winterhold - Inn Fix Patch
- ClefJ's Winterhold - Patches
- ClefJ's Winterhold - LOS2 - Patch
- ELFX Shadows - ClefJ's Winterhold Patch
- ClefJ's Winterhold - Missives - Patch
- ClefJ's Winterhold - Cooking in Inns - Patch
- ClefJ Winterhold - LOD Meshes for DynDOLOD [LODS]
- Obscure's College of Winterhold
- Obscure's College of Winterhold - AI Overhaul - Patch
- Obscure's College of Winterhold - Loot Rebalancing
- Winterhold - Expanded Ruins - Compatibility - No Dungeon
- Winterhold Smithy Ruins
- Improved College Entry - Questline Tweaks
- College of Winterhold Entry Requirements
- College of Winterhold - Quest Expansion

</details>

<details>
<summary><strong>Riverwood</strong></summary>

- Riverwood Trader Is A Mess
- Riverwood Trader Is A Mess - ELFX Shadows - Patch
- Skybound Underhang Camp
  - Comments: `Add Lawbringer Patch later`
- Ryn's Bleak Falls Barrow
- Ryn's Bleak Falls Tower
- Riverwood Falls Lite

</details>

<details>
<summary><strong>Whiterun</strong></summary>

- Whiterun Watchtower Doesn't Start Broken
- Whiterun Exterior Small Bridge Addon
- Environs - Whiterun Watchtower Doesn't Stay Broken
- Whiterun Watchtower Doesn't Start Broken - Siberpunk's Cut
- Roastlawyer's Restored Whiterun Defences
- Rervun SE - Starter Home

</details>

<details>
<summary><strong>Rorikstead</strong></summary>

- Rorikstead Wagons SE
- Rorikstead Wagons - FaceGen Path Fix

</details>

## 460 Grass & Ground Cover

- Skyrim Tranquil Ponds
- DrJacopo's - 3D Landscapes and Grass Library
- Witchy Wilderness - Modular Grass Overhaul
- High Quality Ivy Replacer - Base Object Swapper
  - Comments: `Patches for Stonewalls`
- Landscape Fixes For Grass Mods
## 470 Forest and Trees

- Happy Little Trees
- Aspens Ablaze
- Aspens Ablaze Add-On - DynDOLOD 3
- Happy Little Trees - Bark 4K
- Happy Little Trees - Campfire Patch
- Happy Little Logs - Remove 2D Branches
- Mostly Treeless Tundra
- Mostly Treeless Tundra - Happy Little Trees Patch
- Happy Little Trees Add-On - Performance - DynDOLOD 3
- Realistic High Altitude Treeline
  - Comments: `Needs LOD generation`
- Immersive Fallen Trees SSE
## 480 Water

- Realistic Water Two SE (RWT)
- Realistic Water Two SE - Darker Gradient Textures v5 and up
- Water On Steroids (WOS)
## 490 Runtime Replacers

- RMB SPIDified - Core Framework
- Handcarts [BOS]
- Diverse Farmhouse Chimneys [BOS]
- Villiage beds - Renthal [BOS]
- Sack Diversity - [BOS]
- Ruins Diversity [BOS]
- Interior Diversity [BOS]
  - Notes:
    - `Inn Mead Barrels`
    - `Inn plates`
- Regional Food Barrels [BOS]
- Less Free Regional Food [Skypatcher]
- Random Barrel Roll [BOS]
- Horses Flee Combat [Skypatcher]
- Diverse and Lootable Firewood - Vanilla [BOS]
- Diverse Garlic Braids - Single [BOS]
- Plant Size Variety [BOS]
- Cloak Distribution v2.1
- Accessory Distribution 1.2
## 500 User Interface

<details>
<summary><strong>Core UI</strong></summary>

- SkyUI
- SkyHUD
- Infinity UI
- ImGui Icons
- Character Menu SE

</details>

<details>
<summary><strong>HUD Elements</strong></summary>

- TrueHUD - HUD Additions
- Smart Talk (Dialogue Menu Enhancer)
- Smart Talk - MCM menu
- moreHUD SE
- Oxygen Meter 2
- Legendary Map
- Legendary Map - CoMAP Support and Some Improvements
- Show Empty Bottles in the Menu
- Informed Mail Delivery
- Player Name Randomizer
- Player Name Randomizer - Show in UI Vanilla
- Stress and Fear - Show in UI for the Character Menu
- Undiscover Skyrim SE
- Extended Tween Menu
  - Comments: `No Norden support yet, has to override it`
- Extended Tween Menu - Character Menu Patch
- Extended Tween Menu - Photo Mode Patch
- Faction Ranks
- By Time A Clock HUD
- Weapon Stat Viewer V2
- Compare Equipment NG
- Needs Widget AIO
- STB Widgets
- SkyLine - Startup Progress for Skyrim
- Player Name Randomizer - Show in UI Vanilla - Race Condition Fix
- Tamriel Illuminated

</details>

<details>
<summary><strong>Interactions Related</strong></summary>

- Dynamic Activation Key - DLL NG Edition
  - Notes:
    - `iDAKModifierKey = 209`
    - `iDAKControllerKey = 267`
- Dynamic Activation Key - DLL NG Edition - MCM
- Dynamic Activation Key - Addons Collection
  - Notes:
    - `iDAKModifierKey = 209`
    - `iDAKControllerKey = 267`
- Read Or Take
- Use or Take SKSE
  - Comments: `Eating herbs disabled to remove Eat from mead barrels`
- FavoriteWheel
- Simplicity of Seeding - Better Hearthfires and Farming CC - Planter Scripts

</details>

<details>
<summary><strong>Utility</strong></summary>

- Modex - A Mod Explorer Menu (AddItemMenu)
- Photo Mode
- MCM Memory - Settings Backup and Restore
- Show Player In Inventory
- Convenient Reading UI - SE
- Hud NG
- Dynamic Interface Patcher - DIP

</details>

<details>
<summary><strong>Icons</strong></summary>

- B.O.O.B.I.E.S (aka Immersive Icons)
- Aura's Scrumptious Supplement (A.S.S. for B.O.O.B.I.E.S.)
- Phenomenally Enriched and Nuanced Ingredients for SkyUI (P.E.N.I.S. for B.O.O.B.I.E.S.)
- Rotols More Icons
- Wounds - I4
- Wounds - I4 Misc Objects Icons
- Standing Stones - I4 icon
- Standing Stones - I4 icon - Curse of the Firmament - Patch
- Campfire - I4 Icons
- Dirt and Blood - I4 Icons
- Quest Item Icon

</details>

<details>
<summary><strong>Fonts</strong></summary>

- Sanguis - Mist's Font Replacer
- 12th century Bookfont

</details>

<details>
<summary><strong>Descriptions</strong></summary>

- Vanilla Item Descriptions
- Creation Club Item Descriptions - Description Framework
- Alchemy Requires Bottles Redux - Description for Empty Potions
- Headhunter - Description Framework

</details>

## 600 Core Skeleton

- XP32 Maximum Skeleton Special Extended - FOMOD
- XPMSSE - Left Hand Sheath Rotation Fix
  - Comments: `Wonder if this is still needed?`

<details>
<summary><strong>Skeleton Fixes</strong></summary>

- SSS-CT - Slaughterfish Stay Submerged - Collision Tweak
  - Comments: `Skeleton tweak`

</details>

<details>
<summary><strong>Custom Skeletons</strong></summary>

- Nightmare Chaurus
- Supreme Chaurus Hunters
- Grandiose Giants
- Grandiose Giants - Ragdoll Adjustments

</details>

## 700 Character

- RaceMenu
- Expressive Facegen Morphs SE

<details>
<summary><strong>Body</strong></summary>

- BodySlide and Outfit Studio
- Caliente's Beautiful Bodies Enhancer CBBE
  - Comments: `Vanilla shape, underwear`
- FSMP - Faster HDT-SMP
- FSMP - Faster HDT-SMP User Settings

</details>

<details>
<summary><strong>Head</strong></summary>

- High Poly Head

</details>

<details>
<summary><strong>Brows</strong></summary>

- Maevan2's Eye Brows SE
- Maevan2's Eye Brows for High Poly Head

</details>

<details>
<summary><strong>Eyes</strong></summary>

- The Eyes Of Beauty
  - Comments: `Saved in CK to fix plugin format`

</details>

<details>
<summary><strong>Hair</strong></summary>

- Vanilla hair remake SMP
- Weight adjustment for Vanilla Hair Remake SMP
- Modular SMP Hairstyles
- LM's Vanilla Hair Retexture
- KS Hairdos Lite SE
- Vanilla Textures for KS Hairdos Lite
- Orc Shaved Ponytails for Humans SE
- SC - Hairstyles of Argonia
- HammerHair
- Vanilla Hair Variety Plus SE
- Valkyr HDT-SMP Hairstyles
- Valkyr HDT-SMP Hairstyles 02

</details>

<details>
<summary><strong>Beards</strong></summary>

- Beards
- Beards - High Poly Head

</details>

<details>
<summary><strong>Skin</strong></summary>

- SkySight Skins 2025
- Northbourne Maiden Skin CBBE
- Keloid Scars
  - Comments: `Magnificent scar mod which is not in nexus`
- Koralina's Freckles and Moles - 2K

</details>

<details>
<summary><strong>Bodyslides</strong></summary>

- CBBE AE-CC Outfits
- Iron Armors and Weapons Retexture SE - Bodyslides
- Armor Variants Expansion - CBBE BodySlide

</details>

<details>
<summary><strong>Overlays</strong></summary>

- Dunmer Overlays for RaceMenu
- Wounds - Overlays For RaceMenu
- Wounds - Overlays Applied

</details>

<details>
<summary><strong>Argonian</strong></summary>

- Kabu's Argonian Fins
- Absurdly High Resolution Argonians
- Better Claws and Gauntlets SSE
- Better Claws And Gauntlets - CBBE Bodyslide Conversion

</details>

<details>
<summary><strong>Character Presets</strong></summary>

- Vanilla plus presets
- Vanilla plus presets 2

</details>

## 710 Armor

- Improved Closefaced Helmets
- Improved Closefaced Helmets - Fixes (Mesh Only)
- Improved Closefaced Helmets (ICH) - SkyPatched
- Creation Club Open Helmets
- Creation Club Open Helmets 2.0 - Patches
- Dynamic Lowered Hoods
  - Comments: `Has patches for Armor And Clothes Expansion, Northborn Fur Hoods`
- Steel Plate Armors
- Common Clothes and Armors
- Armor Variants Expansion
- Armor Variants Expansion - Improved closefaced helmets Add-on
- Nord Raven Battle Armor
- Nordic Leather Armor
- Mercenary Light Iron Armor
- Mantle of the Silver Hand
  - Comments: `Oldrim ported, saved in CK and run through CAO. Removed NPC records`
- Silver Armor SE
- Silver Armor SE - My version SE by Xtudo
- Silver Armor SE - Equipment Toggle 2 - Patch - by Xtudo
- Silver Armor SE - Shinny Metal Patch ALT- by Xtudo
- Studded Heavy Armor - Standalone
## 730 Clothes

- Face Masks of Skyrim
- Face Masks of Skyrim HD De-Saturated
- Face Masks of Skyrim - Crafting Only
- Usable Skyrim Bandages

<details>
<summary><strong>Cloaks</strong></summary>

- Winter Is Coming - Cloaks - Craft Only
- Cloaks and Capes - FSMP - Craft Only
- Pelts 'o' Plenty - Fur Pelt Cloaks
- Pelts 'o' Plenty - Fur Pelt Cloaks - Survival Fix
- Blanket Scarf Earth Tones Edition
- Northborn Fur Hoods

</details>

## 720 Weapons

- New Armory Series - Argonian Weapons
- Reforging - To the Masses (Weapons Expansion)
- Reforging - To The Masses - Weapon Balance Patch
- Reforging - To the Masses - Tempering Fixes
- Silverthorn Weaponry
- Silverthorn Weaponry - Rebalance - Patch
  - Notes:
    - `Rebalances Steelthorn and Silverthorn equipment to approximately Glass-tier performance, reducing their original Ebony-tier weapon damage. Both weapon families retain identical base damage, while Silverthorn weapons receive a higher monetary value (+500 gold, with an additional +200 gold for two-handed weapons) to reflect their rarity and specialized silver properties. Adjusts heavy and light shield armor ratings to 30 and 27 respectively, down from the original 32 and 24, while preserving their distinct armor classes, weights, and material identities. Existing silver-related`
- Lunar Weapon Replacers - Replacer
## 750 Leveling

- Experience
- Experience - MCM
- Skyrim Skill Uncapper for SE and AE
  - Comments: `bUsePCLevelSkillExpMults = false, SkillExpGainMults all to 0.0`
- Leveling Freedom

<details>
<summary><strong>Perks</strong></summary>

- Master of One - A Double-Edged Perk Overhaul

</details>

## 800 Movement

- True Directional Movement
- SkyParkour v3 - Procedural Parkour and Climbing Framework (SPPF)
- Better Jumping SE
- StepUpOnto SKSE

## 810 Combat

- Precision
- Precision - Ancestries Tweaks TOML
  - Comments: `Removes all block/bash entries from the precision_base.toml. Fixes bashes not connecting in first person.`
- Precision Creatures
- Standing Stealth
- Blade and Blunt - A Combat Overhaul
  - Comments: `Minor Conflict currently with Faster Blocking Movements, Injuries = false`
- Simple Dual Sheath
  - Comments: `[ShieldOnBack] Flags=Player`
- Death Drop Overhaul
- Unpoisoned Blocking
- Wounds
- Scorched - Burn Scars with NPC Reactions
- Wounds Addon Patch 2.02
  - Comments: `Should overwrite Scorched`
- Wounds Addon 2.02 - Alduin's Bane Merge [SCRIPT]

<details>
<summary><strong>Archery</strong></summary>

- Broken Feathers (Full Skyrim Arrow Pack)
- Ricochet - Arrow Physics Framework
- Ricochet - Arrow Physics Framework MCM
- Bows Can Break
- Smooth Arrow Trails and Fixes
- Arrow Limiter SSE
- Arrow Limiter SSE - Script Fixes
- Unequip Quiver NG
- NPCs Learn to Aim (Skill-Based Aiming)

</details>

<details>
<summary><strong>Dismemberment & Gore</strong></summary>

- Next-Gen Decapitations
- Sanguine Symphony

</details>

<details>
<summary><strong>Combat Features</strong></summary>

- Enemy Friendly Fire
- Simple Offence Suppression

</details>

<details>
<summary><strong>Blocking and Parry</strong></summary>

- Wider Block Angle
  - Comments: `fCombatHitConeAngle = 55, fCombatBlockAttackStrikeAngleMult = 4`
- Player Stagger with Cooldown
- Dual Wield Parrying
- Parrying RPG
- Engaging Combat - Keep Combat Dynamic at Higher Levels
- Maxsu Block Overhaul
- Dynamic Block Hit
- Shield debuff

</details>

<details>
<summary><strong>Spawning and Encounter Zones</strong></summary>

- Ultimate Automated Encounter Zones Patcher - Easy

</details>

<details>
<summary><strong>Shouts</strong></summary>

- Shout Progression
- Shout Progression - MCM Menu

</details>

## 820 Magic

- Mysticism - A Magic Overhaul
- Immersive Spell Learning - DESTified
- Use Telekinesis on Traps
- Curse of the Firmament
- Elemental Weathers LITE
- Lost Grimoire SSE
- Lost Grimoire SSE - Patch - CC Staves
- Armor Affects Casting
## 830 Economy

- SV Mods Menu SE - Crimes Spells and Followers
  - Comments: `Includes Skyrim Souls Fix`
- Simple Taxes SE
- Dynamic Mercenary Fees
## 840 Camera

- Cinematic Conversation Camera
- No Furniture Camera
- First Person (FP) Camera Settle - SKSE
- First Person (FP) Inertia - SKSE
## 850 Immersion

- Alternate Perspective - Alternate Start
- Alternate Perspective - Voiced Addon
- Adventurer's Start - An Alternate Perspective Addon
- Alternate Perspective - OSHS - Patch
- AI Overhaul SSE
- AI Overhaul SSE - SPIDified
- AI Overhaul SSE SkyPatcher Patch
- Creature Size Variants SE
- Tamrielic Names - NND
- Skyrim Souls RE - Unpaused Menus
  - Notes:
    - `[UNPAUSED_MENUS]`
    - `bBarterMenu = true`
    - `bBookMenu = true`
    - `bConsole = false`
    - `bContainerMenu = true`
    - `bFavoritesMenu = true`
    - `bGiftMenu = true`
    - `bInventoryMenu = true`
    - `bJournalMenu = false`
    - `bLevelUpMenu = true`
    - `bLockpickingMenu = true`
    - `bMagicMenu = true`
    - `bMapMenu = true`
    - `bMessageBoxMenu = true`
    - `bModManagerMenu = false`
    - `bSleepWaitMenu = false`
    - `bStatsMenu = true`
    - `bTrainingMenu = true`
    - `bTutorialMenu = true`
    - `bTweenMenu = true`
    - `bCustomMenu = false`
    - `bQuestJournalOverhaul_QuestMenu = true`
    - `bDragonbornsBestiary_BestiaryMenu = true`
- Dynamic Footprins - Fantasia Color Palette
- Realistic Usable Lanterns
- Producers of Skyrim - Farmers Miners Fishermen Are Vendors
- Absorb Dragon Soul Lesser Power
  - Comments: `Changes ADSLP_MGEF_AbsorbScript`
- Skyrim Reputation
- Skyrim Reputation - Fixed and Patched
- Skyrim Reputation Improved
- Equipment Durability System NG
- Shame of Skyrim
- Fully Harvest Hanging Carcasses and Coin Purses
- Dirt and Blood - Dynamic Visual Effects
- Dirt and Blood HD Retexture
- Winding Mortality - Immersive Funerals

<details>
<summary><strong>NPC AI and Fixes</strong></summary>

- Respect for the Legate
- The Clever Prisoner
- Imperial Thalmor Stormcloak Patrols Fixes
  - Comments: `Needs to overwrite Skyrim Souls`
- Neutral Whiterun Guards
- NPC Loots in Combat
- NPCs Ain't Hachikos
- Suspicious City Guards
- Follower Death and Injury Chance - Followers Can Die
- Immersive Rejections for Interesting NPCs (3DNPC)
- Dragons Fall Down - Immersive Airborne Death
  - Comments: `DISTR.ini replaced by Essential Dragons Exclusion. Recheck after updates.`
- Dragons Fall Down - Essential Dragons Exclusion
  - Comments: `Excludes Vahlokmir and Odahviing from Dragons Fall Down. Must overwrite its DISTR.ini.`

</details>

<details>
<summary><strong>Stealth</strong></summary>

- Just My Imagination - Sneak Detection Overhaul
- Take a Peek - New Stealth Mechanic
- Take a Peek - New Stealth Mechanic - Settings Loader
- Honor the Dead - Looting corpses is a crime old

</details>

<details>
<summary><strong>Jobs and Work</strong></summary>

- Andrealletius' Jobs Overhaul (AJO)
- Simple Farming Overhaul

</details>

<details>
<summary><strong>Lockpicking and Locks</strong></summary>

- Locks Are Just Locked
- No Lockpick Activate (SKSE) - Updated
- Block or Lock Doors and Gates
- Broken Picks
- Timed Lockpicking
- Timed Lockpicking and Pickpocketing - Visualized
- Security Overhaul SKSE - Regional Locks
- Security Overhaul SKSE - Lock Add-ons
- Security Overhaul SKSE - Lock Variations

</details>

<details>
<summary><strong>Effects and Shaders</strong></summary>

- Soaking Wet - Character Wetness Effect
- R.A.S.S. Rain Ash And Snow Shaders - Wet Frost Cold Dust [AUDIT]
- R.A.S.S - ToosTruus Choice

</details>

<details>
<summary><strong>Hunting and Fishing</strong></summary>

- Simple Hunting Overhaul
  - Comments: `Minor cell conflict with Lighting template, Use ICC - Simple Hunting Overhaul IED Preset`
- Simple Hunting Overhaul - Wolves of Cyrodiil - Patch
- U Can't Touch Fish - Chance Edition
- U Can't Touch Fish - Immersive Interactions

</details>

<details>
<summary><strong>Equipment Displays</strong></summary>

- Immersive Equipment Displays
- Missile's IED Preset - Immersive Equipment Displays

</details>

<details>
<summary><strong>Alchemy and Crafting</strong></summary>

- Apothecary - An Alchemy Overhaul
- Crafting Requires Tools Redone
- Crafting Requires Tools - Extended
- Hammer and Whetstone - Portable Tempering
- Alchemy Requires Bottles Redux
- Addons for Alchemy Requires Bottles Redux - Venom Requires Empty Bottles
- Venom Requires Empty Bottles - Script Fixes
- Alchemy Requires Bottles Redux - Empty Potion - Patch
- Alchemy Requires Bottles - Empty Potions at the Alchemy Lab
- ARBR Empty Potion Limiter
- Alchemical Appraisal Services
- Potion Mixer
- Potion Mixer - No XP - Patch

</details>

<details>
<summary><strong>Ghost Related</strong></summary>

- Lore Friendly Ghosts
- CC - Ghost Shader - Philter of the Phantom

</details>

<details>
<summary><strong>Quest Timing and Delay</strong></summary>

- Timing is Everything SE
- Timing Is Everything - Immersive World Encounters - Patch

</details>

<details>
<summary><strong>Camping</strong></summary>

- Campfire - Complete Camping System
  - Comments: `Disable Cooking animations`
- Campfire - Script Optimization [SCRIPT]
- Campfire - Hotkey modded menu fix [SCRIPT]
- Campfire - Dynamic Activation Key
- Campfire - Usable Unlit Campfires Addon
- Campfire - Collectable Deadwood and Branches [BOS]
- Campfire - Dynamic Collisions
- Frostfall - Hypothermia Camping Survival
- Frostfall - Spell Monitor Optimized [SCRIPT]
- Frostfall - Accessory warmth and coverage fix [SCRIPT]
- Campfire and Frostfall - Unofficial SSE Update
- The Pigeon's Nest - Assortment of small mods - SOTW Gather Branches

</details>

<details>
<summary><strong>Encounters</strong></summary>

- City Bag Checks
- SRE - Strange Random Encounters
- Extended Encounters
- Immersive World Encounters SE
- Immersive World Encounters SE - Script Fixes
- Immersive World Encounters - USSEP - Patch
- Immersive World Encounters - Alternative Perspective - Patch

</details>

<details>
<summary><strong>Travelling and Carriage</strong></summary>

- Wait Carriage in Inns - Fast Travel Improvement

</details>

<details>
<summary><strong>Economy</strong></summary>

- C.O.I.N. - Coins of Interesting Nature
- C.O.I.N. - Treasury Exchange
- Improved Innkeepers

</details>

<details>
<summary><strong>Traps</strong></summary>

- Improved Traps - Dangerous
- Poisonous Bear Traps
- Poisonous Bear Traps - Improved Traps - Patch
- Disarming Traps Is Dangerous
- Skills of the Wild - Craftable Bear Traps

</details>

<details>
<summary><strong>Survival</strong></summary>

- SunHelm Survival and needs
- SunHelm - Eating Animations patch - Waterskins and Water Bottles (ESL)
- Stress and Fear - A Dynamic Sanity System
- Wet and Cold SE
- Diseased Remastered and Extended SSE - Diseases System Overhaul
- Diseased Remastered and Extended SSE - Diseases System Overhaul - Script Fixes
- Diseased Remastered and Extended SSE - Diseases System Overhaul - Hoskopes Hardcore - Patch

</details>

<details>
<summary><strong>Immersive Mechanics</strong></summary>

- Dynamic Things Alternative - Base Object Swapper
  - Comments: `Mead Barrel swap is disabled, since Interior Diversity does mead barrel swaps`
- Helmet Toggle 2
- Take a Nap - Sleep on Chairs
- Sleeping In Bed - Take A Nap - Furniture Pose Fix
- Grab and Eat - Eat directly from harvestable flora
- Simply Knock SE
- Dragon Wall Wisdom - Readable Dragon Walls
- BA Bard Songs
- Skyrim's Got Talent - Improve As a Bard
- Autographs (Of Skyrim)
- Lock Bashing

</details>

<details>
<summary><strong>Crime</strong></summary>

- Turn in Contraband
- Contraband Confiscation
  - Comments: `Added Lockpicks to the Contraband FLM list`
- Contraband Confiscation - USSEP Patch
- Contraband Confiscation - Script Fixes
- Crime Bounty Decay SE

</details>

<details>
<summary><strong>Fishing</strong></summary>

- Simple Fishing Overhaul - Animations and Improved Quest Dialogue
  - Comments: `Load before Immersive Fishing`
  - Notes: `Keep the ESP enabled: Immersive Fishing's script and OAR animations use its globals. Its fishing system script is meant to be overridden by Immersive Fishing.`
- Immersive Fishing
  - Comments: `Load after Simple Fishing Overhaul and Fish Anywhere`
  - Notes: `Its ccbgssse001_fishingsystemscript must win over Simple Fishing Overhaul's: it builds on SFO and reads SFO's globals. Its FishAnywhereAliasScript must win over Fish Anywhere's: it's the same script with Fishing Extension Framework support added.`
- Fish Anywhere With Water
  - Comments: `Load before Immersive Fishing`
  - Notes: `Its loose ccbgssse001_fishingactscript overrides Streamlined Fishing's (BSA). Immersive Fishing replaces its FishAnywhereAliasScript.`
- Streamlined Fishing
- Streamlined Fishing - Fish Anywhere - Merge Script

</details>

## 860 Animation

- Pristine Vanilla Movement
- Immersive Interactions - Animated Actions
- Immersive Interactions - Integration Patch
- Immersive Interactions - Eating ingredients and apply poison animations
- Just Knock - Simply Knock Tweaks and Patches
  - Notes:
    - `DAK and Take a Peek integration for Simply Knock. Uses Papyrus Extender instead of the original Simply Knock DLL. Intentionally overwrites scripts from Immersive Interactions and First Person Interactions for keyholder compatibility. Keep below both mods in MO2's left pane.`
- First Person Interactions
  - Comments: `Override Immersive Interactions`
- First Person Stagger Animation Remade
- JellyFishFP Movement Remake (1st person animations series)
- JellyFishFP Torch (1st person animations series)
- Jump Behavior Overhaul
- Dova Jump
- Left Hand Equipment Overhaul
- Fishermen Fish
  - Comments: `Patches: Whispers of the depths, Thuldors Ivarstead, JK's Skyrim, Shadows Over Illinalta. Should load after AI Overhaul Fishing Addon and don't patch this!`
- Ultimate Animated Potions NG
- Medieval Potions - UAPNG Patch
- Look Around - Searching Animations For NPCs
- Arm Movement Animations (OAR)
- Lively cart driver animation replacer
- Smooth Sneak Transitions - Adaptive Crouch Animation

<details>
<summary><strong>IED</strong></summary>

- Weapon Styles - Draw-Sheathe animations for IED
  - Notes:
    - How to separate Greatswords from Battleaxes/Warhammers: Check this [article](https://www.nexusmods.com/skyrimspecialedition/articles/4604).
    - How to separate Spears/Javelins from One-handed Swords: Check this [article](https://www.nexusmods.com/skyrimspecialedition/articles/5284).
    - How to place quiver at back hip: Check this [article](https://www.nexusmods.com/skyrimspecialedition/articles/4785).
    - How to place maces at back, swords at back hip, shield on hand: Check this [mod](https://www.nexusmods.com/skyrimspecialedition/mods/92244).
- Open Animation Replacer - IED Conditions
- The Pigeon's Nest - Assortment of small mods - Wounds Splinted Limbs IED

</details>

<details>
<summary><strong>Animation Tools</strong></summary>

- Animation Motion Revolution
- Behavior Data Injector
- Behavior Data Injector - Universal Support NG

</details>

<details>
<summary><strong>Animation Frameworks</strong></summary>

- Open Animation Replacer
- Pandora Behaviour Engine Plus
- State Behavior Framework (SBF)
- Offset Movement Animation - Modders Resource

</details>

<details>
<summary><strong>Animation Fixes</strong></summary>

- Animation Queue Fix
- Vanilla Eating Animation Fixes
- D13 Faster GET UP STAND UP
- 1st Person Equip Pitch Fix
- First-Person Motion Sickness Fix
- Barstool Exit Animation Fix
- Paired Animation Improvements
- Auto Skeleton Patch - Universal Behaviour Runtime
- Weapon Switch Animation Fix - Behavior Patch Version
- No More Swimming In Air - Fixed Floating SwimIdle
- First Person Animation Teleport Bug Fix
- Jump Slide Fix OAR
- Cross and Jab Speed fix
- No More Sliding Paws - Creature Idle Animation Fixes
- Dragon Priest Fix - Behaviour Overhaul
- Horse Behaviour Improvements
- Hammering Animation and Sound Fixes

</details>

<details>
<summary><strong>Weapon Animations</strong></summary>

- SIGMA - Dagger animations - High
- SIGMA - Shield animations
- SIGMA - Sword animations - Medium
- 1st Person Animations - Bow-Archery
- SIGMA - Waraxe animations - Low
- Weapon Switch Animations Complete
- Immersive Equipping Animations
- First Person Animations - For some mods

</details>

<details>
<summary><strong>Swimming Animations</strong></summary>

- Simple Diving System (SDS) - Dive Into Water Animations
- Swimming Extensions - Swimming Overhaul (Svimex)

</details>

<details>
<summary><strong>Hunting Animations</strong></summary>

- Carry Your Carcasses
- Immerive Carcass Carrying - Simple Hunting Overhaul
  - Comments: `Use ICC - Simple Hunting Overhaul IED Preset`
- Immersive Hunting Animations

</details>

<details>
<summary><strong>Death Animations</strong></summary>

- Guaranteed Death Animations
- UNDERDOG Death Animations

</details>

<details>
<summary><strong>Survival Animations</strong></summary>

- Campfire Animations
- Igniting Animation for Campfire
- Wounds - Injury animations

</details>

<details>
<summary><strong>Idle Animations</strong></summary>

- NPC Animation Remix (OAR)
- Gesture Animation Remix (OAR)

</details>

<details>
<summary><strong>Eating Animations</strong></summary>

- Eating Animations and Sounds SE
- Eating Animations - Fishing Patch
- Eating Animations and Sounds - First Person Patch
- HSF BOS Tankards - Eating Animations and Sounds - Tankard Style 01
- Eating Animations - Patch Collection
- Eating Animations - Medieval Spirits patch

</details>

<details>
<summary><strong>Enemy Animations</strong></summary>

- Draugr One-handed Attack Animation
- Draugr Greatsword Animation
- DCA - Dragon Combat Animations
- Dragon Random Stagger Animation

</details>

## 870 Loot

- Weapon Armor Attribute Tweaks
- Weapon Armor Attribute Tweaks - TRD - Patch
- Open World Loot - Encounter Zone and Loot Overhaul
  - Comments: `Added: Relev, Delev bash tags`
- Open World Loot - Reforging - To the Masses - Patch
- Open World Loot - ARBR - Patch
- Open World Loot - Heritage Enemies 2 - Patch
- Open World Loot - C.O.I.N - Patch
- Open World Loot - Steel Plate Armors - Patch
- Open World Loot - AVE and Common Clothes and Armors - Patch
- Open World Loot - Nord Raven Battlemage Armor - Patch
- Open World Loot - Silverthorn Weaponry - Patch
- Open World Loot - Nordic Leather Armor - Patch
- Open World Loot - Mercenary Light Armor - Patch
- Open World Loot - Mantle OF The Silver Hand - Patch
- Open World Loot - Silver Hand Equipment - Patch

<details>
<summary><strong>Loot Reduction and Rarity</strong></summary>

- Scarcity SE - Less Loot Mod
  - Comments: `Removed LeveledLists`
- Scarcity SE - Less Loot Mod - SkyPatcher
- Lowered Loot - [Skypatcher]
- Rare Spell Tomes [SkyPatcher] [DEV]
  - Comments: `Makes spell tomes more rare`
- Goods of Ill Repute [SkyPatcher] [DEV]
  - Comments: `Removes lockpicks from normal merchants, removes skooma and moonsugar from normal merchants`
- Remedies Of Repute [SkyPatcher] [DEV]
  - Comments: `Removes cure disease from general merchants`
- Riches Of Repute [Skypatcher] [DEV]

</details>

## 880 NPC

- Interesting NPCs SE (3DNPC)
- Interesting NPCs (3DNPC) Script Fixes
- Interesting NPCs (3DNPC) - Patch Collection
- Interesting NPCs - Quest Requirement Tweaks
- Interesting NPCs - More Immersive Edition and Bug Fix 1.4
- Interesting Follower Requirements for Interesting NPCs

## 885 NPC Appearance Overhauls

- 3DNPC Followers Reimagined - Tragedian's Interesting NPCs

## 890 Quests, Missives and Bounties

- Missives
- Missives - Notes Retexture
- Missives - Voice and Quest Expansion
- Missives - Worldspace Additions
- Missives - Worldspace Additions (Solstheim) - Notes Retexture Patch
- Headhunter - Bounties Redone
- A Lovely Letter Alternate Routes
  - Comments: `Reverts AI Overhaul flags but that's probably okay`
- Andrealletius Harder Quests
- Forgemaster's Fingers Quest for Orcs and Blood-Kin
- Whispers of the Depths - Quest Mod
- Why I Came to Skyrim - Origin Stories
- Heart of the Reach
- Quests Are In Skyrim
- Arvels Folly
- The Last Bite - Fishing Quest Mod
## 900 Weather

- NAT.ENB III - Natural and Atmospheric Tamriel
  - Comments: `Fireplaces deleted caused conflicts with Embers`
- Dawnfire NAT3 ENB - Reborn
- Moons And Stars - Sky Overhaul SKSE
- Twilight
- Rain Splashes
- Rain Splashes - Reduced Splash Brightness Patch
- Splashes of Storms
  - Comments: `Disable ripples, they look bad and small area.`
- Rudy fix for Splashes of Storms and ENB
- Storm Lightning (Minty Lightning 2019)
- Phenderix Weather Changer
## 910 Music and Sound

- Audio Overhaul for Skyrim SE
- Audio Overhaul - Crackling Fire - Patch
- Reverb Interior Sounds Expansion (SRD - Rain Thunder Ambience - Fixes)
- Audio Occlusion

<details>
<summary><strong>Music Related</strong></summary>

- Personal Music Framework
- Random Main Menu Music

</details>

<details>
<summary><strong>Magic Related</strong></summary>

- RUPTURE - Enhanced Destruction Magic Sounds

</details>

<details>
<summary><strong>SFX</strong></summary>

- Crackling Fire
- Store Entrance Doorbells
- Thunder Sounds - WiZkiD Mix -
- A Bow's Whisper - Bow sound overhaul
  - Comments: `Wins AOS`

</details>

<details>
<summary><strong>Actor Related</strong></summary>

- Spiders Don't Breathe
- Quieter Skeever Breathing
- Insectoid - Chaurus Sounds Rework
- Skeletons don't breathe
- Wheezing Draugr

</details>

<details>
<summary><strong>Dialogue and Speech</strong></summary>

- Bandit Lines Expansion
- Bandit Lines Expansion - Dark Elf Voices For Bandits
- Echoes of Oblivion
- Brawl Lines Expansion and Fixes
- Smoothing of Splices
- Carriages and Stables Dialogue Bundle
- Lastwords - Dying Lines Expansion - 15% Chance

</details>

## 920 Priority Mesh Overrides

- DUST By Ramccoid
- Interior and Dungeon Fog Remover
- Rudy fix for Smoke
- SLOPPY Spider Webs 2K
- OIL by Ramccoid 2K
- Torch Permanent Redone 2K
## 930 Environment and World Additions

- Ships On The Horizon
## 960 Skin

- CoMAP - Common Marker Addon Project
- Custom Map Markers for Traditional Skyrim and Solstheim Paper Maps
  - Comments: `Using only player marker`
- Skills of the Wild - New Campfire Survival Skill Trees
  - Comments: `Skill of the wild loaded here to overwrite Norden, this way player marker is not visible, when game starts, disabled chaurus mesh`
- Skills of the Wild - Reskin Skill Tree
- Vel'dun UI
- Vel'dun UI Patches
- Vel'dun UI Overhauls
- Vel'dun - Favorite Wheel Theme
- Vel'dun UI Settings - Tweak your settings here
  - Comments: `This is so that Ve'dun updates won't wipe your preferred settings, global fontfconfig, Equipment Durability SkyUI`
## 970 LODs

<details>
<summary><strong>DynDOLOD</strong></summary>

- DynDOLOD Resources SE 3
- LOD Model Library for DynDOLOD
- DynDOLOD DLL NG
- Witchy Wilderness - DynDOLOD LOD Fix

</details>

<details>
<summary><strong>DynDOLOD Overrides</strong></summary>

- Rudy HQ - More dramatic Red Mountain Volcano Plume
- Gleaming Glaciers - LOD

</details>

<details>
<summary><strong>Pre-LOD Generated Patches</strong></summary>

- Landscape Fixer
- TreeLODGen Output
- PGPatcher Output

</details>

<details>
<summary><strong>Generated Output - xLODGen</strong></summary>

- xLODGen Terrain Output - Baseline v1

</details>

<details>
<summary><strong>Generated Output - Grass Cache</strong></summary>

- Grass Cache Output
- Grass Cache Ini

</details>

<details>
<summary><strong>Generated Output - TexGen</strong></summary>

- TexGen Output - Baseline v1

</details>

<details>
<summary><strong>Generated Output - DynDOLOD</strong></summary>

- DynDOLOD Output - Baseline v1

</details>

## 980 Maps

- Flat World Map Framework (FWMF)

<details>
<summary><strong>Map Textures</strong></summary>

- Skyrim and Solstheim Paper Maps by Mirhayasu for FWMF
- Wooden background for Flat World Map Framework

</details>

## 985 Script & Runtime Overrides

- PapyrusUtil SE - Modders Scripting Utility Functions
- Paper UI Sounds for Skyrim
- CC Plugins Universal Start Fix
- Clever Prisoner - Skyrim Souls - ITSPF - Compatibility Script
- WIDeadBodyCleanupScript Crash Fix
- SCROTE Scripts - Low Risk
  - Comments: `Scripts Carefully Reworked Optimized and Tactfully Enhanced (SCROTE) - Low Risk Scripts seperated`
- Keyword Patch Collection

## DEV Development

- Papyrus Debug Mode
  - Comments: `Enable for Papyrus Logs`
- sse-earned-mastery
- Skyrim Arrow Overhaul Test
- GripBreaker
- Respite
- By The Order Of Jarl
- Call and Deliver
- Wildlife Impact
- Bash Proof Power Attacks
- Beneath The Bleak Falls Tower
- Tides Of Tamriel
