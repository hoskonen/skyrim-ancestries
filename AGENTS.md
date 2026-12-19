# Skyrim Ancestries

This repository documents my Skyrim mod list.

## Source of truth

The live Mod Organizer 2 installation is authoritative.

`state/modlist.txt`, `state/plugins.txt`, `state/loadorder.txt`,
`state/comments-notes.md`, and `state/project-status.md` are synchronized
snapshots of MO2 state.
Do not modify them unless explicitly asked.

## Documentation

Maintain:

- `README.md` — repository front page and human-readable overview of the installed mod list.
- `docs/diary.md` — chronological record of changes, testing and observations.
- `docs/testing.md` — in-game tests still to do, grouped by place. Passed tests move to the diary.

When I tell you that I installed, removed, configured or tested something,
update the appropriate documentation.

Use information from `state/modlist.txt` when checking which mods are installed.

Organize installed mods in `README.md` to mirror the actual MO2 left-pane
section order from `state/modlist.txt`. The README always follows MO2: when
they differ, update the README, never the MO2 setup.

Main separators have an ID prefix, such as `800 ___ MOVEMENT ___separator` or
`DEV ___ DEVELOPMENT ___separator`. Render each as a `##` heading with its ID,
for example `## 800 Movement` and `## DEV Development`.

Sub-separators are named like `Animation Tools_separator` and belong to the
main separator above them in the left pane. Render them in `README.md` as
collapsed `<details>` sections with a `<summary>` using the exact MO2 name,
underneath their parent main section:

`<details>`
`<summary><strong>Animation Tools</strong></summary>`

Do not collapse main sections or turn sub-separators into independent top-level
README sections. Omit sections that contain no listed mods, such as
`950 Overwrite Mods` (only `[O]` mods) and the empty status separator.

Mods between separators belong to the currently active main/sub-section
according to `state/modlist.txt`. Preserve MO2 ordering in `README.md`.
For mod entries within a section or sub-section, mirror the MO2 left-pane order;
do not use right-pane plugin order. If `state/modlist.txt` presents a group in
bottom-to-top order before its separator, reverse that group for README output.

Do not invent test results, compatibility conclusions or configuration choices.

Do not mark something as tested unless I explicitly say that I tested it.

Metadata tags in MO2 mod names are intentional searchable metadata, not part of
the mod's actual title. Preserve them in synchronized state; do not remove or
rename them.

- `[SKSE]` means an SKSE-based or SKSE-requiring mod.
- `[FOMOD]` means the mod has a FOMOD installer with selectable options or patches.
- `[O]` means a generated-output or override-container mod. Treat these as
  implementation/maintenance containers, not normal user-facing mods.
- `[SkyPatcher]` Skypatcher mod
- `[DEV]` mod being developed
- `[H]` mod has files that has been set to hidden
- `[LODS]` DynDoLod meshes
- `[OWLPATCH]` marks an Open World Loot compatibility or distribution patch.
  It may be placed in the MO2 mod name or Comments field.
- Also in use, meaning not yet documented: `[SCRIPT]`, `[BOS]`, `[SPID]`,
  `[AUDIT]`, `[KIDFLM]`, `[Meshes]`. Preserve them like the others.
  `[Skypatcher]` and `[SkyPatcher]` both occur; keep whichever MO2 uses.

In the README mod list, display names omit `[SKSE]`, `[FOMOD]`, `[O]` and
`[OWLPATCH]`; keep other tags as they appear in MO2.

Near the top of `README.md`, maintain a concise generated summary block:

All three lists follow MO2 left-pane order.

- `## Being Developed` lists enabled non-`[O]` mods tagged `[DEV]`.
- `## Patches Created` lists enabled non-`[O]` mods whose MO2 Comments field
  contains `[PATCH]` (case-insensitive).
- `## Open World Loot Patches` lists enabled non-`[O]` mods whose name or MO2
  Comments field contains `[OWLPATCH]`. When a tagged mod has additional MO2
  Comment or Notes text, show it as a nested inline-code detail describing the
  patch's distribution or behavior.

If a listed mod has an MO2 comment, include it after the mod name as inline
code. Treat `[PATCH]` and `[OWLPATCH]` as hidden metadata: remove the markers
from all README output. If nothing remains after removing them, show only the
mod name. Preserve visible metadata tags such as `[SkyPatcher]` and `[DEV]` in
this summary.

For `[O]` mods:

- do not list them in the main README mod list unless explicitly asked;
- do not infer gameplay functionality from them;
- they may still be mentioned in the diary when created, rebuilt, or relevant to troubleshooting.

As an explicit exception, list enabled `[O]` mods under the `970 LODs`
`Pre-LOD Generated Patches` subsection. Continue to omit disabled entries.

When referring to the actual mod name in prose, metadata tags may be omitted
unless they are relevant.

During sync, export only non-empty MO2 `comments` and `notes` fields from
installed mod `meta.ini` files into `state/comments-notes.md`. Do not export
Nexus descriptions or unrelated metadata. (The sync script reads enabled mods
only.) README entries for listed mods include every exported comment and note,
matching the current MO2 text: treat comments as concise mod context and notes as
installation/technical reminders. Preserve uncertainty and intent from the
original notes; do not embellish or invent details. Blank fields should produce
no README output. Format README comment/note values as inline code.
If MO2 rich-text notes contain links, render those links as normal Markdown
links in `README.md` while preserving the note's intent.

## Style

Keep documentation concise and practical.

Do not turn routine mod installations into lengthy descriptions.

When asked to "sync", "update" always keep README.md and Diary.md in sync, especially important that diary has exact dates of the edits listed.

## Conventions

"Sync" and "update" mean the same full workflow:

1. Run `tools/sync-mo2.ps1` (state files and managed README blocks).
2. Review `git diff state/` for added, removed, enabled, disabled, moved or
   renamed mods and separators, and changed comments/notes.
3. Update the rest of `README.md` to match the current MO2 content.
4. Run `tools/check-readme.ps1` (read-only) until it reports no differences.
5. Add a concise entry under today's date in `docs/diary.md`.

When syncing, update `state/modlist.txt`, `state/plugins.txt`,
`state/loadorder.txt`, `state/comments-notes.md`, `README.md`, and
`docs/diary.md`.
Diary date headings may include the enabled listed mod count.
Exclude `[O]`, separators, DLC lines, and Creation Club detail lines from that count.

## Git

Prefer small commits representing logical changes to the mod list.

## Tools
When I ask to sync or refresh the MO2 state, run `tools/sync-mo2.ps1`.
The full sync workflow is the `sync` skill (`/sync`). The VS Code task
"Claude: Sync README" runs it headless with `claude -p`, allowing only the
sync commands and file edits.

`tools/esp/esp.py` (Python, read-only) answers plugin questions against the
live load order: which plugins touch a record and what each changed (`who`),
a record's subrecords (`dump`), EditorID search (`find`) and plugin details
(`info`). It also shows how a whole plugin fits the load order
(`conflicts`), including a plugin that isn't enabled yet, and what is placed
around a reference, a point or a plugin's objects in the world (`near`). See
`tools/esp/README.md`. The `investigate-record` and `check-new-mod` skills
(`.claude/skills/`) are the step-by-step workflows built on it.

Patch plugins are built with `tools/esp/patch.py`, from a short script in
`F:\ClaudeTemp\<topic>\`, and validated with `esp.py check`. Don't write
plugin bytes by hand. The output is a zip the user installs. The `build-patch`
skill is the workflow.

`tools/mods/modedit.py` backs up a mod before its files are edited in place
(required), compares and restores backups, and sets the comment or source URL
in `meta.ini` (no backup needed). Never write to the profile. See
`tools/mods/README.md`.

`tools/fps` shows what the SKSE plugins cost: a static scan for per-frame
hooks, and a CPU recording of the running game that the user starts as
administrator. See `tools/fps/README.md`.

`tools/logs/logs.py` (Python, read-only) summarises the game's logs: the last
session (`recent`), Crash Logger crash logs (`crash`), Papyrus errors grouped
by script (`papyrus`) and the SKSE loader and plugin logs (`skse`). DLLs and
FormIDs it finds are matched to MO2 mods and records through `tools/esp`. See
`tools/logs/README.md`. The `diagnose-crash` skill is the workflow built on it.

`tools/hooks/guard_paths.py` is a Claude Code hook, registered in the user's
Claude settings, that blocks writes into the main MO2 profile and into mods
without a fresh backup, and asks before writes on C:. See `tools/hooks/README.md`; run its test after
changing it.

`tools/check-readme.ps1` (VS Code task "Check README") is read-only. It
compares `README.md` with the synchronized state: listed-mod count, missing or
extra mods, section names and placement, left-pane order, comments/notes and
undocumented tags.

`tools/save-snapshot.ps1` lists the changes and asks before it stages
everything, commits and pushes. Run it only when I ask.

"Clean" tasks differ: the xLODGen and Grass Clean tasks empty the MO2 output
mod (destination); the DynDOLOD and TexGen Clean tasks empty the tool's
generated output folder (source).

`tools/sync-profile.ps1` (tasks "Preview CK Profile Sync" / "Apply CK Profile
Sync") rebuilds a sub-profile one way from the main `Ancestries` profile: same
mod order, enabled states and plugin order, then the rules in
`profile-rules/<Profile>.txt` (CK: disable SMP/HDT mods under
`700 CHARACTER / Hair`). The `Debug` profile (tasks "Preview/Apply Debug
Profile Sync") is an allowlist: `default: disabled`, then keep rules for the
base set (cleaned masters, SKSE essentials, debug tools, ENB). The task asks
for the mods to test (`-Test`), and the mods that provide their missing
masters are turned on automatically. Plugins outside mods (Bashed Patch,
Overwrite) whose masters are not active are turned off. Non-master needs
(Papyrus Extender, JContainers...) need `keep:` lines. `-SaveTo <folder>`
writes the result elsewhere for checking. It writes only that profile's `modlist.txt`,
`plugins.txt` and `loadorder.txt`, never the main profile. Apply refuses while
MO2 is running, asks first, and backs up to
`F:\Modding\Skyrim\Ancestries\profile-sync-backups\<Profile>\<timestamp>`.
Run Apply only when I ask.

Overwrite routing must use explicit approved mappings only. Unknown or ambiguous
MO2 overwrite contents must never be moved automatically.

Use `tools/copy-xlodgen-terrain-output.ps1` for xLODGen terrain output copying.
It copies `F:\Modding\Tools\xLODGen\OUTPUT` into the existing
`xLODGen Terrain Output - Baseline v1` MO2 mod. The destination must be emptied
before copying so old and new generated files are not mixed. After a successful
copy, the xLODGen source output folder is emptied so it is clean for the next
run.

Use `tools/copy-grass-cache-output.ps1` for grass cache output copying. It
copies `F:\Modding\Skyrim\Ancestries\overwrite\grass` into the existing
`Grass Cache Output` MO2 mod, replacing that mod's existing `grass` folder
first. Remove the source overwrite `grass` folder only after the copy succeeds.

Use `tools/copy-dyndolod-output.ps1` for DynDOLOD and TexGen output copying.
It copies the generated output into the existing baseline output MO2 mods:
`F:\Modding\Tools\DynDOLOD\DynDOLOD_Output` to
`DynDOLOD Output - Baseline v1`, and
`F:\Modding\Tools\DynDOLOD\TexGen_Output` to `TexGen Output - Baseline v1`.
The destination output mod must be emptied before copying so old and new
generated files are not mixed. The DynDOLOD and TexGen clean tasks empty the
generated output source folders so they are clean for the next run, not the MO2
output mods.

Use `tools/toggle-dyndolod-patches.ps1` to toggle `Synthesis.esp` and
`Bashed Patch, 0.esp` together between their normal names and MO2's
`.mohidden` names before and after DynDOLOD generation. Mixed or missing states
must block the toggle without changing either plugin.

`tools/toggle-outputs.ps1` (tasks "Disable Generated Outputs (before
patchers)" / "Enable Generated Outputs (to play)") turns the generated output
mods off and on in the Ancestries profile: `Landscape Fixer [O]`,
`TreeLODGen Output [O]`, `PGPatcher Output [O]`, `TexGen Output - Baseline v1`
and `DynDOLOD Output - Baseline v1` (list at the top of the script). Off removes
their plugins from `plugins.txt`/`loadorder.txt` and saves each one's position
to `profile-sync-backups\output-toggle\Ancestries-plugin-positions.json`; On
puts them back there, active. It refuses while MO2 runs, asks first and backs
up the three files. The user runs it; run it only when asked.

Use `tools/copy-autoseq-output.ps1` for AutoSEQ output. Preview checks for the
exact `AutoSEQ Output.zip` in the `AutoSEQ` mod. Apply validates and extracts
its `Seq` folder into the existing `AutoSeq [O]` mod, replacing only the old
`Seq` folder. Delete the source and destination ZIP copies only after a
successful extraction and replacement.

## Testing and issue tracking

`docs/testing.md` lists the in-game tests still to do; the `testing` skill
describes its format. Whenever a patch or fix is handed over, add its tests
there. When I report a result, move a passed test to the diary and mark a
failed one as failed. During sync, the script rebuilds the managed
"To Be Tested" block near the top of `README.md` from this file and from the
MO2 `[TEST]` notes below; do not edit the block by hand.

`Skyrim Ancestries - Testing & Issues` is a special MO2 placeholder mod used
for project status tracking. It is not a gameplay mod.
Do not list it as a normal README mod or include it in the listed mod count.

Its MO2 Notes field may contain these headings:

- `[CRITICAL]`
- `[TEST]`
- `[BROKEN]`
- `[TODO]`
- `[NOTE]`

During sync, preserve these notes in `state/comments-notes.md`.
During sync, also decode this exact mod's MO2 Qt rich-text HTML Notes field into
plain paragraph lines, parse the headings above, and write the structured result
to `state/project-status.md`.

Empty status categories are omitted from `state/project-status.md`. If all five
categories are empty, write `No active project status entries.` The sync process
also regenerates a managed project-status block near the top of `README.md` with
readable headings for populated categories (`[TEST]` entries go to the
"To Be Tested" block instead), so removed MO2 status entries do not
remain stale.

Do not invent, reclassify, resolve or remove entries unless explicitly asked.
