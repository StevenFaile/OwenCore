"""Plain-English comments for every piece of DAX and M in a TMDL semantic model.

  python code_comments.py list  <Model.SemanticModel> ...        unique items and their code
  python code_comments.py apply <notes.txt> <Model.SemanticModel> ...
  python code_comments.py check <Model.SemanticModel> ...        fails if any item has no comment
  python code_comments.py same  <original> <commented>           proves only comments changed

Notes file:
  @@ kind | name            kinds: measure, column, item, role, param, partition, format
  Summary line (one or more).
  >> text found on a code line
  Comment to place above that line.
Names: role = Role/Table, format = measure or item name. "@@ kind | prefix*" matches by prefix.
"""
import glob, hashlib, os, re, sys

HEAD = re.compile(r"^(\t*)(measure|column|calculationItem|tablePermission|expression) ('(?:[^']|'')*'|[^\s=]+) =(.*)$")
SUB = re.compile(r"^(\t*)(source|formatStringDefinition|detailRowsDefinition) =(.*)$")
KIND = {"calculationItem": "item", "tablePermission": "role", "expression": "param"}


def tabs(line):
    return len(line) - len(line.lstrip("\t"))


def name_of(raw):
    return raw[1:-1].replace("''", "'") if raw.startswith("'") else raw


def tmdl_files(model):
    return sorted(glob.glob(os.path.join(glob.escape(model), "definition", "**", "*.tmdl"), recursive=True))


def parse(lines):
    """Return items: dict(kind, name, start, end, head, body, indent, m)."""
    items, i, owner, table, mlang = [], 0, "", "", True
    while i < len(lines):
        line = lines[i]
        t = re.match(r"^(table|role) ('(?:[^']|'')*'|\S+)", line)
        if t:
            table = name_of(t.group(2))
        p = re.match(r"^\tpartition .* = (\w+)", line)
        if p:
            mlang = p.group(1) == "m"
        h, s = HEAD.match(line), SUB.match(line)
        if not (h or s):
            i += 1
            continue
        if h:
            level, word, name, rest = len(h.group(1)), h.group(2), name_of(h.group(3)), h.group(4)
            kind = KIND.get(word, word)
            owner = name
            if kind == "role":
                name = table + "/" + name
            m = kind == "param"
        else:
            level, word, rest = len(s.group(1)), s.group(2), s.group(3)
            if word == "source":
                kind, name, m = "partition", table, mlang
            else:
                kind, name, m = "format", owner, False
        rest = rest.strip()
        head = line[: len(line) - len(h.group(4) if h else s.group(3))]
        j, meta = i + 1, ""
        if rest == "```":
            while lines[j].strip() != "```":
                j += 1
            body, end = lines[i + 1:j], j + 1
            fence = True
        elif rest:
            body, end, fence = [rest], i + 1, False
        else:
            while j < len(lines) and (not lines[j].strip() or tabs(lines[j]) >= level + 2):
                j += 1
            while not lines[j - 1].strip():
                j -= 1
            body, end, fence = lines[i + 1:j], j, False
        pad = min([tabs(x) for x in body if x.strip()] or [0])
        if rest and rest != "```":
            code = body
            indent = level + 2
        else:
            code = [x[pad:] for x in body]
            indent = pad or level + 2
        items.append(dict(kind=kind, name=name, start=i, end=end, head=head.rstrip(), code=code,
                          indent=indent, m=m, fence=fence))
        i = end
    return items


def strip(code, m):
    """Code with comments removed and whitespace outside quotes collapsed."""
    out, i, n = [], 0, len(code)
    while i < n:
        c = code[i]
        if c in "\"'[":
            close = "]" if c == "[" else c
            j = i + 1
            while j < n:
                if code[j] == close:
                    if j + 1 < n and code[j + 1] == close:
                        j += 2
                        continue
                    break
                j += 1
            out.append(code[i:j + 1])
            i = j + 1
        elif code.startswith("//", i) or (not m and code.startswith("--", i)):
            j = code.find("\n", i)
            i = n if j < 0 else j
            out.append(" ")
        elif code.startswith("/*", i):
            i = code.index("*/", i) + 2
            out.append(" ")
        elif c.isspace():
            out.append(" ")
            while i < n and code[i].isspace():
                i += 1
        else:
            out.append(c)
            i += 1
    return re.sub(r" +", " ", "".join(out)).strip()


def read(path):
    raw = open(path, "rb").read().decode("utf-8-sig")
    return raw.replace("\r\n", "\n").split("\n"), "\r\n" if "\r\n" in raw else "\n", \
        open(path, "rb").read().startswith(b"\xef\xbb\xbf")


def models_items(model):
    for f in tmdl_files(model):
        lines = read(f)[0]
        for it in parse(lines):
            yield f, it


def has_comment(it):
    text = "\n".join(it["code"]).lstrip()
    return text.startswith("//") or text.startswith("/*")


def load_notes(path):
    notes, cur = {}, None
    for line in open(path, encoding="utf-8").read().split("\n"):
        if line.startswith("@@ "):
            kind, name = [x.strip() for x in line[3:].split("|", 1)]
            cur = notes[(kind, name)] = {"top": [], "steps": []}
        elif cur is None or not line.strip():
            continue
        elif line.startswith(">> "):
            cur["steps"].append((line[3:], []))
        else:
            (cur["steps"][-1][1] if cur["steps"] else cur["top"]).append(line.strip())
    return notes


def lookup(notes, it):
    key = (it["kind"], it["name"])
    if key in notes:
        return key
    for k in notes:
        if k[0] == key[0] and k[1].endswith("*") and key[1].startswith(k[1][:-1]):
            return k
    return None


def apply(notes_files, model):
    notes = {}
    for n in notes_files.split(","):
        notes.update(load_notes(n))
    done, missing, anchors = 0, [], []
    for f in tmdl_files(model):
        lines, eol, bom = read(f)
        items = parse(lines)
        for it in reversed(items):
            key = lookup(notes, it)
            if not key:
                missing.append((it["kind"], it["name"]))
                continue
            note, code = notes[key], list(it["code"])
            top = ["// " + t for t in note["top"]]
            if code[:len(top)] == top:
                done += 1
                continue
            for anchor, text in note["steps"]:
                hit = next((k for k, x in enumerate(code) if anchor in x and not x.lstrip().startswith("//")), None)
                if hit is None:
                    anchors.append((it["name"], anchor))
                    continue
                pad = code[hit][: len(code[hit]) - len(code[hit].lstrip())]
                code[hit:hit] = [pad + "// " + t for t in text]
            code = top + code
            body = ["\t" * it["indent"] + x if x.strip() else x for x in code]
            if it["fence"]:
                body = [lines[it["start"]]] + body + [lines[it["end"] - 1]]
            else:
                body = [it["head"]] + body
            lines[it["start"]:it["end"]] = body
            done += 1
        if items:
            open(f, "wb").write((b"\xef\xbb\xbf" if bom else b"") + eol.join(lines).encode("utf-8"))
    print(os.path.basename(model), "commented", done, "missing", len(missing), "anchors not found", len(anchors))
    for x in missing + anchors:
        print("   ", x)


def check(model):
    items = list(models_items(model))
    bad = [(it["kind"], it["name"]) for _, it in items if not has_comment(it)]
    dash = [it["name"] for _, it in items for x in it["code"] if x.lstrip().startswith("//") and ("—" in x or "--" in x)]
    print(os.path.basename(model), "items", len(items), "without comment", len(bad), "dashes", len(dash))
    for x in bad[:40] + dash[:10]:
        print("   ", x)
    return not bad and not dash


def same(a, b):
    def view(model):
        out = {}
        for f in tmdl_files(model):
            lines = read(f)[0]
            items = parse(lines)
            rest, prev = [], 0
            for it in items:
                rest += lines[prev:it["start"]] + [it["head"]]
                prev = it["end"]
            rest += lines[prev:]
            out[os.path.relpath(f, model)] = (rest, [(it["kind"], it["name"], strip("\n".join(it["code"]), it["m"])) for it in items])
        return out
    x, y = view(a), view(b)
    diffs = []
    for k in sorted(set(x) | set(y)):
        if k not in x or k not in y:
            diffs.append((k, "file missing"))
            continue
        if [l for l in x[k][0] if l.strip()] != [l for l in y[k][0] if l.strip()]:
            diffs.append((k, "non-code lines differ"))
        if len(x[k][1]) != len(y[k][1]):
            diffs.append((k, "item count differs"))
        diffs += [(k, p[1]) for p, q in zip(x[k][1], y[k][1]) if p != q]
    print(os.path.basename(b), "files", len(x), "differences beyond comments", len(diffs))
    for d in diffs:
        print("   ", d)
    return not diffs


def listing(models, tag_names):
    seen = {}
    for tag, model in zip(tag_names, models):
        for _, it in models_items(model):
            code = "\n".join(it["code"])
            key = (it["kind"], it["name"], strip(code, it["m"]))
            seen.setdefault(key, [[], code])[0].append(tag)
    for (kind, name, _), (tags, code) in seen.items():
        print("@@ %s | %s  [%s]" % (kind, name, ",".join(tags)))
        print(code)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "list":
        listing(args, [os.path.basename(a.rstrip("/\\"))[:40] for a in args])
    elif cmd == "apply":
        for m in args[1:]:
            apply(args[0], m)
    elif cmd == "check":
        sys.exit(0 if all([check(m) for m in args]) else 1)
    elif cmd == "same":
        sys.exit(0 if same(args[0], args[1]) else 1)
