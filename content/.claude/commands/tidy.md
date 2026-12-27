---
description: Clean up one folder of notes (hub links, proofreading, YAML, file names)
argument-hint: <folder>
---

Folder: $ARGUMENTS

Running this command is permission to edit the notes in that folder, including one inside `read_only_dirs`. Links to renamed notes may be updated anywhere in the vault. Nothing else outside the folder changes.

## Before editing
1. Read `.claude/knowledge.json`. If the folder is missing or unclear, ask.
2. Run `git status`. If there are uncommitted changes, say so and ask before continuing, so the tidy can be reviewed and undone on its own.
3. Count the notes. Above about 80, propose batches of at most 80, grouped by topic or tag, and finish one batch (steps 1 to 6) before starting the next.
4. Run `python .claude/scripts/graph.py audit` and keep the counts to compare afterwards.
5. Count the notes with a "Related" or "See also" block. Tell the user how many have none, and ask now whether to suggest 2 to 3 `related` links for those. Use the answer for every batch.

Do the steps in this order. Proofreading and renaming come before hubs and the base, so both are checked against final file names.

## 1. Proofread
- Read every note in the batch.
- Fix spelling, grammar, broken link syntax, links that point at odd paths and obvious code bugs. Remove leftover chatbot text ("Would you like...", "If you want, I can...").
- Do not change meaning. Keep the British or American spelling each note already uses.
- List statements that look factually wrong, with the note and the reason. Correct them only after the user approves.

## 2. Rename
- Use Title Case, with short words such as "vs", "of", "in" and "and" in lowercase. Keep the usual casing of names such as SymPy.
- Write the renames to a plan file outside the vault: `{"categories/x/old name.md": "Old Name"}`.
- Dry run: `python .claude/scripts/tidy.py rename <plan.json>`. Show the list and wait for approval. If it warns that published URLs will change, repeat that warning to the user with the list.
- Then run it again with `--apply`. It renames with `git mv`, updates links in tracked notes without changing how sentences read, and adds the old name to `aliases` where more than capitals changed. Report any untracked notes it lists.

## 3. YAML
- Every note has `aliases`, `category`, `description`, `tags` and `type`. Write empty aliases as `aliases: []`, and add real abbreviations such as `CLT`.
- `description`: one plain line saying what the note is, drawn from the note itself. Keep an existing one.
- `type`: `concept`, `method`, `tool` or `comparison`, or `reference` for a long guide. Hubs are `grouping`. Keep an existing type.
- Leave `updated` alone: the Obsidian Linter maintains it.
- Preserve each file's line endings.

## 4. Hubs
Rules approved earlier are in `hub_rules` in `knowledge.json`: `tags` apply everywhere, and `folders` holds each folder's `default`, `ignored_tags` and `overrides`.

- Tidied means related links are in the YAML, not listed in the text. Links in running text are fine where they are.
- Dry run: `python .claude/scripts/tidy.py hubs <folder>`. It adds `hub`, `related` and `status: draft` where missing, and moves lists under "Related", "See also" or "Also see" into `related` (or `hub`), taking them out of the text. A hub note only has its list moved.
- An entry stays in the text if it says more than the link or names a note that does not exist. Report those. Leave lists under other headings, such as "Links".
- For tags with no rule, and notes with no hub, propose additions to `hub_rules` as a table. Also propose the folder default and overrides. Wait for approval, then edit `knowledge.json`. Do not ask again about rules already there.
- Run the dry run again, check it, then add `--apply`. The script stops if it would change any other text or lose a link. Do not work around that: find out why.
- If the user asked for `related` suggestions (before editing, step 5), propose 2 to 3 existing notes for each note still without `related`. Write the approved ones to a plan file outside the vault, `{"categories/x/Note.md": ["Other Note"]}`, then run `python .claude/scripts/tidy.py related <plan.json>`, check it and add `--apply`.

## 5. Base
Once renames, hubs and related links are final:

- Dry run: `python .claude/scripts/tidy.py base <folder>`. It writes `<Folder>.base` to `outputs.bases`, with all notes grouped by `hub`, a view for each main hub, and notes with no `related`.
- If it says a different file exists, read that file and say what would be lost before adding `--apply`.
- Do not edit other bases. If a change to the layout is wanted everywhere, change the script.

## 6. Check
- Confirm that every note's YAML parses and that the base file is valid.
- Run the audit again. Broken links must not have gone up.
- Review the diff for anything unintended.
- Report what changed, what was removed, what still looks wrong and what was not checked. Do not commit unless asked.
