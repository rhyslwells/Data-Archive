#!/usr/bin/env python3
"""Edit steps for /tidy. Dry run unless --apply is given. Stdlib only.

  python .claude/scripts/tidy.py hubs <folder> [--apply]
      add hub, related and status to notes, using hub_rules in knowledge.json, and move
      "Related" and "See also" lists of links out of the text into related (or hub)
  python .claude/scripts/tidy.py rename <plan.json> [--apply]
      plan: {"folder/Old name.md": "New Name"}. Renames with git mv and updates links.
  python .claude/scripts/tidy.py related <plan.json> [--apply]
      plan: {"folder/Note.md": ["Other note", ...]}. Adds approved related links.
  python .claude/scripts/tidy.py base <folder> [--apply]
      write <Folder>.base in outputs.bases from the hubs used in the folder
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import graph

ROOT = graph.ROOT
FRONT = re.compile(r"---\r?\n(.*?)(?:\r?\n)?---[ \t]*(?=\r?\n|$)", re.S)
HEAD = re.compile(
    r"^\s*(?:#{1,6}\s*|[-*>]\s+)?[*_=]*(?:related(?: to| terms| notes| concepts| topics| ideas| links| resources)?"
    r"|see also|also see)[*_=]*\s*(?::[*_=]*(.*)|$)", re.I)
ITEM = re.compile(r"^\s*(?:[-*+]\s+|\d+\.\s+)?\[\[")
LIST = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")
LINK = re.compile(r"\[\[([^\]\[|#\n]+?)\s*((?:#[^\]|\n]*)?)((?:\\?\|[^\]\n]*)?)\]\]")


def read(path):
    return path.read_bytes().decode("utf-8")


def write(path, text):
    path.write_bytes(text.encode("utf-8"))


def split(text):
    """(bom, newline, frontmatter or None, body)"""
    bom = "\ufeff" if text.startswith("\ufeff") else ""
    text = text[len(bom):]
    nl = "\r\n" if "\r\n" in text else "\n"
    m = FRONT.match(text)
    return (bom, nl, m.group(1), text[m.end():]) if m else (bom, nl, None, text)


def join(bom, nl, fm, body, had_front):
    head = "---" + nl + fm + nl + "---"
    return bom + head + (body if had_front else nl + body)


def has_key(fm, key):
    return re.search(rf"^{key}[ \t]*:", fm, re.M) is not None


def prop_lines(prop, values):
    return [prop + ":"] + ["  - " + json.dumps(f"[[{v}]]", ensure_ascii=False) for v in values]


def with_props(path, add):
    """The note's text with lines appended to its frontmatter. The body may not change."""
    bom, nl, fm, body = split(read(path))
    had_front, fm = fm is not None, fm or ""
    inner = fm.rstrip("\r\n") + nl if fm.strip() else ""
    new = join(bom, nl, inner + nl.join(add), body, had_front)
    new_body = split(new)[3]
    if (new_body if had_front else new_body.removeprefix(nl)) != body:
        sys.exit(f"STOP: the body of '{path.stem}' would change. Nothing was written.")
    return new


def resolve(g, raw):
    """The key of the note a link target points at, or None if there is no such note."""
    k = raw.strip().rstrip("\\").split("/")[-1].lower()
    k = g.aliases.get(k, k)
    return k if k in g.notes else None


def indent(line):
    return len(line) - len(line.lstrip(" \t"))


def related_blocks(lines):
    """(heading line number, text after it, link entry line numbers, has worded entries) per block."""
    blocks, fence = [], False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
        m = not fence and HEAD.match(line.rstrip("\r\n"))
        if not m:
            continue
        inline, items, worded, above = (m.group(1) or "").strip(), [], False, None
        for j in range(i + 1, len(lines)):
            text = lines[j]
            child = above is not None and indent(text) > above
            if ITEM.match(text) and not child:
                items.append(j)
            elif ITEM.match(text) or LIST.match(text):
                worded = True  # says something of its own, so it stays and the list carries on
                above = above if child else indent(text)
            elif text.strip() or items or worded or "[[" in inline:
                break
        blocks.append((i, inline, items, worded))
    return blocks


def block_links(g, texts, me):
    """Keys of the existing notes linked from these pieces of text, in order, without the note itself."""
    keys = [resolve(g, m.group(1)) for text in texts for m in LINK.finditer(text)]
    return list(dict.fromkeys(k for k in keys if k and k != me))


def movable(g, text):
    """True if a line holds only links to notes that exist, so YAML can say all that it says."""
    rest = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+", "", text)
    found = [resolve(g, m.group(1)) for m in LINK.finditer(rest)]
    other = re.sub(r"\band\b|[,;·|*_\s]", "", LINK.sub("", rest))
    return bool(found) and None not in found and not other and "![[" not in rest


def movable_lines(g, lines):
    """Line numbers to take out of the text: link entries, and a heading with nothing left under it."""
    drop = set()
    for head, inline, items, worded in related_blocks(lines):
        # an entry with indented lines below it is their heading, so it stays
        gone = [i for i in items
                if movable(g, lines[i]) and not (i + 1 < len(lines) and lines[i + 1].strip()
                                                 and indent(lines[i + 1]) > indent(lines[i]))]
        drop.update(gone)
        if (items or inline) and not worded and len(gone) == len(items) and (not inline or movable(g, inline)):
            drop.add(head)
    return drop


def without_lines(lines, drop):
    """The body without those lines, leaving no doubled or trailing blank lines behind."""
    out, gap = [], False
    for i, line in enumerate(lines):
        if i in drop:
            gap = True
            continue
        if gap and not line.strip() and out and not out[-1].strip():
            continue
        out.append(line)
        gap = gap and not line.strip()
    if gap:  # the removal reached the end of the note, so a rule above it now divides nothing
        while len(out) > 1 and (not out[-1].strip() or (out[-1].strip() == "---" and not out[-2].strip())):
            out.pop()
    return "".join(out)


def listed(fm, prop):
    """Note names linked from a frontmatter property."""
    m = re.search(rf"^{prop}[ \t]*:[^\r\n]*(?:\r?\n[ \t]*-[^\r\n]*)*", fm, re.M)
    return re.findall(r"\[\[([^\]|#]+)", m.group(0)) if m else []


def add_entries(fm, prop, values, nl):
    """The frontmatter with links appended to a list it already has."""
    m = re.search(rf"^({prop}[ \t]*:)([^\r\n]*)((?:\r?\n[ \t]*-[^\r\n]*)*)", fm, re.M)
    if m.group(2).strip() not in ("", "[]"):
        sys.exit(f"STOP: '{prop}' is not a list. Add {', '.join(values)} by hand. Nothing was written.")
    indent = re.search(r"\n([ \t]*)-", m.group(3))
    indent = indent.group(1) if indent else "  "
    more = "".join(nl + indent + "- " + json.dumps(f"[[{v}]]", ensure_ascii=False) for v in values)
    return fm[:m.start()] + m.group(1) + m.group(3) + more + fm[m.end():]


def move_lines(g, path, text, merge):
    """The note's text with its movable link lines gone from the body and merge added to its lists."""
    bom, nl, fm, body = split(text)
    for prop, values in merge.items():
        fm = add_entries(fm, prop, values, nl)
    lines = body.splitlines(keepends=True)
    drop = movable_lines(g, lines)  # found again here: new frontmatter can shift the line numbers
    new_body = without_lines(lines, drop)
    # nothing but blank lines, a closing rule and the chosen lines may go, and no link may be lost
    kept = [line for i, line in enumerate(lines) if i not in drop and line.strip()]
    after = [line for line in new_body.splitlines(keepends=True) if line.strip()]
    safe = after == kept[:len(after)] and all(line.strip() == "---" for line in kept[len(after):])
    in_yaml = {resolve(g, name) for name in listed(fm, "related") + listed(fm, "hub")}
    lost = set(block_links(g, [lines[i] for i in drop], path.stem.lower())) - in_yaml
    if not safe or lost:
        sys.exit(f"STOP: moving the links of '{path.stem}' would lose text. Nothing was written.")
    return join(bom, nl, fm, new_body, True)


def cmd_hubs(folder, apply):
    cfg = graph.load_config()
    g = graph.Graph(cfg)
    base = ROOT / folder
    if not base.is_dir():
        sys.exit(f"No folder '{folder}'")
    rules = cfg.get("hub_rules", {})
    tag_rules = {t.lower(): h for t, h in rules.get("tags", {}).items()}
    local = rules.get("folders", {}).get(base.relative_to(ROOT).as_posix(), {})
    default = local.get("default", [])
    ignored = {t.lower() for t in local.get("ignored_tags", [])}
    overrides = {n.lower(): h for n, h in local.get("overrides", {}).items()}

    changes, unruled, no_hub, moved_notes = [], {}, [], 0
    for path in sorted(base.rglob("*.md")):
        key = path.stem.lower()
        if key not in g.notes:
            continue
        is_hub = key in g.hubs
        _, _, fm, body = split(read(path))
        fm = fm or ""
        lines = body.splitlines(keepends=True)
        drop = movable_lines(g, lines)

        if is_hub:
            # a hub gets no hub or status: only the links leaving its text are recorded
            if not drop:
                continue
            gone = [g.name(k) for k in block_links(g, [lines[i] for i in sorted(drop)], key)]
            props = [("related", gone, gone)]
        else:
            tags = g.notes[key]["tags"]
            for t in tags:
                if t not in tag_rules and t not in ignored and t != cfg["hub_tag"]:
                    unruled.setdefault(t, []).append(path.stem)
            hubs = list(overrides.get(key, []))
            if key not in overrides:
                hubs = [h for t in tags for h in tag_rules.get(t, [])]
            hubs += [g.name(h) for h in sorted((g.out[key] | g.inc[key]) & g.hubs)]
            hubs = list(dict.fromkeys(hubs or default))
            if not hubs and not has_key(fm, "hub"):
                no_hub.append(path.stem)
            texts = [t for _, inline, items, _ in related_blocks(lines) for t in [inline] + [lines[i] for i in items]]
            under = block_links(g, texts, key)
            related = [g.name(k) for k in under if k not in g.hubs]
            props = [("hub", hubs, [g.name(k) for k in under if k in g.hubs]), ("related", related, related)]

        add, merge, summary = [], {}, []
        for prop, values, wanted in props:
            if values and not has_key(fm, prop):
                add += prop_lines(prop, values)
                summary.append(f"{prop}={', '.join(values)}")
            elif has_key(fm, prop):
                # every link listed under the heading belongs in the property, even one that stays
                have = {resolve(g, name) for name in listed(fm, prop)}
                missing = [v for v in wanted if resolve(g, v) not in have]
                if missing:
                    merge[prop] = missing
                    summary.append(f"{prop}+={', '.join(missing)}")
        if not is_hub and not has_key(fm, "status"):
            add.append("status: draft")
            summary.append("status=draft")
        if not add and not merge and not drop:
            continue
        new = with_props(path, add) if add else read(path)
        if drop or merge:
            new = move_lines(g, path, new, merge)
        if drop:
            taken = [lines[i].strip() for i in sorted(drop) if lines[i].strip()]
            summary.append("out of the text: " + " / ".join(taken))
            moved_notes += 1
        changes.append((path, new, summary))

    for path, new, summary in changes:
        print(f"{path.stem}: {'; '.join(summary)}")
        if apply:
            write(path, new)
    if unruled:
        print("\nTags with no rule (add to hub_rules.tags, or to this folder's ignored_tags):")
        for t, names in sorted(unruled.items(), key=lambda kv: -len(kv[1])):
            print(f"  {t} ({len(names)}): {', '.join(names[:5])}")
    if no_hub:
        print(f"\nNo hub for {len(no_hub)} note(s): {', '.join(no_hub)}")
    print(f"\n{'Updated' if apply else 'Would update'} {len(changes)} note(s). "
          + (f"Link lists moved out of the text of {moved_notes}." if moved_notes else "Bodies unchanged."))


def add_alias(path, alias):
    bom, nl, fm, body = split(read(path))
    had_front, fm = fm is not None, fm or ""
    item = nl + "  - " + json.dumps(alias, ensure_ascii=False)
    m = re.search(r"^aliases[ \t]*:[ \t]*(.*?)[ \t]*(?=\r?$)", fm, re.M)
    if not m:
        fm = "aliases:" + item + (nl + fm if fm else "")
    elif m.group(1) in ("", "[]"):
        fm = fm[:m.start()] + "aliases:" + item + fm[m.end():]
    elif m.group(1).startswith("["):
        fm = fm[:m.start()] + "aliases: " + m.group(1)[:-1] + ", " + json.dumps(alias, ensure_ascii=False) + "]" + fm[m.end():]
    else:
        sys.exit(f"Add the alias '{alias}' to '{path.name}' by hand: aliases is not a list")
    write(path, join(bom, nl, fm, body, had_front))


def relink(text, names):
    """Point links at new names, keeping the wording of links that sit in prose."""
    count = 0

    def sub(m):
        nonlocal count
        target, anchor, alias = m.group(1), m.group(2), m.group(3)
        head, sep, stem = target.rpartition("/")
        new = names.get(stem.lower())
        if not new or stem == new:
            return m.group(0)
        start = m.start()
        quoted_or_embed = start > 0 and text[start - 1] in "\"!"
        same_but_capital = stem.lower() == new.lower() and stem[:1].isupper()
        if not alias and not quoted_or_embed and not same_but_capital:
            in_table = text[text.rfind("\n", 0, start) + 1:].startswith("|")
            alias = ("\\|" if in_table else "|") + stem
        count += 1
        return "[[" + head + sep + new + anchor + alias + "]]"

    return LINK.sub(sub, text), count


def git(*args):
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, check=True,
                          capture_output=True, encoding="utf-8").stdout


def cmd_rename(plan_path, apply):
    cfg = graph.load_config()
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    notes = [p for p in ROOT.rglob("*.md")
             if not set(p.relative_to(ROOT).parts[:-1]) & set(cfg["exclude_dirs"])]
    tracked = {(ROOT / line).resolve() for line in git("ls-files").splitlines()}
    stems = {}
    for p in notes:
        stems.setdefault(p.stem.lower(), []).append(p)

    moves, names, targets = [], {}, set()
    for old_rel, new in plan.items():
        old = ROOT / old_rel
        if not old.is_file() or old.resolve() not in tracked:
            sys.exit(f"Not a tracked note: {old_rel}")
        key, new_key = old.stem.lower(), new.lower()
        if len(stems.get(key, [])) > 1:
            sys.exit(f"More than one note is called '{old.stem}': rename by hand")
        if re.search(r'[\\/:*?"<>|#^\[\]]', new):
            sys.exit(f"'{new}' has characters a note name cannot use")
        if new_key in targets or (new_key != key and new_key in stems):
            sys.exit(f"A note called '{new}' already exists or is planned twice")
        targets.add(new_key)
        names[key] = new
        moves.append((old, old.with_name(new + ".md")))

    edits, untracked, total = [], [], 0
    for p in notes:
        new_text, n = relink(read(p), names)
        if not n:
            continue
        if p.resolve() in tracked:
            edits.append((p, new_text))
            total += n
        else:
            untracked.append(p.relative_to(ROOT).as_posix())

    for old, new in moves:
        print(f"{old.relative_to(ROOT).as_posix()} -> {new.name}")
    print(f"\n{total} link(s) to update in {len(edits)} tracked note(s)")
    if untracked:
        print(f"Not edited, because git cannot undo it: {', '.join(untracked)}")
    private = set(cfg.get("unpublished_dirs", []))
    public = [o for o, _ in moves if o.relative_to(ROOT).parts[0] not in private]
    if public:
        print(f"WARNING: {len(public)} of these are published. Their URLs change, so outside links "
              "and bookmarks to them may stop working.")
    if not apply:
        print("\nDry run. Nothing changed.")
        return

    for p, new_text in edits:
        write(p, new_text)
    for old, new in moves:
        temp = old.with_name(old.stem + ".tidy-tmp.md")
        git("mv", str(old), str(temp))
        git("mv", str(temp), str(new))
        if old.stem.lower() != new.stem.lower():
            add_alias(new, old.stem)
    print("\nApplied.")


def cmd_related(plan_path, apply):
    g = graph.Graph(graph.load_config())
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    changes, skipped, problems = [], [], []
    for rel, wanted in plan.items():
        path = ROOT / rel
        if not path.is_file():
            problems.append(f"no such note: {rel}")
            continue
        me, links = path.stem.lower(), []
        for name in wanted:
            k = g.aliases.get(name.lower(), name.lower())
            if k not in g.notes:
                problems.append(f"{path.stem}: '{name}' does not exist")
            elif k in g.hubs:
                problems.append(f"{path.stem}: '{name}' is a hub, which belongs in hub")
            elif k != me and g.name(k) not in links:
                links.append(g.name(k))
        if has_key(split(read(path))[2] or "", "related"):
            skipped.append(path.stem)
        elif links:
            changes.append((path, links))
    if problems:
        sys.exit("Nothing written. Fix the plan:\n  " + "\n  ".join(problems))
    ready = [(path, links, with_props(path, prop_lines("related", links))) for path, links in changes]
    for path, links, new in ready:
        print(f"{path.stem}: {', '.join(links)}")
        if apply:
            write(path, new)
    if skipped:
        print(f"\nAlready have related, left alone: {', '.join(skipped)}")
    print(f"\n{'Updated' if apply else 'Would update'} {len(ready)} note(s). Bodies unchanged.")


def base_text(folder, hub_tag, hubs):
    """YAML for a base over one folder. JSON strings are valid YAML, so they do the quoting."""
    q = lambda s: json.dumps(s, ensure_ascii=False)
    lines = ["filters:", "  and:",
             "    - " + q(f'file.inFolder("{folder}")'),
             "    - " + q(f'!file.hasTag("{hub_tag}")'),
             "properties:"]
    for prop, label in (("file.name", "Note"), ("note.description", "Description"), ("note.type", "Type"),
                        ("note.hub", "Hub"), ("note.related", "Related"), ("note.status", "Status")):
        lines += [f"  {prop}:", f"    displayName: {label}"]
    lines.append("views:")

    def view(name, columns, where=None, group=False):
        lines.extend(["  - type: table", f"    name: {q(name)}"])
        if where:
            lines.extend(["    filters:", "      and:", "        - " + q(where)])
        if group:
            lines.extend(["    groupBy:", "      property: hub", "      direction: ASC"])
        lines.append("    order:")
        lines.extend(f"      - {c}" for c in columns)
        lines.extend(["    sort:", "      - property: file.name", "        direction: ASC"])

    base = ["file.name", "description", "type"]
    view("By hub", base + ["hub", "related", "tags", "status"], group=True)
    for hub in hubs:
        view(hub.removesuffix(" Portal"), base + ["related", "tags", "status"], f'note.hub.contains(link("{hub}"))')
    view("No related links", base + ["hub", "tags"], "note.related.isEmpty()")
    return "\n".join(lines) + "\n"


def cmd_base(folder, apply):
    cfg = graph.load_config()
    target = ROOT / folder
    if not target.is_dir():
        sys.exit(f"No folder '{folder}'")
    counts = {}
    for path in target.rglob("*.md"):
        fm = split(read(path))[2] or ""
        block = re.search(r"^hub[ \t]*:((?:\r?\n[ \t]+-[^\r\n]*)+)", fm, re.M)
        for hub in re.findall(r"\[\[([^\]|#]+)", block.group(1) if block else ""):
            counts[hub] = counts.get(hub, 0) + 1
    if not counts:
        sys.exit("No note in the folder has a hub. Run the hubs step first.")
    # a view for each hub with more than one note, at most five
    ranked = sorted(counts, key=lambda h: (-counts[h], h))
    hubs = [h for h in ranked if counts[h] > 1][:5] or ranked[:1]
    name = " ".join(w[:1].upper() + w[1:] for w in re.split(r"[-_ ]+", target.name))
    out = ROOT / cfg.get("outputs", {}).get("bases", cfg.get("working_dir", ".")) / (name + ".base")
    text = base_text(target.relative_to(ROOT).as_posix(), cfg["hub_tag"], hubs)
    print(f"{out.relative_to(ROOT).as_posix()}: views for {', '.join(hubs)}")
    if out.exists():
        same = read(out).replace("\r\n", "\n") == text
        print("Already up to date." if same else "A different file exists. --apply replaces it, including hand edits.")
    if apply:
        out.parent.mkdir(parents=True, exist_ok=True)
        write(out, text)
        print("Written.")
    else:
        print("\nDry run. Nothing changed.")


def main(argv):
    args = [a for a in argv[1:] if a != "--apply"]
    commands = {"hubs": cmd_hubs, "rename": cmd_rename, "related": cmd_related, "base": cmd_base}
    if len(args) != 2 or args[0] not in commands:
        print(__doc__)
        return 1
    commands[args[0]](args[1], "--apply" in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
