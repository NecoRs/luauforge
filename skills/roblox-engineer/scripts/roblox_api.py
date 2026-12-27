#!/usr/bin/env python3
"""Check Roblox engine APIs against the official docs (github.com/Roblox/creator-docs).

  roblox_api.py MarketplaceService:BindReceiptHandler    one member
  roblox_api.py Workspace Enum.AuthorityMode             whole class or enum
  roblox_api.py --scan src/ [more files]                 every service member and enum item used in Luau code

--docs DIR reads a local clone of creator-docs instead of the network.
Exit codes: 0 all found and current, 1 something missing or deprecated, 2 could not check.

--scan is a text scan, not a type checker. It follows variables assigned from
game:GetService("X"), and Enum.X.Y. It does not see other instances.
"""
import argparse
import difflib
import pathlib
import re
import sys
import urllib.error
import urllib.request

RAW = "https://raw.githubusercontent.com/Roblox/creator-docs/main/"
ENGINE = "content/en-us/reference/engine/"
SITE = "https://create.roblox.com/docs/reference/engine/"
NAME = re.compile(r"[A-Za-z]\w*\Z")


class CannotCheck(Exception):
    pass


class Docs:
    def __init__(self, local=None):
        self.local = pathlib.Path(local) if local else None
        self.cache = {}

    def text(self, relative):
        """Return the file's text, or None if the docs do not have it."""
        if relative not in self.cache:
            self.cache[relative] = self._load(ENGINE + relative)
        return self.cache[relative]

    def _load(self, path):
        if self.local:
            if not (self.local / ENGINE).is_dir():
                raise CannotCheck(f"{self.local} is not a clone of creator-docs")
            file = self.local / path
            return file.read_text(encoding="utf-8") if file.is_file() else None
        try:
            with urllib.request.urlopen(RAW + path, timeout=20) as response:
                return response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            raise CannotCheck(f"HTTP {error.code} for {path}")
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise CannotCheck(f"no access to the docs: {error}")


def block(text, key, indent):
    """Read `key: value`, including `key: |` blocks, at an exact indentation."""
    pad = " " * indent
    match = re.search(rf"^{pad}{key}:[ ]?(.*)\n((?:(?:{pad}  .*)?\n)*)", text, re.M)
    if not match:
        return ""
    first = match.group(1).strip()
    body = match.group(2) if first in ("|", ">", "") else first
    return " ".join(body.split()).strip("'\"")


def tags(text, indent):
    pad = " " * indent
    match = re.search(rf"^{pad}tags:\n((?:{pad}  - .*\n)+)", text, re.M)
    return re.findall(r"- (.+)", match.group(1)) if match else []


def clean(text):
    # `Class.A:B()|B()` -> B(), `Class.A` -> A
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`[A-Z]\w+\.[^`|]*\|([^`]+)`", r"\1", text)
    return re.sub(r"`(?:Class|Enum|Datatype|Library|Global)\.([^`]+)`", r"\1", text)


def split_items(text):
    """Split a class or enum file into its header and its members."""
    # YAML quotes names such as 'Y', which would otherwise read as a boolean.
    parts = re.split(r"^  - name: ['\"]?([^'\"\n]+)['\"]?\n", text, flags=re.M)
    return parts[0], dict(zip((n.strip() for n in parts[1::2]), parts[2::2]))


def deprecated(text, indent):
    message = block(text, "deprecation_message", indent)
    if message or "Deprecated" in tags(text, indent):
        return clean(message) or "deprecated"
    return ""


def warning(text, indent):
    """Docs often discourage an API in prose before they mark it deprecated."""
    prose = block(text, "summary", indent) + " " + block(text, "description", indent)
    for sentence in re.split(r"(?<=[.!])\s+", clean(prose)):
        if re.search(r"planned for\s+deprecation|not recommended for new|aren't recommended for new", sentence):
            return sentence
    return ""


def find_member(docs, class_name, member):
    """Look the member up on the class, then on what it inherits from."""
    names, queue, seen = set(), [class_name], set()
    while queue:
        current = queue.pop(0)
        if current in seen:
            continue
        seen.add(current)
        text = docs.text(f"classes/{current}.yaml")
        if text is None:
            continue
        header, items = split_items(text)
        for full, body in items.items():
            short = re.split(r"[.:]", full)[-1]
            names.add(short)
            if short == member:
                return full, body, names
        match = re.search(r"^inherits:\n((?:  - .*\n)+)", header, re.M)
        queue += re.findall(r"- (\w+)", match.group(1)) if match else []
    return None, None, names


def suggest(name, options):
    close = difflib.get_close_matches(name, list(options), n=3)
    return f" Did you mean: {', '.join(close)}?" if close else ""


def show(docs, query):
    """Print one lookup. Return True if it exists and is current."""
    if query.startswith("Enum."):
        parts = query.split(".")
        if len(parts) not in (2, 3) or not all(map(NAME.match, parts)):
            print(f"INVALID    {query}")
            return False
        text = docs.text(f"enums/{parts[1]}.yaml")
        if text is None:
            print(f"NOT FOUND  {query}")
            return False
        header, items = split_items(text)
        if len(parts) == 2:
            print(f"FOUND      {query}: {', '.join(items)}\n           {SITE}enums/{parts[1]}")
            return not deprecated(header, 0)
        if parts[2] not in items:
            print(f"NOT FOUND  {query}.{suggest(parts[2], items)}")
            return False
        message = deprecated(items[parts[2]], 4)
        print(f"{'DEPRECATED' if message else 'FOUND     '} {query} {message}")
        return not message

    match = re.fullmatch(r"([A-Za-z]\w*)(?:[.:]([A-Za-z]\w*)(?:\(\))?)?", query)
    if not match:
        print(f"INVALID    {query}")
        return False
    class_name, member = match.groups()
    text = docs.text(f"classes/{class_name}.yaml")
    if text is None:
        print(f"NOT FOUND  class {class_name}")
        return False
    header, items = split_items(text)
    url = f"{SITE}classes/{class_name}"
    if not member:
        message = deprecated(header, 0)
        print(f"{'DEPRECATED' if message else 'FOUND     '} {class_name} {message}")
        print("  " + clean(block(header, "summary", 0)))
        if warning(header, 0):
            print("  WARNING: " + warning(header, 0))
        for full, body in items.items():
            print(f"  {full}{'  [deprecated]' if deprecated(body, 4) else ''}")
        print("  " + url)
        return not message

    full, body, names = find_member(docs, class_name, member)
    if not full:
        print(f"NOT FOUND  {query}.{suggest(member, names)}")
        return False
    message = deprecated(body, 4)
    print(f"{'DEPRECATED' if message else 'FOUND     '} {full} {message}")
    print("  " + clean(block(body, "summary", 4)))
    note = warning(body, 4) or warning(header, 0)
    if note:
        print("  WARNING: " + note)
    params = re.search(r"^    parameters:\n((?:      .*\n|\n)+)", body, re.M)
    if params:
        found = re.findall(r"^      - name: (.+)\n        type: (.+)", params.group(1), re.M)
        print("  parameters: " + ", ".join(f"{name}: {kind}" for name, kind in found))
    returns = re.search(r"^    returns:\n((?:      .*\n|\n)+)", body, re.M)
    if returns:
        print("  returns: " + ", ".join(re.findall(r"^      - type: (.+)", returns.group(1), re.M)))
    kind = re.search(r"^    type: (.+)", body, re.M)
    if kind:
        print("  type: " + kind.group(1))
    member_tags = tags(body, 4)
    if member_tags:
        print("  tags: " + ", ".join(member_tags))
    security = re.search(r"^    security:(.*)\n((?:      .*\n)*)", body, re.M)
    if security:
        levels = " ".join((security.group(1) + " " + security.group(2)).split())
        if re.sub(r"\b(read|write):|\bNone\b", "", levels).strip():
            print("  security: " + levels)
    owner = re.split(r"[.:]", full)[0]
    print(f"  {SITE}classes/{owner}#{member}")
    return not message


def strip_comments(source):
    """Blank out comments but keep line numbers."""
    keep_lines = lambda match: re.sub(r"[^\n]", " ", match.group(0))
    source = re.sub(r"--\[(=*)\[.*?\]\1\]", keep_lines, source, flags=re.S)
    return re.sub(r"--[^\n]*", keep_lines, source)


def scan(docs, paths):
    files = []
    for path in map(pathlib.Path, paths):
        if path.is_dir():
            files += [f for f in sorted(path.rglob("*")) if f.suffix in (".luau", ".lua") and f.is_file()]
        elif path.is_file():
            files.append(path)
        else:
            raise CannotCheck(f"no such file or folder: {path}")
    if not files:
        raise CannotCheck("no .luau or .lua files found")

    uses = {}
    for file in files:
        source = strip_comments(file.read_text(encoding="utf-8", errors="replace"))

        def record(key, position):
            line = source.count("\n", 0, position) + 1
            uses.setdefault(key, []).append(f"{file}:{line}")

        services = {"workspace": "Workspace"}
        for match in re.finditer(r"""(\w+)\s*(?::\s*\w+\s*)?=\s*game:GetService\(\s*["'](\w+)["']\s*\)""", source):
            services[match.group(1)] = match.group(2)
        for match in re.finditer(r"""game:GetService\(\s*["'](\w+)["']\s*\)""", source):
            record(("service", match.group(1), None), match.start())
        for match in re.finditer(r"(?<![\w.:])(\w+)([.:])(\w+)", source):
            if match.group(1) in services:
                record(("member", services[match.group(1)], match.group(2) + match.group(3)), match.start())
        for match in re.finditer(r"(?<![\w.:])Enum\.(\w+)(?:\.(\w+))?", source):
            record(("enum", match.group(1), match.group(2)), match.start())

    # Children are read with a dot too (ReplicatedStorage.Remotes), so an unknown
    # name after a dot on these containers is a child, not a mistake.
    containers = {"Workspace", "ReplicatedStorage", "ReplicatedFirst", "ServerStorage", "ServerScriptService",
                  "StarterGui", "StarterPack", "StarterPlayer", "Players", "Lighting", "SoundService", "Teams"}
    problems = checked = 0
    for (kind, owner, name), places in sorted(uses.items(), key=lambda item: item[1][0]):
        issue = ""
        if kind == "enum":
            text = docs.text(f"enums/{owner}.yaml")
            items = split_items(text)[1] if text else {}
            if text is None:
                issue = f"NOT FOUND  Enum.{owner}"
            elif name and name not in items and name not in ("GetEnumItems", "FromName", "FromValue"):
                issue = f"NOT FOUND  Enum.{owner}.{name}.{suggest(name, items)}"
            elif name in items and deprecated(items[name], 4):
                issue = f"DEPRECATED Enum.{owner}.{name}: {deprecated(items[name], 4)}"
        elif kind == "service":
            text = docs.text(f"classes/{owner}.yaml")
            if text is None:
                issue = f"NOT FOUND  service {owner}"
            else:
                header = split_items(text)[0]
                if deprecated(header, 0):
                    issue = f"DEPRECATED {owner}: {deprecated(header, 0)}"
                elif warning(header, 0):
                    issue = f"WARNING    {owner}: {warning(header, 0)}"
        elif docs.text(f"classes/{owner}.yaml") is not None:
            full, body, names = find_member(docs, owner, name[1:])
            if full is None and name[0] == "." and owner in containers:
                continue
            if full is None:
                issue = f"NOT FOUND  {owner}{name}.{suggest(name[1:], names)}"
            elif deprecated(body, 4):
                issue = f"DEPRECATED {full}: {deprecated(body, 4)}"
        checked += 1
        if issue:
            problems += 1
            more = f" (+{len(places) - 1} more)" if len(places) > 1 else ""
            print(f"{places[0]}{more}\n  {issue}")
    print(f"{len(files)} file(s), {checked} distinct API uses checked, {problems} problem(s)")
    return problems == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("items", nargs="+", metavar="API or path")
    parser.add_argument("--scan", action="store_true", help="treat the arguments as Luau files or folders")
    parser.add_argument("--docs", metavar="DIR", help="local clone of Roblox/creator-docs")
    args = parser.parse_args()
    docs = Docs(args.docs)
    try:
        version = docs.text("STUDIO_VERSION")
        print(f"Docs for Studio version {version.split()[0] if version else 'unknown'}")
        if args.scan:
            ok = scan(docs, args.items)
        else:
            ok = all([show(docs, item) for item in args.items])
    except CannotCheck as error:
        print(f"COULD NOT CHECK: {error}", file=sys.stderr)
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
