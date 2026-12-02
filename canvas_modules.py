#!/usr/bin/env python3
"""Download Canvas course modules (files, pages, assignments, links) to disk.

Setup:
    Canvas -> Account -> Settings -> "+ New Access Token", then set
    CANVAS_URL and CANVAS_TOKEN in ~/.config/fish/conf.d/canvas.fish.

Usage:
    canvas_modules.py courses                      # list your courses
    canvas_modules.py modules <course_id>          # list a course's modules
    canvas_modules.py download <course_id> [-o DIR] [-m FILTER ...]

Files that already exist with the same size are skipped, so re-running only
fetches new material.
"""

import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = os.environ.get("CANVAS_URL", "").rstrip("/")
TOKEN = os.environ.get("CANVAS_TOKEN", "")
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "downloads"


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def request(url, auth=True):
    req = urllib.request.Request(url)
    if auth:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    return urllib.request.urlopen(req, timeout=60)


def api(path, params=None):
    """GET a Canvas API endpoint, following pagination. Returns list or dict."""
    url = path if path.startswith("http") else f"{BASE_URL}/api/v1{path}"
    params = {"per_page": 100, **(params or {})}
    url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params, doseq=True)

    results = []
    while url:
        with request(url) as resp:
            data = json.load(resp)
            link = resp.headers.get("Link", "")
        if not isinstance(data, list):
            return data
        results.extend(data)
        m = re.search(r'<([^>]+)>;\s*rel="next"', link)
        url = m.group(1) if m else None
    return results


def safe_name(name, maxlen=120):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    return name[:maxlen] or "untitled"


def download_file(url, dest: Path, expected_size=None):
    if dest.exists() and expected_size is not None and dest.stat().st_size == expected_size:
        print(f"    = {dest.name} (up to date)")
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    # Canvas file URLs carry a verifier and redirect to a CDN; auth header is fine either way.
    with request(url) as resp, open(tmp, "wb") as f:
        while chunk := resp.read(1 << 16):
            f.write(chunk)
    tmp.replace(dest)
    print(f"    + {dest.name}")


def write_html(dest: Path, title, body):
    doc = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title></head><body>"
        f"<h1>{html.escape(title)}</h1>\n{body or ''}\n</body></html>"
    )
    dest.write_text(doc, encoding="utf-8")
    print(f"    + {dest.name}")


def handle_item(course_id, item, folder: Path, links: list):
    kind = item["type"]
    title = item.get("title", "untitled")

    if kind == "File":
        meta = api(f"/courses/{course_id}/files/{item['content_id']}")
        name = safe_name(meta.get("display_name") or meta.get("filename") or title)
        download_file(meta["url"], folder / name, meta.get("size"))

    elif kind == "Page":
        page = api(f"/courses/{course_id}/pages/{item['page_url']}")
        write_html(folder / f"{safe_name(title)}.html", title, page.get("body"))

    elif kind == "Assignment":
        a = api(f"/courses/{course_id}/assignments/{item['content_id']}")
        due = a.get("due_at") or "no due date"
        body = f"<p><b>Due:</b> {html.escape(due)}</p>\n{a.get('description') or ''}"
        write_html(folder / f"{safe_name(title)}.html", title, body)

    elif kind in ("ExternalUrl", "ExternalTool"):
        links.append(f"{title}\n  {item.get('external_url') or item.get('html_url')}")

    elif kind == "SubHeader":
        pass

    else:  # Quiz, Discussion, etc. — just record the link
        links.append(f"[{kind}] {title}\n  {item.get('html_url')}")


def cmd_courses(_args):
    courses = api("/courses", {"enrollment_state": "active", "include[]": "term"})
    for c in courses:
        if "name" not in c:
            continue
        term = (c.get("term") or {}).get("name", "")
        print(f"{c['id']:>8}  {c['name']}  [{term}]")


def cmd_modules(args):
    for i, m in enumerate(api(f"/courses/{args.course_id}/modules"), 1):
        print(f"{i:>3}. {m['name']}  ({m.get('items_count', '?')} items)")


def cmd_download(args):
    course = api(f"/courses/{args.course_id}")
    root = Path(args.output) / safe_name(course["name"])
    modules = api(f"/courses/{args.course_id}/modules", {"include[]": "items"})

    if args.module:
        # Numeric filters select by module number; anything else is a name substring.
        numbers = {f for f in args.module if f.isdigit()}
        names = [f.lower() for f in args.module if not f.isdigit()]
        modules = [
            m for i, m in enumerate(modules, 1)
            if str(i) in numbers or any(n in m["name"].lower() for n in names)
        ]
        if not modules:
            die("no modules matched the filter")

    print(f"Downloading {len(modules)} module(s) from '{course['name']}' into {root}")
    failures = 0
    for pos, module in enumerate(modules, 1):
        name = safe_name(module["name"])
        # Keep the teacher's own numbering if the module name already has one.
        if not name[0].isdigit():
            name = f"{module.get('position', pos):02d} - {name}"
        folder = root / name
        folder.mkdir(parents=True, exist_ok=True)
        print(f"\n[{module['name']}]")

        # include[]=items is omitted by Canvas for large modules; fetch separately then.
        items = module.get("items")
        if items is None:
            items = api(f"/courses/{args.course_id}/modules/{module['id']}/items")

        links = []
        for item in items:
            try:
                handle_item(args.course_id, item, folder, links)
            except urllib.error.HTTPError as e:
                failures += 1
                print(f"    ! {item.get('title')}: HTTP {e.code} ({e.reason})")
                if item.get("html_url"):
                    links.append(f"[unavailable] {item.get('title')}\n  {item['html_url']}")

        if links:
            (folder / "links.txt").write_text("\n".join(links) + "\n", encoding="utf-8")
            print(f"    + links.txt ({len(links)} link(s))")

    print(f"\nDone. {failures} item(s) failed." if failures else "\nDone.")


def main():
    p = argparse.ArgumentParser(description="Download Canvas course modules.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("courses", help="list your active courses").set_defaults(func=cmd_courses)

    pm = sub.add_parser("modules", help="list modules in a course")
    pm.add_argument("course_id")
    pm.set_defaults(func=cmd_modules)

    pd = sub.add_parser("download", help="download modules in a course")
    pd.add_argument("course_id")
    pd.add_argument("-o", "--output", default=str(DEFAULT_OUTPUT),
                    help=f"output directory (default: {DEFAULT_OUTPUT})")
    pd.add_argument("-m", "--module", action="append",
                    help="module number or name substring; repeatable (default: all)")
    pd.set_defaults(func=cmd_download)

    args = p.parse_args()
    if not BASE_URL or not TOKEN:
        die("set CANVAS_URL and CANVAS_TOKEN environment variables (see --help)")
    try:
        args.func(args)
    except urllib.error.HTTPError as e:
        die(f"HTTP {e.code} {e.reason} for {e.url}")


if __name__ == "__main__":
    main()
