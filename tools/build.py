#!/usr/bin/env python3
"""Stamp shared partials into every page.

In any .html page, a region written as
    <!-- include:NAME --> ... <!-- /include:NAME -->
is replaced by partials/NAME.html, rendered with the values in site.json.
Inside a partial, {{key}} is a site.json value and {{> other}} nests another partial.

Outputs are committed, so Netlify serves the repo as-is with no build step.
  python3 tools/build.py          rewrite pages in place
  python3 tools/build.py --check  exit 1 if any page is out of date (no writes)
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {"partials", "tools", ".git", "node_modules", "docs", "templates"}
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
REGION = re.compile(r"(<!-- include:([\w-]+) -->)(.*?)(<!-- /include:\2 -->)", re.S)


def render(name, depth=0):
    if depth > 5:
        raise SystemExit(f"partial nesting too deep at {name}")
    path = ROOT / "partials" / f"{name}.html"
    if not path.exists():
        raise SystemExit(f"missing partial: partials/{name}.html")
    text = path.read_text(encoding="utf-8").rstrip("\n")
    text = re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", lambda m: render(m.group(1), depth + 1), text)

    def val(m):
        key = m.group(1)
        if key not in SITE:
            raise SystemExit(f"site.json has no key '{key}' (used in partials/{name}.html)")
        return str(SITE[key])

    return re.sub(r"\{\{\s*([\w]+)\s*\}\}", val, text)


def pages():
    for p in sorted(ROOT.rglob("*.html")):
        if not SKIP.intersection(p.relative_to(ROOT).parts):
            yield p


def main():
    check = "--check" in sys.argv
    stale = []
    for page in pages():
        src = page.read_text(encoding="utf-8")
        out = REGION.sub(lambda m: m.group(1) + render(m.group(2)) + m.group(4), src)
        if out != src:
            stale.append(page.relative_to(ROOT))
            if not check:
                page.write_text(out, encoding="utf-8")
    verb = "out of date" if check else "updated"
    for s in stale:
        print(f"{verb}: {s}")
    if check and stale:
        sys.exit(1)
    print(f"{len(stale)} page(s) {verb}" if stale else "all pages current")


if __name__ == "__main__":
    main()
