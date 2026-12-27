#!/usr/bin/env python3
"""Edit steps for /tidy. Dry run unless --apply is given. Stdlib only.

  python .claude/scripts/tidy.py hubs <folder> [--apply]
      add hub, related and status to notes, using hub_rules in knowledge.json
  python .claude/scripts/tidy.py rename <plan.json> [--apply]
      plan: {"folder/Old name.md": "New Name"}. Renames with git mv and updates links.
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
    r"|see also)[*_=]*\s*(?::[*_=]*(.*)|$)", re.I)
ITEM = re.compile(r"^\s*(?:[-*+]\s+|\d+\.\s+)?\[\[")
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


def related_links(g, body, me):
    """Existing, non-hub notes listed in a Related or See also block."""
    found, lines, fence = [], body.splitlines(), False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
        m = not fence and HEAD.match(line)
        if not m:
            continue
        chunk = [m.group(1) or ""]
        started = "[[" in chunk[0]
        for nxt in lines[i + 1:]:
            if ITEM.match(nxt):
                chunk.append(nxt)
                started = True
            elif nxt.strip() or started:
                break
        for part in chunk:
            for raw in re.findall(r"\[\[([^\]|#]+)", part):
                k = raw.strip().rstrip("\\").split("/")[-1].lower()
                k = g.aliases.get(k, k)
                if k in g.notes and k != me and k not in g.hubs and k not in found:
                    found.append(k)
    return [g.name(k) for k in found]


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

    changes, unruled, no_hub = [], {}, []
    for path in sorted(base.rglob("*.md")):
        key = path.stem.lower()
        if key not in g.notes or key in g.hubs:
            continue
        text = read(path)
        bom, nl, fm, body = split(text)
        had_front, fm = fm is not None, fm or ""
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

        add, summary = [], []
        for prop, values in (("hub", hubs), ("related", related_links(g, body, key))):
            if values and not has_key(fm, prop):
                add.append(prop + ":")
                add += ["  - " + json.dumps(f"[[{v}]]", ensure_ascii=False) for v in values]
                summary.append(f"{prop}={', '.join(values)}")
        if not has_key(fm, "status"):
            add.append("status: draft")
            summary.append("status=draft")
        if not add:
            continue
        inner = fm.rstrip("\r\n") + nl if fm.strip() else ""
        new = join(bom, nl, inner + nl.join(add), body, had_front)
        # this step may only touch frontmatter
        new_body = split(new)[3]
        if (new_body if had_front else new_body.removeprefix(nl)) != body:
            sys.exit(f"STOP: the body of '{path.stem}' would change. Nothing was written.")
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
    print(f"\n{'Updated' if apply else 'Would update'} {len(changes)} note(s). Bodies unchanged.")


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


def main(argv):
    args = [a for a in argv[1:] if a != "--apply"]
    if len(args) != 2 or args[0] not in ("hubs", "rename"):
        print(__doc__)
        return 1
    {"hubs": cmd_hubs, "rename": cmd_rename}[args[0]](args[1], "--apply" in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
