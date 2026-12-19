---
name: sync
description: Sync (update) the Ancestries documentation with the live MO2 setup — run sync-mo2.ps1, reconcile README.md with the MO2 left pane, comments and notes, confirm with check-readme.ps1, and add a dated docs/diary.md entry. Use when the user says "sync", "update the readme", "sync ancestries", or runs the "Claude: Sync README" VS Code task.
---

# Sync the README with MO2

MO2 is always right. This workflow only edits the repository's documentation
(`README.md`, `docs/diary.md`, `docs/testing.md`, `state/*` via the script). Never touch mods,
plugins, the profile or MO2 settings, and do not commit.

Run shell commands with the Bash tool, using exactly the command lines shown
here. The VS Code task "Claude: Sync README" runs this skill headless and
allows only these commands, plus reading and editing files.

## 1. Snapshot

```powershell
powershell -ExecutionPolicy Bypass -File tools/sync-mo2.ps1
git diff --stat
git diff state/modlist.txt state/plugins.txt state/comments-notes.md
```

From the diff, list what changed since the last sync:
- mods added, removed, enabled, disabled, moved or renamed (modlist.txt is
  highest priority first);
- separators;
- plugin order;
- comments and notes.

## 2. Reconcile README.md

```powershell
powershell -ExecutionPolicy Bypass -File tools/check-readme.ps1
```

Fix each reported difference by following the README rules in `AGENTS.md`
(sections, subsections, naming without install tags, comments and notes as
inline code, `[O]` handling):
- Mods are listed in ascending priority. Within a section, the README order
  is the reverse of `modlist.txt`.
- Place a new mod where the check says (main section or subsection),
  between its MO2 neighbours.
- Copy comments and notes exactly from `state/comments-notes.md`. A
  tag-only comment such as `[PATCH]` gets no comment line.
- Edit with the Edit tool so the CRLF line endings stay as they are. Don't
  rewrite the whole file.

The "To Be Tested" block near the top is generated from `docs/testing.md`; don't
edit it by hand. If an enabled or disabled mod makes a `Waiting for` line or a
test out of date, mention it in the report.

Re-run `check-readme.ps1` until it prints "README matches the synchronized
MO2 snapshot." Don't stop with differences left. If one can't be resolved
(for example, an unclear section for a new mod), say so in the report.

## 3. Diary

If check-readme already matched right after the script, and the diary's
latest entry already covers every change in the state diff (an earlier,
uncommitted sync leaves its changes in `git diff`), leave the diary alone and
just report that nothing new changed.

Add an entry at the end of `docs/diary.md`, keeping the UTF-8 BOM and CRLF:

```
# YYYY-MM-DD - N listed mods

- What changed, grouped: added, removed, disabled, moved; custom patches; tools.
```

- Use today's date. Take N from check-readme's "Enabled, excluding ..." count.
- If today's heading already exists, extend that entry instead of adding a second one.
- Keep it short and factual. Use project memory and conversation context for
  why a mod was added or removed only when you actually know it; never
  invent reasons.
- Run check-readme once more. It should say the diary heading matches.

## 4. Report

Reply in a few lines: what changed in MO2, what was updated, and the final
check-readme result. Don't commit. The user does that, or asks.
