# Claude introduction task: Skyrim Ancestries

Open `F:\Modding\Skyrim\Ancestries-Codex` as the workspace. Read this task, `AGENTS.md`, `.vscode/tasks.json`, `README.md`, the latest entries of `docs/diary.md`, and the PowerShell scripts under `tools/` before acting. The existing repository is the handoff; do not rebuild it or assume this task supersedes `AGENTS.md`.

## First assignment: read-only audit

Do not edit files, run a sync, run an Apply/Clean/toggle task, commit, or push during this first assignment. Inspect the repository and report:

Check `git status` first. The worktree may contain uncommitted user or prior-agent changes; do not revert, overwrite, or commit them as part of this audit.

1. Your understanding of the data flow, documentation conventions, and what an ordinary conversational "update" entails.
2. Any discrepancy between `AGENTS.md`, the scripts, VS Code tasks, and current documentation. Distinguish an observed problem from a possible risk.
3. Whether a future update can be performed reliably and what validation you would use for MO2 left-pane order, enabled state, metadata, comments/notes, counts, and project status.
4. A short, prioritized list of improvements that reduce documentation overhead or prevent data loss. For each, state the benefit, risk, and whether it is worth doing now. Favor the existing lightweight workflow. Propose changes only; do not implement them until asked.

Do not infer mod compatibility, installation rationale, configuration, or gameplay test results. Ask before changing any live MO2 files or running a task with side effects.

## How this workspace works

- The live Mod Organizer 2 installation under `F:\Modding\Skyrim\Ancestries` is authoritative. The active profile is `F:\Modding\Skyrim\Ancestries\profiles\Ancestries`; installed mod folders are under `F:\Modding\Skyrim\Ancestries\mods`.
- `tools/sync-mo2.ps1` copies the profile's `modlist.txt`, `plugins.txt`, and `loadorder.txt` into `state/`. It scans enabled mod folders' `meta.ini` for non-empty Comments and Notes, writes `state/comments-notes.md`, parses the special `Skyrim Ancestries - Testing & Issues` mod's Qt-rich-text Notes into `state/project-status.md`, and regenerates the managed development/patch and project-status blocks near the top of `README.md`.
- These `state/` files are generated snapshots, not hand-maintained records. Preserve MO2 name tags there. Sync does **not** regenerate the full README mod list or the diary. On an "update", run the sync, reconcile the rest of `README.md` against the refreshed left pane, and add a concise entry under the actual current date in `docs/diary.md`.
- The README is the human-readable current list. It follows MO2's **left pane**, not right-pane plugin order. `modlist.txt` groups appear bottom-to-top before their separators; render them top-to-bottom. Main numeric separators are `##` headings; sub-separators are collapsed `<details>` within their parent section. Keep section order and enabled state exact.
- Exclude disabled mods, the project-status placeholder, DLC/Creation Club detail lines, and `[O]` output containers from the ordinary list and listed-mod count. Exception: enabled `[O]` entries in `970 LODs` / `Pre-LOD Generated Patches` are shown. Display names normally omit `[SKSE]`, `[FOMOD]`, `[O]`, and hidden `[OWLPATCH]` metadata; preserve other visible tags where applicable.
- The managed README summary lists enabled `[DEV]` mods, mods whose Comments contain `[PATCH]`, and mods whose name or Comments contain `[OWLPATCH]`. Strip hidden patch markers from displayed prose. Comments are context; Notes are technical reminders. Preserve their uncertainty and links without inventing conclusions.
- The special MO2 status mod recognizes `[CRITICAL]`, `[TEST]`, `[BROKEN]`, `[TODO]`, and `[NOTE]`. Empty categories are omitted; if all are empty, use the generated no-active-entries marker. Do not silently reclassify, resolve, or retain removed entries. A mod is not "tested" unless the user explicitly reports testing.
- `docs/skse-author-research.md` is separate research, not a basis for inferred compatibility claims. Prefer small logical Git commits; do not commit or push without a request.

## VS Code tasks (current `.vscode/tasks.json`)

| Task | Script / purpose |
| --- | --- |
| Sync MO2 | `sync-mo2.ps1`; generated snapshots and managed README blocks |
| Make MO2 Separator | `make-separator.ps1`; interactive main/sub separator text copied to clipboard |
| Preview MO2 Overwrite Sort | `sort-overwrite.ps1`; no file changes |
| Apply MO2 Overwrite Sort | `sort-overwrite.ps1 -Apply`; prompts before routing |
| Preview xLODGen Terrain Output Copy | `copy-xlodgen-terrain-output.ps1`; no file changes |
| Apply xLODGen Terrain Output Copy | Same script with `-Apply` |
| Clean xLODGen Terrain Output Target | Same script with `-Apply -CleanOnly` |
| Preview Grass Cache Output Copy | `copy-grass-cache-output.ps1`; no file changes |
| Apply Grass Cache Output Copy | Same script with `-Apply` |
| Clean Grass Cache Output Target | Same script with `-Apply -CleanOnly` |
| Preview DynDOLOD Output Copy | `copy-dyndolod-output.ps1 -Kind DynDOLOD` |
| Apply DynDOLOD Output Copy | Same script with `-Kind DynDOLOD -Apply` |
| Clean DynDOLOD Generated Output | Same script with `-Kind DynDOLOD -Apply -CleanOnly` |
| Preview TexGen Output Copy | `copy-dyndolod-output.ps1 -Kind TexGen` |
| Apply TexGen Output Copy | Same script with `-Kind TexGen -Apply` |
| Clean TexGen Generated Output | Same script with `-Kind TexGen -Apply -CleanOnly` |
| Toggle DynDOLOD Patch Plugins | `toggle-dyndolod-patches.ps1`; renames both plugin files to/from `.mohidden` |
| Preview AutoSEQ Output | `copy-autoseq-output.ps1`; checks for the exact ZIP |
| Apply AutoSEQ Output | Same script with `-Apply` |
| Save Modlist Snapshot | `save-snapshot.ps1`; stages **all** changes, commits with mod/plugin counts, then pushes |

Inspect the scripts for their actual prompts, guards, paths, and cleanup behavior before running any task. In particular, Preview is not Apply; Clean and toggle tasks affect live MO2/tool output; and Save Modlist Snapshot is a Git commit **and push**, not a filesystem backup.

## Output and overwrite workflows

- `sort-overwrite.ps1` uses explicit approved mappings, not guesses based on `[O]` names. It includes nested `SKSE\Plugins\IED` before the broader `SKSE` mapping; ShaderCache, MCM, KiLoader, NL_MCM, SSEEdit Backups/Cache, DIP/interface, CalienteTools, Viny Mods, SunHelm, FUCKs, KreatE, and AutoBlend also have mappings. Target mods must already exist. Unknown entries remain unmanaged. The script also has explicit cleanup rules for empty `INI Tweaks`/`ShaderCache` and Wrye Bash `Docs`; review these carefully in an audit.
- xLODGen source: `F:\Modding\Tools\xLODGen\OUTPUT`; destination: `mods\xLODGen Terrain Output - Baseline v1`. Apply clears the destination before copying and cleans the source after a successful copy. Its separate Clean task targets the destination.
- Grass cache source: `overwrite\grass`; destination: `mods\Grass Cache Output\grass`. Apply replaces that destination folder, then removes the source after a successful copy. Its separate Clean task targets the destination grass folder.
- DynDOLOD and TexGen sources in the script are `F:\Modding\Tools\DynDOLOD\DynDOLOD_Output` and `F:\Modding\Tools\DynDOLOD\TexGen_Output`; destinations are their respective `mods\... Output - Baseline v1` folders. Apply clears the selected destination before copying. The separate Clean tasks clear the **generated source** folders for the next run. Check documentation against the actual script paths rather than assuming they agree.
- The DynDOLOD patch toggle treats `Synthesis.esp` in `mods\Synthesis Builds [O]` and `Bashed Patch, 0.esp` in `overwrite` as a pair. It blocks mixed or missing states.
- AutoSEQ looks for `AutoSEQ Output.zip` in `mods\AutoSEQ`, extracts its `Seq` folder into `mods\AutoSeq [O]`, replaces only the old `Seq`, and removes ZIP copies only after success.

For this first audit, report findings and proposed improvements only. The user values low documentation overhead and deliberate, incremental tooling. Do not introduce databases, broad automation, or new tracking systems merely because they are possible.
