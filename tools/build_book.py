#!/usr/bin/env python
"""Build a printable, self-contained HTML book from Markdown chapters.

Design goals (see PLAN.md §1c):
  * one self-contained .html file, no external CSS/JS, prints on A4
  * Mermaid fences are pre-rendered to inline SVG (no JavaScript needed)
  * code is syntax-highlighted and WRAPS (never a horizontal scrollbar)
  * `::: kind Title` blocks become styled, colour-coded callouts
  * auto table of contents from headings

Everything used here already ships with the shared .venv (mistune, jinja2,
pygments); `mmdc` is optional and only needed for diagrams.

Usage:
    .venv/bin/python tools/build_book.py                     # handbook
    .venv/bin/python tools/build_book.py --src mission-dbt/book/chapters \
        --out mission-dbt/book/build/handbook.html
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import mistune
from jinja2 import Template
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parents[1]
FORMATTER = HtmlFormatter(cssclass="codehilite", style="tango", nowrap=False)

CALLOUTS = {
    "story": ("🛰️", "Mission brief"),
    "concept": ("💡", "Concept"),
    "gotcha": ("⚠️", "Hazard"),
    "try": ("🔭", "Hands-on"),
    "quiz": ("🧠", "Systems check"),
    "checkpoint": ("✅", "Go / No-Go"),
    "note": ("📎", "Note"),
}

TEMPLATE = Template("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }}</title>
<style>
{{ css }}
{{ pygments_css }}
</style>
</head>
<body>
<nav class="site-nav no-print" aria-label="Site">
  <a class="site-nav-brand" href="../index.html">🛰️ Ground Control</a>
  <span class="site-nav-links">
    <a href="../index.html">Home</a>
    <a href="handbook.html" aria-current="page">Handbook</a>
    <a href="reference.html">Reference</a>
    <a href="https://github.com/malikb0/ground-control-dbt">GitHub</a>
  </span>
</nav>
<header class="cover">
  <p class="kicker">{{ kicker }}</p>
  <h1>{{ title }}</h1>
  <p class="subtitle">{{ subtitle }}</p>
  <p class="meta">{{ meta }}</p>
</header>
<nav class="toc no-print">
  <h2>Contents</h2>
  <ol>
  {% for level, slug, text in toc %}
    <li class="toc-l{{ level }}"><a href="#{{ slug }}">{{ text }}</a></li>
  {% endfor %}
  </ol>
</nav>
{% for chapter in chapters %}
<section class="chapter">
{{ chapter }}
</section>
{% endfor %}
</body>
</html>
""")


# --------------------------------------------------------------------------- #
# Markdown extension: ::: callouts  ->  HTML comment markers  ->  styled divs
# --------------------------------------------------------------------------- #
def render_cards(items: list[str]) -> str:
    cards: list[str] = []
    for raw in items:
        item = raw.strip()
        if not item.startswith("-"):
            continue
        body = item[1:].strip()
        label, _, text = body.partition("|")
        cards.append(
            f'<div class="card"><h4>{label.strip()}</h4><p>{text.strip()}</p></div>'
        )
    return '<div class="cards">' + "".join(cards) + "</div>"


def preprocess(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^:::\s*([A-Za-z]+)\s*(.*)$", line.rstrip())
        kind = m.group(1).lower() if m else ""
        if kind in CALLOUTS:
            out.append(f"<!--callout:{kind}|{m.group(2).strip()}-->")
            i += 1
            continue
        if kind == "cards":
            i += 1
            items: list[str] = []
            while i < len(lines) and lines[i].strip() != ":::":
                items.append(lines[i])
                i += 1
            i += 1  # consume the closing :::
            out.append(render_cards(items))
            continue
        if line.strip() == ":::":
            out.append("<!--/callout-->")
            i += 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out)


def expand_callouts(html: str) -> str:
    def opener(m: re.Match) -> str:
        kind, title = m.group(1), m.group(2)
        icon, default = CALLOUTS[kind]
        return (
            f'<div class="callout callout-{kind}">'
            f'<p class="callout-title">{icon} {title or default}</p>'
        )

    html = re.sub(r"<!--callout:([a-z]+)\|(.*?)-->", opener, html)
    return html.replace("<!--/callout-->", "</div>")


# --------------------------------------------------------------------------- #
# Rendering: Mermaid -> inline SVG, other code -> Pygments
# --------------------------------------------------------------------------- #
def render_mermaid(code: str, cache_dir: Path) -> str:
    key = hashlib.sha1(code.encode("utf-8")).hexdigest()[:16]
    cache_dir.mkdir(parents=True, exist_ok=True)
    svg_path = cache_dir / f"{key}.svg"
    if not svg_path.exists():
        try:
            with tempfile.TemporaryDirectory() as tmp:
                mmd = Path(tmp) / "d.mmd"
                out = Path(tmp) / "d.svg"
                mmd.write_text(code)
                subprocess.run(
                    ["mmdc", "-i", str(mmd), "-o", str(out)],
                    check=True, capture_output=True, timeout=180,
                )
                svg_path.write_text(out.read_text())
        except Exception as exc:  # noqa: BLE001 - fall back to readable source
            print(f"  ! mermaid render failed ({exc}); falling back to code block",
                  file=sys.stderr)
            return f'<pre class="mermaid-source">{mistune.util.escape(code)}</pre>'
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg_path.read_text()).strip()
    svg = re.sub(r'\swidth="100%"', "", svg, count=1)
    return f'<figure class="diagram">{svg}</figure>'


def render_code(code: str, lang: str) -> str:
    try:
        lexer = get_lexer_by_name(lang) if lang else TextLexer()
    except ClassNotFound:
        lexer = TextLexer()
    return highlight(code, lexer, FORMATTER)


class BookRenderer(mistune.HTMLRenderer):
    def __init__(self, cache_dir: Path):
        super().__init__(escape=False)
        self.cache_dir = cache_dir

    def block_code(self, code: str, info: str | None = None) -> str:
        lang = info.strip().split()[0].lower() if info and info.strip() else ""
        if lang == "mermaid":
            return render_mermaid(code, self.cache_dir)
        return render_code(code, lang)


# --------------------------------------------------------------------------- #
# Headings / TOC
# --------------------------------------------------------------------------- #
def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "section"


def inject_kicker(html: str, label: str) -> str:
    """Prepend a styled kicker before the chapter's first <h1>."""
    return re.sub(
        r"(<h1[^>]*>)",
        f'<p class="chapter-kicker">{label}</p>\\1',
        html, count=1,
    )


def add_ids_and_toc(html: str) -> tuple[str, list[tuple[int, str, str]]]:
    toc: list[tuple[int, str, str]] = []

    def repl(m: re.Match) -> str:
        level, inner = int(m.group(1)), m.group(2)
        plain = re.sub(r"<[^>]+>", "", inner)
        slug = slugify(plain)
        if level in (2, 3):
            toc.append((level, slug, plain))
        return f'<h{level} id="{slug}">{inner}</h{level}>'

    html = re.sub(r"<h([123])>(.*?)</h\1>", repl, html, flags=re.S)
    return html, toc


# --------------------------------------------------------------------------- #
def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def build(src: Path, out: Path, title: str, subtitle: str, meta: str,
          kicker: str, css_arg: Path | None = None) -> None:
    md = mistune.create_markdown(
        renderer=BookRenderer(out.parent / ".mmdc-cache"),
        plugins=["table", "strikethrough", "task_lists", "url"],
    )

    chapters_md = sorted(
        p for p in src.glob("*.md") if not p.name.startswith("_")
    )
    if not chapters_md:
        sys.exit(f"no chapters found in {src}")

    chapters: list[str] = []
    toc: list[tuple[int, str, str]] = []
    for path in chapters_md:
        raw = preprocess(path.read_text())
        html = expand_callouts(md(raw))
        html, chapter_toc = add_ids_and_toc(html)
        stem = path.name[:2]
        label = f"MISSION {stem}" if stem.isdigit() else "FIELD REFERENCE"
        html = inject_kicker(html, label)
        chapters.append(html)
        toc.extend(chapter_toc)
        print(f"  + {path.name}")

    css = None
    for candidate in (
        css_arg,
        src / "_style.css",
        src.parent / "_style.css",
        ROOT / "mission-dbt" / "book" / "_style.css",
    ):
        if candidate and Path(candidate).exists():
            css = Path(candidate).read_text()
            break
    if css is None:
        sys.exit("no _style.css found — pass one with --css")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        TEMPLATE.render(
            title=title, subtitle=subtitle, meta=meta, kicker=kicker,
            css=css,
            pygments_css=FORMATTER.get_style_defs(".codehilite"),
            toc=toc, chapters=chapters,
        )
    )
    print(f"\n✅ wrote {_rel(out)}  "
          f"({out.stat().st_size / 1024:.1f} KB, {len(chapters)} chapter(s))")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build a printable HTML book.")
    ap.add_argument("--src", default=str(ROOT / "mission-dbt" / "book" / "chapters"),
                    type=Path)
    ap.add_argument("--out",
                    default=str(ROOT / "mission-dbt" / "book" / "build" / "handbook.html"),
                    type=Path)
    ap.add_argument("--css", default=None, type=Path)
    ap.add_argument("--kicker", default="Ground Control · Mission Data Ops")
    ap.add_argument("--title", default="Ground Control")
    ap.add_argument("--subtitle",
                    default="A beginner's guide to dbt — from raw telemetry to trusted decisions.")
    ap.add_argument("--meta", default="dbt Core · DuckDB · printable A4 edition")
    args = ap.parse_args()
    build(args.src.resolve(), args.out.resolve(), args.title, args.subtitle,
          args.meta, args.kicker, args.css)


if __name__ == "__main__":
    main()
