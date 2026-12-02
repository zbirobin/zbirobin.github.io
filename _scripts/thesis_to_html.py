#!/usr/bin/env python3
"""Convert the PhD thesis LaTeX sources into web pages for this Jekyll site.

Usage:
    python3 _scripts/thesis_to_html.py <compiled-latex-dir> [--no-images]

<compiled-latex-dir> must contain my_thesis.tex already compiled once
(pdflatex + bibtex), because numbering is read from the .aux files and the
reference list from my_thesis.bbl.

Outputs (relative to the repository root):
    _pages/thesis/*.html     one page per chapter + appendix + references
    _data/thesis.yml         chapter list used by the landing page and layout
    assets/thesis/img/...    converted figures
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

REPO = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
DO_IMAGES = "--no-images" not in sys.argv
PAGES_DIR = REPO / "_pages" / "thesis"
IMG_DIR = REPO / "assets" / "thesis" / "img"
IMG_URL = "/assets/thesis/img"
BASE = "/thesis"

WARN = []


def warn(msg):
    WARN.append(msg)


# --------------------------------------------------------------------------
# Chapters
# --------------------------------------------------------------------------
CHAPTERS = [
    # file, slug, number
    ("main/ch1_Introduction.tex", "introduction", "1"),
    ("main/ch2_Relatedwork.tex", "related-work", "2"),
    ("main/ch3.tex", "presence-only-loss", "3"),
    ("main/ch4.tex", "masksdm", "4"),
    ("main/ch5.tex", "miam", "5"),
    ("main/ch6.tex", "ciso", "6"),
    ("main/ch7.tex", "deepsdms-perspective", "7"),
    ("main/ch8_Synthesis.tex", "synthesis", "8"),
    ("tail/appendix.tex", "appendix", "A"),
]

# Chapters that are not shown yet (e.g. manuscript under review). The page is
# replaced by an explicit notice; links into it point to the notice. Remove an
# entry here once the paper is published and run the script again.
HIDDEN_CHAPTERS = {
    "7": "This chapter is based on a manuscript that is currently under review. "
         "Its full text will be made available here upon publication.",
}

# Publications of the thesis that have their own page on this website.
SITE_PAGES = {
    "zbinden2024selection": "/publications/pseudo_absences/",
    "zbinden2024masksdm": "/publications/masksdm/",
    "zbinden2026masksdm": "/publications/masksdm/",
    "abdelwahed2026ciso": "/publications/ciso/",
    "zbinden2026miam": "/publications/miam/",
    "xu2026geofar": "https://eceo-epfl.github.io/GeoFAR/",
}

# Paper links for the author's own publications (same as on /publications/).
PAPER_LINKS = {
    "zbinden2024selection": "https://www.sciencedirect.com/science/article/pii/S1574954124001651",
    "zbinden2024imbalance": "https://www.sciencedirect.com/science/article/pii/S1574954124001651",
    "zbinden2023exploring": "https://www.climatechange.ai/papers/iclr2023/46",
    "zbinden2024masksdm": "https://link.springer.com/chapter/10.1007/978-3-031-92387-6_14",
    "zbinden2026masksdm": "https://besjournals.onlinelibrary.wiley.com/doi/10.1111/2041-210x.70200",
    "zbinden2026miam": "https://openreview.net/forum?id=oljjAkgZN4",
    "abdelwahed2026ciso": "https://besjournals.onlinelibrary.wiley.com/doi/10.1111/2041-210x.70238",
    "xu2026geofar": "https://openreview.net/forum?id=0WHpOekph0",
    "russwurm2024locationencoding": "https://openreview.net/forum?id=PudduufFLa",
    "vanalli2026migrating": "https://onlinelibrary.wiley.com/doi/10.1111/gcb.70805",
    "van2024multi": "https://link.springer.com/chapter/10.1007/978-3-031-92387-6_10",
    "van2026multi": "https://www.sciencedirect.com/science/article/pii/S1574954126002050",
}
SITE_PAGES["arens2026sage"] = "https://earens.github.io/sage/"
SITE_PAGES["russwurm2024locationencoding"] = "https://marcrusswurm.com/locationencoder/"

# --------------------------------------------------------------------------
# Small LaTeX helpers
# --------------------------------------------------------------------------


def strip_comments(s):
    out = []
    for line in s.split("\n"):
        i = 0
        while True:
            j = line.find("%", i)
            if j < 0:
                out.append(line)
                break
            # count preceding backslashes
            k = j - 1
            n = 0
            while k >= 0 and line[k] == "\\":
                n += 1
                k -= 1
            if n % 2 == 1:
                i = j + 1
                continue
            out.append(line[:j])
            # a comment eats the newline: mark so the line joins the next
            out.append("\x01")
            break
    s = "\n".join(out)
    s = s.replace("\n\x01\n", "")
    s = s.replace("\x01", "")
    return s


def read_group(s, i, open_="{", close="}"):
    """s[i] must be open_. Returns (content, index after closing)."""
    assert s[i] == open_, (s[i : i + 30], open_)
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == open_:
            depth += 1
        elif c == close:
            depth -= 1
            if depth == 0:
                return s[i + 1 : j], j + 1
        elif open_ == "[" and c == "{":
            _, j = read_group(s, j)
            continue
        j += 1
    raise ValueError("unbalanced group: " + s[i : i + 80])


def skip_ws(s, i):
    while i < len(s) and s[i] in " \t\n":
        i += 1
    return i


def find_env_end(s, name, start):
    """start: index right after \\begin{name}. Returns (body, index after \\end{name})."""
    b = "\\begin{" + name + "}"
    e = "\\end{" + name + "}"
    depth = 1
    i = start
    while True:
        nb = s.find(b, i)
        ne = s.find(e, i)
        if ne < 0:
            raise ValueError("no end for " + name)
        if 0 <= nb < ne:
            depth += 1
            i = nb + len(b)
        else:
            depth -= 1
            if depth == 0:
                return s[start:ne], ne + len(e)
            i = ne + len(e)


def unwrap(s, name, drop):
    """Replace \\name{a1}..{a_drop}{keep} by keep (also optional args)."""
    pat = "\\" + name
    i = 0
    while True:
        j = s.find(pat, i)
        if j < 0:
            return s
        k = j + len(pat)
        if k < len(s) and s[k].isalpha():
            i = k
            continue
        try:
            k = skip_ws(s, k)
            while k < len(s) and s[k] == "[":
                _, k = read_group(s, k, "[", "]")
                k = skip_ws(s, k)
            for _ in range(drop):
                k = skip_ws(s, k)
                if s[k] == "{":
                    _, k = read_group(s, k)
                else:
                    k += 1
            k = skip_ws(s, k)
            keep, k = read_group(s, k)
        except (ValueError, IndexError, AssertionError):
            i = j + 1
            continue
        s = s[:j] + keep + s[k:]
        i = j


def expand_inputs(s, base):
    def rep(m):
        p = base / m.group(1)
        if p.suffix != ".tex":
            p = p.with_suffix(".tex")
        if not p.exists():
            warn("missing input " + str(p))
            return ""
        return expand_inputs(strip_comments(p.read_text(encoding="utf-8")), base)

    return re.sub(r"\\input\{([^}]+)\}", rep, s)


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def slug_id(label):
    return re.sub(r"[^A-Za-z0-9_-]+", "-", label).strip("-")


# --------------------------------------------------------------------------
# Accents / colours / symbols
# --------------------------------------------------------------------------
ACCENTS = {
    "'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303",
    "c": "\u0327", "=": "\u0304", ".": "\u0307", "u": "\u0306", "v": "\u030c",
    "H": "\u030b", "r": "\u030a", "k": "\u0328",
}
SYMBOLS = {
    "o": "ø", "O": "Ø", "ss": "ß", "ae": "æ", "AE": "Æ", "oe": "œ", "OE": "Œ",
    "aa": "å", "AA": "Å", "l": "ł", "L": "Ł", "i": "ı", "j": "ȷ",
    "&": "&amp;", "%": "%", "_": "_", "#": "#", "$": "$", "{": "{", "}": "}",
    "ldots": "…", "dots": "…", "textellipsis": "…", "S": "§", "P": "¶",
    "textendash": "–", "textemdash": "—", "textquoteright": "’", "textbar": "|",
    "textasciitilde": "~", "textless": "&lt;", "textgreater": "&gt;",
    "copyright": "©", "textregistered": "®", "texttrademark": "™",
    "textdegree": "°", "degree": "°", "times": "×", "pm": "±",
    "cmark": '<span class="tick">✔</span>', "xmark": '<span class="cross">✘</span>',
    "checkmark": "✓", "today": "", "LaTeX": "LaTeX", "TeX": "TeX",
    " ": " ", ",": "\u2009", ";": "\u2005", ":": "\u2005", "!": "", "/": "",
    "-": "", "@": "", "quad": "\u2003", "qquad": "\u2003\u2003", "\\": "<br>",
    "newline": "<br>", "linebreak": "", "break": "",
    "textasciicircum": "^", "textbackslash": "\\",
}
DINGS = {"51": "✓", "52": "✔", "55": "✗", "56": "✘", "108": "●", "109": "○",
         "72": "★", "73": "☆"}

COLORS = {
    "black": (0, 0, 0), "white": (255, 255, 255), "gray": (128, 128, 128),
    "red": (255, 0, 0), "green": (0, 128, 0), "blue": (0, 0, 255),
    "orange": (255, 128, 0), "lightgray": (191, 191, 191), "darkgray": (64, 64, 64),
    "mygray": (237, 237, 237), "colA": (255, 255, 255), "colB": (242, 242, 242),
    "colAvg": (255, 255, 255), "pastelGreen": (177, 218, 204), "mygreen": (53, 88, 13),
    "rqone": (0xAB, 0x4E, 0x68), "rqtwo": (0x80, 0xA1, 0xC1), "rqthree": (0xB0, 0x71, 0x56),
    "ForestGreen": (34, 139, 34), "RoyalBlue": (65, 105, 225), "BrickRed": (182, 50, 28),
    "cyan": (0, 255, 255), "magenta": (255, 0, 255), "yellow": (255, 255, 0),
    "brown": (165, 42, 42), "purple": (128, 0, 128), "teal": (0, 128, 128),
    "violet": (238, 130, 238), "olive": (128, 128, 0),
}


def css_color(spec):
    spec = spec.strip()
    m = re.match(r"^\[(?:HTML|html)\]\{?([0-9A-Fa-f]{6})\}?$", spec)
    if m:
        return "#" + m.group(1)
    parts = spec.split("!")
    try:
        base = COLORS[parts[0]]
    except KeyError:
        warn("unknown colour " + spec)
        return None
    if len(parts) >= 2:
        pct = float(parts[1]) / 100
        other = COLORS.get(parts[2], (255, 255, 255)) if len(parts) >= 3 else (255, 255, 255)
        base = tuple(round(b * pct + o * (1 - pct)) for b, o in zip(base, other))
    return "#%02x%02x%02x" % base


# --------------------------------------------------------------------------
# Bibliography
# --------------------------------------------------------------------------


def parse_bib(path):
    """Minimal .bib reader: returns {key: {field: value}}."""
    s = path.read_text(encoding="utf-8")
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", s):
        typ, key = m.group(1).lower(), m.group(2)
        if typ in ("comment", "string", "preamble"):
            continue
        i = m.start() + s[m.start():].index("{")
        try:
            body, _ = read_group(s, i)
        except ValueError:
            continue
        fields = {}
        j = body.index(",") + 1
        while True:
            fm = re.compile(r"\s*(\w[\w-]*)\s*=\s*").match(body, j)
            if not fm:
                break
            name = fm.group(1).lower()
            k = fm.end()
            if k < len(body) and body[k] == "{":
                val, k = read_group(body, k)
            elif k < len(body) and body[k] == '"':
                e = body.index('"', k + 1)
                val, k = body[k + 1 : e], e + 1
            else:
                vm = re.compile(r"[^,}\s]+").match(body, k)
                val, k = (vm.group(0), vm.end()) if vm else ("", k)
            fields[name] = val.strip()
            cm = re.compile(r"\s*,?").match(body, k)
            j = cm.end()
        entries[key] = fields
    return entries


def parse_bbl(path):
    s = path.read_text(encoding="utf-8")
    items = {}
    order = []
    parts = re.split(r"\\bibitem\[", s)[1:]
    for p in parts:
        # label is balanced in brackets
        lab, k = read_group("[" + p, 0, "[", "]")
        k -= 1
        km = re.match(r"\{([^}]+)\}", p[k:])
        key = km.group(1)
        body = p[k + km.end():]
        body = body.replace("\\end{thebibliography}", "")
        body = body.replace("\\newblock", " ")
        body = re.sub(r"\s+", " ", body).strip()
        lab = lab.replace("~", " ").replace("\n", " ")
        lab = re.sub(r"\s+", " ", lab)
        if ", " in lab:
            author, year = lab.rsplit(", ", 1)
        else:
            author, year = lab, ""
        items[key] = {"author": author, "year": year, "tex": body}
        order.append(key)
    return items, order


# --------------------------------------------------------------------------
# Labels from aux
# --------------------------------------------------------------------------


def parse_aux(src):
    labels = {}
    for aux in list(src.glob("main/*.aux")) + list(src.glob("tail/*.aux")) + [src / "my_thesis.aux"]:
        if not aux.exists():
            continue
        t = aux.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"\\newlabel\{([^}]+)@cref\}\{\{\[([^\]]*)\]\[[^\]]*\]\[[^\]]*\]([^}]*)\}", t):
            name, typ, num = m.group(1), m.group(2), m.group(3)
            labels[name] = (typ, num)
    return labels


# --------------------------------------------------------------------------
# Image conversion
# --------------------------------------------------------------------------
_img_cache = {}


def convert_image(rel, trim=None, page_slug="misc"):
    key = (rel, trim)
    if key in _img_cache:
        return _img_cache[key]
    p = SRC / rel
    if not p.suffix or not p.exists():
        for ext in (".pdf", ".png", ".jpg", ".jpeg", ".svg"):
            if (SRC / (rel + ext)).exists():
                p = SRC / (rel + ext)
                break
    if not p.exists():
        warn("missing image " + rel)
        _img_cache[key] = None
        return None
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", p.stem)
    outdir = IMG_DIR / page_slug
    outdir.mkdir(parents=True, exist_ok=True)
    w = h = None
    ext = p.suffix.lower()
    if ext == ".svg":
        out = outdir / (stem + ".svg")
        if DO_IMAGES:
            tmp = outdir / (".tmp_" + out.name)
            shutil.copy(p, tmp)
            os.replace(tmp, out)
    elif ext == ".pdf":
        svg_out = outdir / (stem + ".svg")
        web_out = outdir / (stem + ".webp")
        out = None
        if not DO_IMAGES:
            out = svg_out if svg_out.exists() else web_out
        else:
            if not trim:
                tmp_svg = outdir / (".tmp_" + svg_out.name)
                subprocess.run(["pdftocairo", "-svg", "-f", "1", "-l", "1", str(p), str(tmp_svg)],
                               check=True, capture_output=True)
                if tmp_svg.stat().st_size <= 450_000:
                    os.replace(tmp_svg, svg_out)
                    out = svg_out
                else:
                    tmp_svg.unlink()
            if out is None:
                tmp = outdir / (".tmp_" + stem)
                subprocess.run(["pdftoppm", "-r", "220", "-png", "-f", "1", "-l", "1", "-singlefile",
                                str(p), str(tmp)], check=True, capture_output=True)
                im = Image.open(str(tmp) + ".png")
                if trim:
                    l, b, r, t = trim
                    sc = 220 / 72
                    W, H = im.size
                    im = im.crop((round(l * sc), round(t * sc), W - round(r * sc), H - round(b * sc)))
                im = shrink(im)
                save_webp(im, web_out)
                os.remove(str(tmp) + ".png")
                out = web_out
    else:
        out = outdir / (stem + ".webp")
        if DO_IMAGES:
            im = Image.open(p)
            im = shrink(im)
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGBA")
            save_webp(im, out)
    if out is not None and out.exists():
        if out.suffix == ".webp":
            with Image.open(out) as im:
                w, h = im.size
        else:
            m = re.search(r'width="([\d.]+)(?:pt)?"\s+height="([\d.]+)(?:pt)?"', out.read_text(errors="ignore")[:2000])
            if m:
                w, h = round(float(m.group(1))), round(float(m.group(2)))
    url = (IMG_URL + "/" + page_slug + "/" + out.name) if out else None
    _img_cache[key] = (url, w, h)
    return _img_cache[key]


def save_webp(im, out):
    """Write atomically, so a running `jekyll serve` never copies a partial file."""
    tmp = out.parent / (".tmp_" + out.name)
    im.save(tmp, "WEBP", quality=90, method=6)
    os.replace(tmp, out)


def shrink(im, maxw=2000):
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    return im


# --------------------------------------------------------------------------
# The converter
# --------------------------------------------------------------------------
BLOCK_ENVS = (
    "figure*", "figure", "table*", "table", "wraptable", "wrapfigure", "equation*", "equation",
    "align*", "align", "gather*", "gather", "multline*", "multline", "itemize", "enumerate",
    "description", "quote", "quotation", "tcolorbox", "minipage", "center", "algorithm",
    "minted", "tabular*", "tabularx", "tabular", "subfigure", "otherlanguage", "flushleft",
    "flushright", "verbatim",
)
BLOCK_RE = re.compile(
    r"\\begin\{(" + "|".join(re.escape(e) for e in BLOCK_ENVS) + r")\}"
    r"|\\\[|\$\$"
    r"|\\(chapter|section|subsection|subsubsection|paragraph)(\*?)(?![a-zA-Z])"
    r"|\\captionof\*?(?![a-zA-Z])"
)
MATH_ENVS = {"equation", "equation*", "align", "align*", "gather", "gather*", "multline", "multline*"}

CREF_NAMES = {
    "figure": ("Fig.", "Figs.", "Figure", "Figures"),
    "subfigure": ("Fig.", "Figs.", "Figure", "Figures"),
    "table": ("Tab.", "Tabs.", "Table", "Tables"),
    "section": ("Sec.", "Secs.", "Section", "Sections"),
    "subsection": ("Sec.", "Secs.", "Section", "Sections"),
    "subsubsection": ("Sec.", "Secs.", "Section", "Sections"),
    "chapter": ("Chapter", "Chapters", "Chapter", "Chapters"),
    "appendix": ("Appendix", "Appendices", "Appendix", "Appendices"),
    "equation": ("Eq.", "Eqs.", "Equation", "Equations"),
    "algorithm": ("Alg.", "Algs.", "Algorithm", "Algorithms"),
    "box": ("Box", "Boxes", "Box", "Boxes"),
    "enumi": ("item", "items", "Item", "Items"),
}


class Page:
    def __init__(self, slug, number, conv):
        self.slug = slug
        self.number = number
        self.conv = conv
        self.sec = [0, 0, 0]
        self.fig = 0
        self.tab = 0
        self.eq = 0
        self.alg = 0
        self.fn = []
        self.cited = []
        self.toc = []
        self.title = ""
        self.based_on = []
        self.first_figure = None

    def cite(self, key):
        if key not in self.cited:
            self.cited.append(key)


class Converter:
    def __init__(self, labels, bbl, bib, label_page):
        self.labels = labels
        self.bbl = bbl
        self.bib = bib
        self.label_page = label_page
        self.page = None
        self.hidden_slugs = set()

    # ------------------------------------------------------------------ refs
    def ref_url(self, label):
        page = self.label_page.get(label)
        if page is None:
            warn("label without page: " + label)
            return "#"
        anchor = slug_id(label)
        if label.startswith("ch:") or page in self.hidden_slugs:
            return f"{BASE}/{page}/"
        if page == self.page.slug:
            return "#" + anchor
        return f"{BASE}/{page}/#{anchor}"

    def label_info(self, label):
        if label.startswith("box:"):
            return ("box", "1")
        if label in self.labels:
            typ, num = self.labels[label]
            if typ == "subfigure":
                typ = "figure"
            return (typ, num)
        warn("undefined label " + label)
        return ("section", "??")

    def render_cref(self, keys, capital, short_override=None):
        keys = [k.strip() for k in keys.split(",") if k.strip()]
        groups = []
        for k in keys:
            typ, num = self.label_info(k)
            if groups and groups[-1][0] == typ:
                groups[-1][1].append((k, num))
            else:
                groups.append((typ, [(k, num)]))
        out = []
        for typ, items in groups:
            names = CREF_NAMES.get(typ, (typ, typ + "s", typ.capitalize(), typ.capitalize() + "s"))
            name = names[3 if len(items) > 1 else 2] if capital else names[1 if len(items) > 1 else 0]
            fmt = (lambda n: f"({n})") if typ == "equation" else (lambda n: n)
            links = [f'<a class="xref" href="{attr(self.ref_url(k))}">{fmt(n)}</a>' for k, n in items]
            if len(items) == 1:
                out.append(f'<a class="xref" href="{attr(self.ref_url(items[0][0]))}">{name}&nbsp;{fmt(items[0][1])}</a>')
            else:
                out.append(name + "&nbsp;" + ", ".join(links[:-1]) + " and " + links[-1])
        if len(out) == 1:
            return out[0]
        return ", ".join(out[:-1]) + " and " + out[-1]

    def render_ref(self, label, paren=False):
        typ, num = self.label_info(label)
        n = f"({num})" if paren else num
        return f'<a class="xref" href="{attr(self.ref_url(label))}">{n}</a>'

    # ----------------------------------------------------------------- cites
    def cite_one(self, key, mode):
        item = self.bbl.get(key)
        if item is None:
            warn("unknown citation " + key)
            return "<span class=\"cite missing\">?</span>"
        self.page.cite(key)
        a, y = self.inline(item["author"]), self.inline(item["year"])
        txt = {"p": f"{a}, {y}", "alp": f"{a}, {y}", "t": f"{a} ({y})", "author": a, "year": y}[mode]
        return f'<a class="cite" href="#ref-{attr(key)}" data-ref="{attr(key)}">{txt}</a>'

    def render_cite(self, cmd, opts, keys):
        keys = [k.strip() for k in keys.split(",") if k.strip()]
        mode = {"citep": "p", "cite": "t", "citet": "t", "citealp": "alp", "citeauthor": "author",
                "citeyear": "year", "citeyearpar": "year"}[cmd]
        pre = post = ""
        if len(opts) == 1:
            post = self.inline(opts[0])
        elif len(opts) == 2:
            pre, post = self.inline(opts[0]), self.inline(opts[1])
        parts = [self.cite_one(k, mode) for k in keys]
        sep = "; " if mode in ("p", "alp", "t") else ", "
        body = sep.join(parts)
        if pre:
            body = pre + " " + body
        if post:
            body = body + ", " + post
        if mode == "p" or cmd == "citeyearpar":
            return "(" + body + ")"
        return body

    def bibentry_html(self, key):
        item = self.bbl.get(key)
        if item is None:
            warn("unknown bibentry " + key)
            return ""
        return self.bib_text(key)

    def bib_text(self, key):
        item = self.bbl[key]
        saved = self.page.cited[:]
        txt = self.inline(item["tex"])
        self.page.cited = saved
        return txt

    def bib_links(self, key):
        f = self.bib.get(key, {})
        links = []
        if key in SITE_PAGES:
            ext = ' target="_blank" rel="noopener"' if SITE_PAGES[key].startswith("http") else ""
            links.append(f'<a class="ref-link site" href="{SITE_PAGES[key]}"{ext}>Project page</a>')
        if key in PAPER_LINKS:
            links.append(f'<a class="ref-link" href="{PAPER_LINKS[key]}" target="_blank" rel="noopener">Paper</a>')
            return " ".join(links)
        doi = f.get("doi", "").strip()
        if doi:
            doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi).replace("\\_", "_")
            links.append(f'<a class="ref-link" href="https://doi.org/{attr(doi)}" target="_blank" rel="noopener">DOI</a>')
        url = f.get("url", "").strip().replace("\\_", "_").replace("\\%", "%")
        if url and (not doi or doi not in url):
            links.append(f'<a class="ref-link" href="{attr(url)}" target="_blank" rel="noopener">Link</a>')
        if not doi and not url and "under review" not in self.bbl.get(key, {}).get("tex", ""):
            title = re.sub(r"[{}\\]", "", f.get("title", ""))
            if title:
                q = re.sub(r"\s+", "+", title.strip())
                links.append(f'<a class="ref-link" href="https://scholar.google.com/scholar?q={attr(q)}" target="_blank" rel="noopener">Scholar</a>')
        return " ".join(links)

    # ----------------------------------------------------------------- math
    def math(self, s, display=False, env=None):
        p = self.page
        labels = re.findall(r"\\label\{([^}]+)\}", s)
        s = re.sub(r"\\label\{[^}]+\}", "", s)
        s = s.strip()
        if env is None:
            if display:
                return f'<div class="equation">\\[{esc(s)}\\]</div>'
            return f"\\({esc(s)}\\)"
        base = env.rstrip("*")
        starred = env.endswith("*")
        ids = []
        # number lines
        if base in ("align", "gather"):
            lines = split_top(s, "\\\\")
            new = []
            # labels per line
            for ln in lines:
                lab = re.findall(r"\\label\{([^}]+)\}", ln)
                if starred or "\\nonumber" in ln or "\\notag" in ln or not ln.strip():
                    new.append(ln.replace("\\nonumber", "").replace("\\notag", ""))
                    continue
                p.eq += 1
                num = f"{p.number}.{p.eq}"
                new.append(ln + f" \\tag{{{num}}}")
            # check labels against aux
            for lab in labels:
                ids.append(lab)
                self.check_num(lab, None)
            body = " \\\\ ".join(new)
            inner = "\\begin{aligned}" + body + "\\end{aligned}" if base == "align" else "\\begin{gathered}" + body + "\\end{gathered}"
            # MathJax: use align env directly so each line keeps its tag
            inner = f"\\begin{{{base}}}" + body + f"\\end{{{base}}}"
        else:
            body = s.replace("\\nonumber", "").replace("\\notag", "")
            if starred:
                inner = body
            else:
                p.eq += 1
                num = f"{p.number}.{p.eq}"
                for lab in labels:
                    self.check_num(lab, num)
                inner = body + f" \\tag{{{num}}}"
            ids = labels
            if base == "multline":
                inner = "\\begin{multline}" + inner + "\\end{multline}"
        anchors = "".join(f'<span id="{attr(slug_id(l))}" class="anchor"></span>' for l in ids)
        if base in ("align", "gather", "multline"):
            return f'<div class="equation">{anchors}{esc(inner)}</div>'
        return f'<div class="equation">{anchors}\\[{esc(inner)}\\]</div>'

    def check_num(self, label, num):
        if num is None or label not in self.labels:
            return
        if self.labels[label][1] != num:
            warn(f"numbering mismatch for {label}: aux={self.labels[label][1]} mine={num}")

    # --------------------------------------------------------------- inline
    def inline(self, s):
        out = []
        i = 0
        n = len(s)
        while i < n:
            c = s[i]
            if c == "\\":
                i, h = self.command(s, i)
                out.append(h)
            elif c == "{":
                try:
                    g, j = read_group(s, i)
                except ValueError:
                    i += 1
                    continue
                out.append(self.group(g))
                i = j
            elif c == "}":
                i += 1
            elif c == "$":
                if s.startswith("$$", i):
                    e = s.find("$$", i + 2)
                    out.append(self.math(s[i + 2 : e], display=True))
                    i = e + 2
                else:
                    e = i + 1
                    while e < n and not (s[e] == "$" and s[e - 1] != "\\"):
                        e += 1
                    out.append(self.math(s[i + 1 : e]))
                    i = e + 1
            elif c == "~":
                out.append("&nbsp;")
                i += 1
            elif c == "-":
                if s.startswith("---", i):
                    out.append("—")
                    i += 3
                elif s.startswith("--", i):
                    out.append("–")
                    i += 2
                else:
                    out.append("-")
                    i += 1
            elif c == "`":
                if s.startswith("``", i):
                    out.append("“")
                    i += 2
                else:
                    out.append("‘")
                    i += 1
            elif c == "'" and s.startswith("''", i):
                out.append("”")
                i += 2
            elif c == "'":
                out.append("’")
                i += 1
            elif c in "<>&":
                out.append(esc(c))
                i += 1
            elif c == "\n":
                out.append(" ")
                i += 1
            else:
                out.append(c)
                i += 1
        return "".join(out)

    def group(self, g):
        m = re.match(r"\s*\\(em|it|itshape|bf|bfseries|sc|scshape|tt|ttfamily|sffamily|small|footnotesize|scriptsize|large|Large|normalsize|centering|tiny|color\{[^}]*\})(?![a-zA-Z])", g)
        if m:
            rest = self.inline(g[m.end():])
            k = m.group(1)
            if k in ("em", "it", "itshape"):
                return f"<em>{rest}</em>"
            if k in ("bf", "bfseries"):
                return f"<strong>{rest}</strong>"
            if k in ("sc", "scshape"):
                return f'<span class="sc">{rest}</span>'
            if k in ("tt", "ttfamily"):
                return f"<code>{rest}</code>"
            if k.startswith("color"):
                col = css_color(k[6:-1])
                return f'<span style="color:{col}">{rest}</span>' if col else rest
            return rest
        return self.inline(g)

    def args(self, s, i, nopt=0, nreq=1):
        """Parse optional and required args after a command."""
        opts = []
        j = i
        for _ in range(nopt):
            k = skip_ws(s, j)
            if k < len(s) and s[k] == "[":
                o, j = read_group(s, k, "[", "]")
                opts.append(o)
        reqs = []
        for _ in range(nreq):
            j = skip_ws(s, j)
            if j < len(s) and s[j] == "{":
                r, j = read_group(s, j)
            elif j < len(s) and s[j] == "\\":
                m = re.compile(r"\\([a-zA-Z]+|.)").match(s, j)
                r, j = m.group(0), m.end()
            elif j < len(s):
                r, j = s[j], j + 1
            else:
                r = ""
            reqs.append(r)
        return opts, reqs, j

    def command(self, s, i):
        m = re.compile(r"\\([a-zA-Z@]+\*?|.)").match(s, i)
        if not m:
            return i + 1, ""
        name = m.group(1)
        j = m.end()
        if name in ("'", "`", "^", '"', "~", "=", ".") or (name in ACCENTS and name.isalpha() and j < len(s) and not s[j].isalpha() and name in "cuvHrk"):
            # accent
            k = skip_ws(s, j) if name.isalpha() else j
            if k < len(s) and s[k] == "{":
                g, k = read_group(s, k)
            elif k < len(s) and s[k] == "\\":
                mm = re.compile(r"\\([a-zA-Z]+)").match(s, k)
                g, k = (SYMBOLS.get(mm.group(1), mm.group(1)), mm.end())
            else:
                g, k = s[k : k + 1], k + 1
            g = g.replace("\\i", "i").replace("{", "").replace("}", "")
            import unicodedata
            return k, unicodedata.normalize("NFC", g[:1] + ACCENTS[name] + g[1:])
        if name in SYMBOLS:
            if name.isalpha():
                # eat the following space for word commands
                if j < len(s) and s[j] == " " and name not in ("quad", "qquad"):
                    j += 1
                if j + 1 < len(s) and s[j : j + 2] == "{}":
                    j += 2
            return j, SYMBOLS[name]
        h = HANDLERS.get(name.rstrip("*")) or HANDLERS.get(name)
        if h is None:
            warn("unknown command \\" + name)
            return j, ""
        return h(self, name, s, j)

    # --------------------------------------------------------------- blocks
    def body(self, s):
        """Convert a sequence of paragraphs and block elements."""
        out = []
        pos = 0
        para_buf = []
        while True:
            m = BLOCK_RE.search(s, pos)
            if not m:
                para_buf.append(s[pos:])
                break
            para_buf.append(s[pos : m.start()])
            if m.group(0).startswith("\\captionof"):
                # caption inside a minipage
                opts, reqs, j = self.args(s, m.end(), 0, 2)
                out.append(self.paragraphs("".join(para_buf)))
                para_buf = []
                out.append(f'<p class="caption-inline">{self.inline(reqs[1])}</p>')
                pos = j
                continue
            if m.group(2):  # heading
                kind = m.group(2)
                star = bool(m.group(3))
                opts, reqs, j = self.args(s, m.end(), 1, 1)
                if kind == "paragraph":
                    # run-in heading: starts a new paragraph
                    out.append(self.paragraphs("".join(para_buf)))
                    para_buf = [f"\x02{self.inline(reqs[0])}\x03 "]
                    pos = j
                    continue
                out.append(self.paragraphs("".join(para_buf)))
                para_buf = []
                # following label
                lm = re.compile(r"\s*\\label(?:\[[^\]]*\])?\{([^}]+)\}").match(s, j)
                label = None
                if lm:
                    label = lm.group(1)
                    j = lm.end()
                out.append(self.heading(kind, star, reqs[0], label))
                pos = j
                continue
            out.append(self.paragraphs("".join(para_buf)))
            para_buf = []
            tok = m.group(0)
            if tok == "\\[":
                e = s.find("\\]", m.end())
                out.append(self.math(s[m.end() : e], display=True))
                pos = e + 2
                continue
            if tok == "$$":
                e = s.find("$$", m.end())
                out.append(self.math(s[m.end() : e], display=True))
                pos = e + 2
                continue
            env = m.group(1)
            k = m.end()
            content, pos = find_env_end(s, env, k)
            out.append(self.env(env, content))
        out.append(self.paragraphs("".join(para_buf)))
        return "\n".join(x for x in out if x)

    def paragraphs(self, s):
        res = []
        for chunk in re.split(r"\n\s*\n|\\par(?![a-zA-Z])", s):
            h = self.inline(chunk).strip()
            h = re.sub(r"^(\s|&nbsp;|<br>)+|(\s|&nbsp;|<br>)+$", "", h)
            if not h:
                continue
            h = h.replace("\x02", '<strong class="runin">').replace("\x03", "</strong>")
            res.append(f"<p>{h}</p>")
        return "\n".join(res)

    def heading(self, kind, star, title, label):
        p = self.page
        level = {"chapter": 1, "section": 2, "subsection": 3, "subsubsection": 4}[kind]
        num = ""
        if kind == "chapter":
            p.title = self.inline(title)
            return ""  # rendered by the layout
        if not star and level == 4:
            p.sec[2] += 1
        elif not star:
            idx = level - 2
            p.sec[idx] += 1
            for k in range(idx + 1, 3):
                p.sec[k] = 0
            num = ".".join([p.number] + [str(x) for x in p.sec[: idx + 1]])
            if label:
                self.check_num(label, num)
        hid = slug_id(label) if label else ("sec-" + num.replace(".", "-") if num else "sec-" + slug_id(re.sub(r"\\[a-zA-Z]+", "", title).lower())[:40])
        t = self.inline(title)
        if level <= 3:
            p.toc.append((level, hid, num, t))
        numspan = f'<span class="secnum">{num}</span> ' if num else ""
        tag = f"h{level}"
        return f'<{tag} id="{attr(hid)}">{numspan}{t}<a class="headerlink" href="#{attr(hid)}" aria-label="Link to this section">#</a></{tag}>'

    # ------------------------------------------------------------------ envs
    def env(self, env, c):
        p = self.page
        if env in MATH_ENVS:
            return self.math(c, display=True, env=env)
        if env in ("itemize", "enumerate", "description"):
            return self.listenv(env, c)
        if env in ("quote", "quotation"):
            if "\\bibentry" in c:
                keys = re.findall(r"\\bibentry\{([^}]+)\}", c)
                cards = []
                for k in keys:
                    if k not in p.based_on:
                        p.based_on.append(k)
                    cards.append(self.pubcard(k))
                return "\n".join(cards)
            return f"<blockquote>{self.body(c)}</blockquote>"
        if env in ("wrapfigure", "wraptable"):
            c = re.sub(r"^\s*(\[[^\]]*\])?\s*\{[^}]*\}\s*(\[[^\]]*\])?\s*\{[^}]*\}", "", c, count=1)
        elif env in ("figure", "figure*", "table", "table*"):
            c = re.sub(r"^\s*\[[^\]]*\]", "", c, count=1)
        if env in ("figure", "figure*", "wrapfigure"):
            return self.figure(c)
        if env in ("table", "table*", "wraptable"):
            return self.table(c)
        if env in ("tabular", "tabular*", "tabularx"):
            return self.tabular(env, c)
        if env == "tcolorbox":
            title = ""
            k = skip_ws(c, 0)
            if k < len(c) and c[k] == "[":
                o, k = read_group(c, k, "[", "]")
                tm = re.search(r"title=\{([^}]*)\}", o)
                if tm:
                    title = tm.group(1)
                c = c[k:]
            lab = re.search(r"\\label\{([^}]+)\}", c)
            idattr = f' id="{attr(slug_id(lab.group(1)))}"' if lab else ""
            c = re.sub(r"\\label\{[^}]+\}", "", c)
            th = f'<div class="box-title">{self.inline(title)}</div>' if title else ""
            return f'<div class="tbox"{idattr}>{th}<div class="box-body">{self.body(c)}</div></div>'
        if env == "minipage":
            k = skip_ws(c, 0)
            while k < len(c) and c[k] == "[":
                _, k = read_group(c, k, "[", "]")
                k = skip_ws(c, k)
            w, k = read_group(c, k)
            width = parse_width(w)
            st = f' style="--w:{width:.0f}%"' if width else ""
            return f'<div class="minipage"{st}>{self.body(c[k:])}</div>'
        if env in ("center", "flushleft", "flushright", "otherlanguage"):
            if env == "otherlanguage":
                _, k = read_group(c, skip_ws(c, 0))
                c = c[k:]
            cls = {"center": "center", "flushleft": "left", "flushright": "right"}.get(env, "")
            return f'<div class="{cls}">{self.body(c)}</div>'
        if env == "algorithm":
            return self.algorithm(c)
        if env == "minted":
            _, k = read_group(c, skip_ws(c, 0)) if c.lstrip().startswith("[") is False and c.lstrip().startswith("{") else ("", 0)
            lang = ""
            mm = re.match(r"\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", c)
            if mm:
                lang = mm.group(1)
                c = c[mm.end():]
            return f'<pre class="code"><code class="language-{attr(lang)}">{esc(c.strip(chr(10)))}</code></pre>'
        if env == "verbatim":
            return f"<pre>{esc(c)}</pre>"
        if env == "subfigure":
            return self.subfigure(c)
        warn("unhandled env " + env)
        return self.body(c)

    def pubcard(self, key):
        txt = self.bibentry_html(key)
        links = self.bib_links(key)
        return f'<div class="pubcard"><div class="pubcard-text">{txt}</div><div class="pubcard-links">{links}</div></div>'

    def listenv(self, env, c):
        tag = {"itemize": "ul", "enumerate": "ol", "description": "dl"}[env]
        k = skip_ws(c, 0)
        cls = ""
        if k < len(c) and c[k] == "[":
            o, k = read_group(c, k, "[", "]")
            if "(" in o and ("a" in o or "i" in o):
                cls = ' class="paren-alpha"' if "a" in o else ' class="paren-roman"'
            elif "i)" in o or "(i" in o:
                cls = ' class="paren-roman"'
            c = c[k:]
        items = split_items(c)
        lis = []
        for it in items:
            label = None
            it2 = it
            if it.startswith("["):
                label, kk = read_group(it, 0, "[", "]")
                it2 = it[kk:]
            body = self.body(it2)
            body = re.sub(r"^<p>(.*?)</p>$", r"\1", body, flags=re.S) if body.count("<p>") == 1 and body.startswith("<p>") and body.endswith("</p>") else body
            if tag == "dl":
                lis.append(f"<dt>{self.inline(label or '')}</dt><dd>{body}</dd>")
            elif label is not None:
                lis.append(f'<li class="custom"><span class="li-label">{self.inline(label)}</span> {body}</li>')
            else:
                lis.append(f"<li>{body}</li>")
        return f"<{tag}{cls}>" + "\n".join(lis) + f"</{tag}>"

    # --------------------------------------------------------------- figures
    def take(self, c, cmd, nopt=1):
        """Remove the last top-level \\cmd{...} from c; returns (arg, c)."""
        idxs = [m.start() for m in re.finditer(re.escape("\\" + cmd) + r"(?![a-zA-Z*])", c)]
        if not idxs:
            return None, c
        # top-level only: ignore those inside subfigure/minipage envs
        for st in reversed(idxs):
            if depth_env(c, st) == 0:
                opts, reqs, j = self.args(c, st + len(cmd) + 1, nopt, 1)
                return reqs[0], c[:st] + c[j:]
        return None, c

    def figure(self, c):
        p = self.page
        if "\\begin{tcolorbox}" in c:
            c2 = re.sub(r"\\caption\{[^}]*\}", "", c)
            return self.body(c2)
        cap, c = self.take(c, "caption")
        labels = []
        while True:
            lab, c2 = self.take(c, "label", 0)
            if lab is None:
                break
            labels.append(lab)
            c = c2
        label = labels[-1] if labels else None
        num = None
        if cap is not None:
            p.fig += 1
            num = f"{p.number}.{p.fig}"
            if label:
                self.check_num(label, num)
        content = self.fig_content(c)
        fid = f' id="{attr(slug_id(label))}"' if label else ""
        caph = ""
        if cap is not None:
            caph = f'<figcaption><span class="fignum">Figure {num}.</span> {self.inline(cap)}</figcaption>'
        if cap is not None and p.first_figure is None:
            m = re.search(r'<img src="([^"]+)"', content)
            if m:
                p.first_figure = m.group(1)
        return f'<figure class="fig"{fid}>{content}{caph}</figure>'

    def fig_content(self, c):
        """Images, subfigures and minipages inside a figure."""
        parts = []
        pos = 0
        rx = re.compile(r"\\begin\{(subfigure|minipage|tabular|center)\}|\\includegraphics|\\includesvg")
        row = []
        while True:
            m = rx.search(c, pos)
            if not m:
                break
            if m.group(1):
                env = m.group(1)
                body, pos = find_env_end(c, env, m.end())
                if env == "subfigure":
                    row.append(self.subfigure(body))
                elif env == "minipage":
                    row.append(self.env("minipage", body))
                elif env == "center":
                    row.append(self.fig_content(body))
                else:
                    row.append(self.tabular(env, body))
            else:
                opts, reqs, pos = self.args(c, m.end(), 1, 1)
                row.append(self.img(reqs[0], opts[0] if opts else ""))
        if not row:
            return self.body(c)
        cls = "fig-row" if len(row) > 1 else "fig-single"
        return f'<div class="{cls}">' + "".join(row) + "</div>"

    def img(self, path, opts):
        trim = None
        tm = re.search(r"trim\s*=\s*\{?([\d.\s]+?)\}?\s*(?:,|$)", opts)
        if tm and "clip" in opts:
            vals = [float(x) for x in tm.group(1).split()]
            if len(vals) == 4 and any(vals):
                trim = tuple(vals)
        res = convert_image(path.strip(), trim, self.page.slug)
        if not res or not res[0]:
            return '<div class="img-missing">[figure]</div>'
        url, w, h = res
        width = None
        wm = re.search(r"width\s*=\s*([\d.]*)\s*\\(textwidth|linewidth|columnwidth)", opts)
        if wm:
            width = float(wm.group(1) or 1) * 100
        st = f' style="width:{min(width, 100):.0f}%"' if width and width < 99 else ""
        dims = f' width="{w}" height="{h}"' if w and h else ""
        alt = os.path.basename(path)
        return f'<a class="img-link" href="{url}" target="_blank" rel="noopener"{st}><img src="{url}" alt="{attr(alt)}" loading="lazy"{dims}></a>'

    def subfigure(self, c):
        k = skip_ws(c, 0)
        while k < len(c) and c[k] == "[":
            _, k = read_group(c, k, "[", "]")
            k = skip_ws(c, k)
        w, k = read_group(c, k)
        width = parse_width(w) or 50
        c = c[k:]
        cap, c = self.take(c, "caption")
        lab, c = self.take(c, "label", 0)
        letter = ""
        if lab and lab in self.labels:
            num = self.labels[lab][1]
            letter = re.sub(r"^[\dA-Z.]+", "", num)
        sid = f' id="{attr(slug_id(lab))}"' if lab else ""
        inner = self.fig_content(c)
        capt = ""
        if cap is not None:
            capt = f'<div class="subcap">({letter}) {self.inline(cap)}</div>' if letter else f'<div class="subcap">{self.inline(cap)}</div>'
        return f'<div class="subfig"{sid} style="--w:{width:.1f}%">{inner}{capt}</div>'

    # ---------------------------------------------------------------- tables
    def table(self, c):
        p = self.page
        cap, c = self.take(c, "caption")
        lab, c = self.take(c, "label", 0)
        num = None
        if cap is not None:
            p.tab += 1
            num = f"{p.number}.{p.tab}"
            if lab:
                self.check_num(lab, num)
        # strip layout commands
        c = re.sub(r"\\(renewcommand|setlength)\s*\{?\\[a-zA-Z]+\}?\s*\{[^}]*\}", "", c)
        c = re.sub(r"\\setlength\\[a-zA-Z]+\{[^}]*\}", "", c)
        c = re.sub(r"\\arrayrulecolor\{[^}]*\}", "", c)
        c = re.sub(r"\\(centering|small|footnotesize|scriptsize|tablestyle\{[^}]*\}\{[^}]*\})", "", c)
        k = skip_ws(c, 0)
        if c[k:k + 1] == "{":  # wraptable width arg leftovers
            pass
        content = self.body(c)
        tid = f' id="{attr(slug_id(lab))}"' if lab else ""
        caph = f'<figcaption><span class="fignum">Table {num}.</span> {self.inline(cap)}</figcaption>' if cap is not None else ""
        return f'<figure class="tab"{tid}>{caph}<div class="table-scroll">{content}</div></figure>'

    def tabular(self, env, c):
        k = skip_ws(c, 0)
        if env in ("tabularx", "tabular*"):
            _, k = read_group(c, k)
            k = skip_ws(c, k)
        if k < len(c) and c[k] == "[":
            _, k = read_group(c, k, "[", "]")
            k = skip_ws(c, k)
        spec, k = read_group(c, k)
        cols = parse_colspec(spec)
        body = c[k:]
        return self.table_html(cols, body)

    def table_html(self, cols, body):
        ncols = len(cols)
        # remove comments already; remove layout cmds
        body = re.sub(r"\\(renewcommand|setlength)\s*\{?\\[a-zA-Z]+\}?\s*\{[^}]*\}", "", body)
        body = re.sub(r"\\arrayrulecolor\{[^}]*\}", "", body)
        body = re.sub(r"\\noalign\{[^}]*\}", "", body)
        rows_raw = split_top(body, "\\\\")
        rows = []
        pending_top = None
        rowspans = {}  # col -> remaining rows
        for raw in rows_raw:
            raw = re.sub(r"^\s*\[[^\]]*\]", "", raw)  # \\[2pt]
            # leading rules
            top = None
            partial = []
            while True:
                raw = raw.lstrip()
                mm = re.match(r"\\(toprule|midrule|bottomrule|hline|specialrule\{[^}]*\}\{[^}]*\}\{[^}]*\})(\[[^\]]*\])?|\\(cmidrule|cline)(\([^)]*\))?\{(\d+)-(\d+)\}|\\hhline\{([^}]*)\}|\\addlinespace(\[[^\]]*\])?", raw)
                if not mm:
                    break
                if mm.group(1):
                    r = mm.group(1)
                    top = "heavy" if r in ("toprule", "bottomrule") else "light"
                elif mm.group(3):
                    partial.append((int(mm.group(5)), int(mm.group(6))))
                elif mm.group(7) is not None:
                    hh = mm.group(7)
                    cols_on = []
                    ci = 0
                    for ch in hh:
                        if ch in "-=":
                            ci += 1
                            cols_on.append(ci)
                        elif ch == "~":
                            ci += 1
                    if cols_on:
                        partial.append((min(cols_on), max(cols_on)))
                raw = raw[mm.end():]
            row_style = ""
            rc = re.search(r"\\rowcolor(\[[^\]]*\])?\{([^}]*)\}", raw)
            if rc:
                col = css_color(rc.group(2))
                raw = raw[: rc.start()] + raw[rc.end():]
                if col:
                    row_style = f"background:{col}"
            if not raw.strip():
                if top or partial:
                    if rows:
                        rows[-1]["bottom"] = rows[-1].get("bottom") or top
                        rows[-1].setdefault("bottom_partial", []).extend(partial)
                    pending_top = (top, partial) if not rows else None
                continue
            cells = split_top(raw, "&")
            out_cells = []
            col = 0
            for cell in cells:
                occ = rowspans.get(col + 1)
                if occ and occ[0] > 0:
                    pm = re.fullmatch(r"\s*(?:\\multicolumn\{(\d+)\}\{[^}]*\}\{\s*\})?\s*", cell)
                    if pm:
                        # empty cell under a \multirow: covered by the rowspan
                        w = int(pm.group(1) or 1)
                        for cc_ in range(col + 1, col + w + 1):
                            o = rowspans.get(cc_)
                            if o and o[0] > 0:
                                o[0] -= 1
                                o[2] += 1
                        col += w
                        continue
                    # a real value where LaTeX only overlapped visually: end the span
                    occ[1]["rspan"] = occ[2] + 1
                    rowspans.pop(col + 1)
                cell = cell.strip()
                span = 1
                rspan = 1
                valign_top = False
                align = cols[col]["align"] if col < ncols else "c"
                vr = cols[col]["right"] if col < ncols else False
                vl = cols[col]["left"] if col < ncols else False
                bg = cols[col]["bg"] if col < ncols else None
                mc = re.match(r"\\multicolumn\{(\d+)\}\{([^}]*)\}", cell)
                if mc:
                    span = int(mc.group(1))
                    sp = parse_colspec(mc.group(2))
                    align = sp[0]["align"] if sp else align
                    vr = sp[0]["right"] if sp else False
                    vl = sp[0]["left"] if sp else False
                    bg = sp[0]["bg"] if sp else None
                    g, kk = read_group(cell, mc.end())
                    cell = g + cell[kk:]
                mr = re.match(r"\\multirow(\[[^\]]*\])?\{(-?\d+)\}\{[^}]*\}", cell)
                if mr:
                    rspan = int(mr.group(2))
                    g, kk = read_group(cell, skip_ws(cell, mr.end()))
                    cell = g + cell[kk:]
                    if rspan < 0:
                        rspan = 1
                    if mr.group(1) and "t" in mr.group(1):
                        valign_top = True
                cc = re.search(r"\\cellcolor(\[[^\]]*\])?\{([^}]*)\}", cell)
                if cc:
                    bg = css_color(cc.group(2))
                    cell = cell[: cc.start()] + cell[cc.end():]
                h = self.cell(cell)
                cd = {"html": h, "span": span, "rspan": rspan, "align": align,
                      "vr": vr, "vl": vl, "bg": bg, "col": col, "top": valign_top}
                out_cells.append(cd)
                if rspan > 1:
                    rec = [rspan - 1, cd, 0]
                    for cc_ in range(col + 1, col + span + 1):
                        rowspans[cc_] = rec
                col += span
            # trailing columns still covered by a rowspan
            seen = set()
            for cc_ in range(col + 1, ncols + 1):
                o = rowspans.get(cc_)
                if o and o[0] > 0 and id(o) not in seen:
                    seen.add(id(o))
                    o[0] -= 1
                    o[2] += 1
            row = {"cells": out_cells, "top": top, "partial": partial, "style": row_style}
            if pending_top:
                row["top"] = row["top"] or pending_top[0]
                row["partial"] = row["partial"] + pending_top[1]
                pending_top = None
            rows.append(row)
        # spans that run past the end of the table
        for o in rowspans.values():
            if o[0] > 0:
                o[1]["rspan"] = o[2] + 1
        tcls = ["ltx"]
        if rows and rows[0]["top"] == "heavy":
            rows[0]["top"] = None
            tcls.append("has-toprule")
        if rows and rows[-1].get("bottom") == "heavy":
            rows[-1]["bottom"] = None
            tcls.append("has-bottomrule")
        out = [f'<table class="{" ".join(tcls)}">']
        for ri, row in enumerate(rows):
            classes = []
            if row["top"]:
                classes.append("rule-" + row["top"])
            if row.get("bottom"):
                classes.append("brule-" + row["bottom"])
            st = f' style="{row["style"]}"' if row["style"] else ""
            out.append(f'<tr class="{" ".join(classes)}"{st}>')
            partial = row["partial"]
            bpartial = row.get("bottom_partial", [])
            for cl in row["cells"]:
                a = []
                if cl["span"] > 1:
                    a.append(f'colspan="{cl["span"]}"')
                if cl["rspan"] > 1:
                    a.append(f'rowspan="{cl["rspan"]}"')
                cls = ["al-" + cl["align"]]
                if cl.get("top"):
                    cls.append("vt")
                if cl["vr"]:
                    cls.append("vr")
                if cl["vl"]:
                    cls.append("vl")
                c0, c1 = cl["col"] + 1, cl["col"] + cl["span"]
                if any(a_ <= c1 and b_ >= c0 for a_, b_ in partial) and not row["top"]:
                    cls.append("ptop")
                if any(a_ <= c1 and b_ >= c0 for a_, b_ in bpartial) and not row.get("bottom"):
                    cls.append("pbot")
                styles = []
                if cl["bg"] and cl["bg"] != "#ffffff":
                    styles.append(f"background:{cl['bg']}")
                a.append(f'class="{" ".join(cls)}"')
                if styles:
                    a.append(f'style="{";".join(styles)}"')
                out.append(f"<td {' '.join(a)}>{cl['html']}</td>")
            out.append("</tr>")
        out.append("</table>")
        return "".join(out)

    def cell(self, s):
        s = s.strip()
        s = re.sub(r"\\(centering|raggedright|raggedleft|arraybackslash|small|footnotesize)(?![a-zA-Z])", "", s)
        mk = re.match(r"\\(makecell|shortstack)(\[[^\]]*\])?\{", s)
        if mk:
            g, kk = read_group(s, mk.end() - 1)
            s = g.replace("\\\\", "\x04") + s[kk:]
        h = self.inline(s).replace("\x04", "<br>")
        return h.strip()

    # ------------------------------------------------------------- algorithm
    def algorithm(self, c):
        p = self.page
        cap, c = self.take(c, "caption")
        lab, c = self.take(c, "label", 0)
        p.alg += 1
        body, _ = find_env_end(c, "algorithmic", c.index("\\begin{algorithmic}") + len("\\begin{algorithmic}"))
        body = re.sub(r"^\s*\[[^\]]*\]", "", body)
        lines = []
        indent = 0
        for raw in re.split(r"(?=\\(?:State|Require|Ensure|For|EndFor|If|Else|ElsIf|EndIf|While|EndWhile|Return|Function|EndFunction|Procedure|EndProcedure)(?![a-zA-Z]))", body):
            raw = raw.strip()
            if not raw:
                continue
            mm = re.match(r"\\([A-Za-z]+)", raw)
            kw = mm.group(1)
            rest = raw[mm.end():].strip()
            arg = ""
            if rest.startswith("{"):
                arg, kk = read_group(rest, 0)
                rest = rest[kk:].strip()
            comment = ""
            cm = re.search(r"\\Comment\{", rest)
            if cm:
                g, kk = read_group(rest, cm.end() - 1)
                comment = f' <span class="alg-comment">▷ {self.inline(g)}</span>'
                rest = rest[: cm.start()] + rest[kk:]
            txt = self.inline(arg + " " + rest).strip()
            if kw in ("EndFor", "EndIf", "EndWhile", "EndFunction", "EndProcedure"):
                indent -= 1
                lines.append((indent, f"<strong>end {kw[3:].lower()}</strong>"))
                continue
            if kw == "For":
                lines.append((indent, f"<strong>for</strong> {txt} <strong>do</strong>{comment}"))
                indent += 1
            elif kw == "While":
                lines.append((indent, f"<strong>while</strong> {txt} <strong>do</strong>{comment}"))
                indent += 1
            elif kw == "If":
                lines.append((indent, f"<strong>if</strong> {txt} <strong>then</strong>{comment}"))
                indent += 1
            elif kw in ("Else",):
                lines.append((indent - 1, "<strong>else</strong>"))
            elif kw == "Require":
                lines.append((indent, f"<strong>Require:</strong> {txt}{comment}"))
            elif kw == "Ensure":
                lines.append((indent, f"<strong>Ensure:</strong> {txt}{comment}"))
            elif kw == "Return":
                lines.append((indent, f"<strong>return</strong> {txt}{comment}"))
            else:
                lines.append((indent, txt + comment))
        aid = f' id="{attr(slug_id(lab))}"' if lab else ""
        li = "".join(f'<div class="alg-line" style="--ind:{i}">{t}</div>' for i, t in lines)
        capt = f'<div class="alg-caption"><strong>Algorithm {p.alg}</strong> {self.inline(cap) if cap else ""}</div>'
        return f'<figure class="algorithm"{aid}>{capt}<div class="alg-body">{li}</div></figure>'


def depth_env(c, pos):
    """Nesting depth of subfigure/minipage envs at position pos."""
    d = 0
    for m in re.finditer(r"\\(begin|end)\{(subfigure|minipage)\}", c[:pos]):
        d += 1 if m.group(1) == "begin" else -1
    return d


def parse_width(w):
    m = re.match(r"\s*([\d.]*)\s*\\(textwidth|linewidth|columnwidth|hsize)", w)
    if m:
        return float(m.group(1) or 1) * 100
    return None


def parse_colspec(spec):
    spec = re.sub(r"\s+", "", spec)
    # expand *{n}{x}
    while True:
        m = re.search(r"\*\{(\d+)\}\{", spec)
        if not m:
            break
        g, k = read_group(spec, m.end() - 1)
        spec = spec[: m.start()] + g * int(m.group(1)) + spec[k:]
    cols = []
    i = 0
    pending_left = False
    pending_bg = None
    custom = {"G": ("c", COLORS and css_color("mygray"))}
    while i < len(spec):
        ch = spec[i]
        if ch == "|":
            if cols:
                cols[-1]["right"] = True
            else:
                pending_left = True
            i += 1
        elif ch == ">":
            g, i = read_group(spec, i + 1)
            cm = re.search(r"\\columncolor(\[[^\]]*\])?\{([^}]*)\}", g)
            if cm:
                pending_bg = css_color(cm.group(2))
        elif ch == "<":
            _, i = read_group(spec, i + 1)
        elif ch == "@" or ch == "!":
            _, i = read_group(spec, i + 1)
        elif ch in "lcrX":
            cols.append({"align": {"l": "l", "c": "c", "r": "r", "X": "l"}[ch], "right": False,
                         "left": pending_left, "bg": pending_bg})
            pending_left = False
            pending_bg = None
            i += 1
        elif ch in "pmb":
            _, i = read_group(spec, i + 1)
            cols.append({"align": "l", "right": False, "left": pending_left, "bg": pending_bg})
            pending_left = False
            pending_bg = None
        elif ch in "SG":
            al, bg = ("c", css_color("mygray")) if ch == "G" else ("c", None)
            cols.append({"align": al, "right": False, "left": pending_left, "bg": pending_bg or bg})
            pending_left = False
            pending_bg = None
            i += 1
            if i < len(spec) and spec[i] == "[":
                _, i = read_group(spec, i, "[", "]")
        else:
            i += 1
    return cols


def split_top(s, sep):
    """Split s on sep at brace depth 0 and outside nested environments."""
    parts = []
    depth = 0
    env = 0
    cur = 0
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if s.startswith("\\begin{", i):
            env += 1
            i += 7
            continue
        if s.startswith("\\end{", i):
            env -= 1
            i += 5
            continue
        if sep == "\\\\" and s.startswith("\\\\", i) and depth == 0 and env == 0:
            parts.append(s[cur:i])
            i += 2
            cur = i
            continue
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == sep and depth == 0 and env == 0:
            parts.append(s[cur:i])
            cur = i + 1
        i += 1
    parts.append(s[cur:])
    return parts


def split_items(c):
    items = []
    depth = 0
    i = 0
    starts = []
    for m in re.finditer(r"\\begin\{(itemize|enumerate|description)\}|\\end\{(itemize|enumerate|description)\}|\\item(?![a-zA-Z])", c):
        if m.group(1):
            depth += 1
        elif m.group(2):
            depth -= 1
        elif depth == 0:
            starts.append(m)
    for idx, m in enumerate(starts):
        end = starts[idx + 1].start() if idx + 1 < len(starts) else len(c)
        items.append(c[m.end():end].lstrip())
    return items


def esc_inline(s):
    return s.replace("&nbsp;", "\x05").replace("&", "&amp;").replace("\x05", "&nbsp;")


# --------------------------------------------------------------------------
# Command handlers: f(conv, name, s, j) -> (new_index, html)
# --------------------------------------------------------------------------
HANDLERS = {}


def handler(*names):
    def deco(f):
        for n in names:
            HANDLERS[n] = f
        return f
    return deco


def wrap(tag, cls=None):
    def f(conv, name, s, j):
        _, (a,), j = conv.args(s, j, 0, 1)
        c = f' class="{cls}"' if cls else ""
        return j, f"<{tag}{c}>{conv.inline(a)}</{tag}>"
    return f


for _n, _t in (("textit", "em"), ("emph", "em"), ("textsl", "em"), ("textbf", "strong"),
               ("texttt", "code"), ("underline", "u"), ("uline", "u"), ("textsubscript", "sub"),
               ("textsuperscript", "sup"), ("mathbf", "strong")):
    HANDLERS[_n] = wrap(_t)
HANDLERS["textsc"] = wrap("span", "sc")
HANDLERS["textsf"] = wrap("span", "sf")


@handler("textrm", "textnormal", "textup", "mbox", "hbox", "text", "ensuremath", "makebox", "fbox", "phantom")
def _passthrough(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 1, 1)
    if name == "phantom":
        return j, ""
    return j, conv.inline(a)


@handler("textcolor")
def _textcolor(conv, name, s, j):
    _, (c, a), j = conv.args(s, j, 0, 2)
    col = css_color(c)
    inner = conv.inline(a)
    if not col or col in ("#000000",):
        return j, inner
    return j, f'<span style="color:{col}">{inner}</span>'


@handler("colorbox")
def _colorbox(conv, name, s, j):
    _, (c, a), j = conv.args(s, j, 0, 2)
    return j, f'<span style="background:{css_color(c)}">{conv.inline(a)}</span>'


@handler("href")
def _href(conv, name, s, j):
    _, (u, t), j = conv.args(s, j, 0, 2)
    u = u.replace("\\_", "_").replace("\\%", "%").replace("\\#", "#").replace("\\&", "&")
    return j, f'<a href="{attr(u)}" target="_blank" rel="noopener">{conv.inline(t)}</a>'


@handler("url")
def _url(conv, name, s, j):
    _, (u,), j = conv.args(s, j, 0, 1)
    u = u.replace("\\_", "_").replace("\\%", "%").replace("\\#", "#").replace("\\&", "&")
    return j, f'<a class="url" href="{attr(u)}" target="_blank" rel="noopener">{esc(u)}</a>'


@handler("footnote")
def _footnote(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 1, 1)
    p = conv.page
    p.fn.append(conv.inline(a))
    n = len(p.fn)
    return j, f'<sup class="fnref" id="fnref-{n}"><a href="#fn-{n}" data-fn="{n}">{n}</a></sup>'


@handler("cite", "citep", "citet", "citealp", "citeauthor", "citeyear", "citeyearpar")
def _cite(conv, name, s, j):
    opts, (k,), j = conv.args(s, j, 2, 1)
    return j, conv.render_cite(name.rstrip("*"), opts, k)


@handler("bibentry")
def _bibentry(conv, name, s, j):
    _, (k,), j = conv.args(s, j, 0, 1)
    if k not in conv.page.based_on:
        conv.page.based_on.append(k)
    txt = conv.bibentry_html(k)
    links = conv.bib_links(k)
    return j, f'<span class="bibentry">{txt}</span> <span class="pubcard-links inline">{links}</span>'


@handler("Cref", "cref", "Cpageref", "cpageref", "autoref")
def _cref(conv, name, s, j):
    _, (k,), j = conv.args(s, j, 0, 1)
    return j, conv.render_cref(k, name in ("Cref", "autoref"))


@handler("ref", "pageref")
def _ref(conv, name, s, j):
    _, (k,), j = conv.args(s, j, 0, 1)
    return j, conv.render_ref(k)


@handler("eqref")
def _eqref(conv, name, s, j):
    _, (k,), j = conv.args(s, j, 0, 1)
    return j, conv.render_ref(k, paren=True)


@handler("hyperref")
def _hyperref(conv, name, s, j):
    opts, (t,), j = conv.args(s, j, 1, 1)
    if opts:
        return j, f'<a class="xref" href="{attr(conv.ref_url(opts[0]))}">{conv.inline(t)}</a>'
    return j, conv.inline(t)


@handler("label")
def _label(conv, name, s, j):
    opts, (k,), j = conv.args(s, j, 1, 1)
    return j, f'<span id="{attr(slug_id(k))}" class="anchor"></span>'


@handler("num")
def _num(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 1, 1)
    a = a.strip()
    m = re.fullmatch(r"(\d+)(\.\d+)?", a)
    if m and len(m.group(1)) > 4:
        ip = m.group(1)
        ip = "{:,}".format(int(ip)).replace(",", "\u2009")
        a = ip + (m.group(2) or "")
    return j, conv.inline(a)


@handler("ding")
def _ding(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 0, 1)
    return j, DINGS.get(a.strip(), "•")


@handler("RQone", "RQtwo", "RQthree")
def _rq(conv, name, s, j):
    n = {"RQone": 1, "RQtwo": 2, "RQthree": 3}[name]
    if j < len(s) and s[j : j + 2] == "{}":
        j += 2
    return j, f'<span class="rq rq{n}">RQ{n}</span>'


@handler("rev")
def _rev(conv, name, s, j):
    _, (a, b), j = conv.args(s, j, 0, 2)
    return j, conv.inline(b)


@handler("verb")
def _verb(conv, name, s, j):
    d = s[j]
    e = s.index(d, j + 1)
    return e + 1, f"<code>{esc(s[j + 1:e])}</code>"


@handler("includegraphics", "includesvg")
def _incl(conv, name, s, j):
    opts, (a,), j = conv.args(s, j, 1, 1)
    return j, conv.img(a, opts[0] if opts else "")


# commands whose arguments are dropped
_DROP = {
    "vspace": (0, 1), "hspace": (0, 1), "setlength": (0, 2), "addcontentsline": (0, 3),
    "markboth": (0, 2), "pdfbookmark": (1, 2), "renewcommand": (0, 2), "newcommand": (1, 2),
    "captionsetup": (1, 1), "setcounter": (0, 2), "addtocounter": (0, 2), "addtocontents": (0, 2),
    "arrayrulecolor": (0, 1), "rule": (1, 2), "pagestyle": (0, 1), "thispagestyle": (0, 1),
    "bibliographystyle": (0, 1), "bibliography": (0, 1), "nobibliography": (0, 1),
    "graphicspath": (0, 1), "titlespacing": (0, 4), "definecolor": (0, 3), "enlargethispage": (0, 1),
    "bookmarksetup": (0, 1), "tablestyle": (0, 2), "vskip": (0, 0), "nocite": (0, 1),
    "columncolor": (1, 1), "rowcolor": (1, 1), "cellcolor": (1, 1),
}


def _drop(conv, name, s, j):
    no, nr = _DROP[name]
    _, _, j = conv.args(s, j, no, nr)
    return j, ""


for _n in _DROP:
    HANDLERS[_n] = _drop

for _n in ("centering", "noindent", "clearpage", "cleardoublepage", "newpage", "FloatBarrier",
           "pubspace", "hfill", "vfill", "small", "footnotesize", "scriptsize", "normalsize",
           "large", "Large", "tiny", "phantomsection", "appendix", "mainmatter", "backmatter",
           "frontmatter", "raggedright", "raggedleft", "sffamily", "bfseries", "itshape",
           "unskip", "relax", "protect", "null", "smallskip", "medskip", "bigskip", "indent",
           "selectfont", "raggedbottom", "allowbreak", "nolinebreak", "strut", "toprule",
           "midrule", "bottomrule", "hline", "let", "begingroup", "endgroup", "normalfont",
           "arraybackslash", "displaystyle", "nobreak", "tableofcontents", "maketitle", "item"):
    HANDLERS[_n] = lambda conv, name, s, j: (j, "")


@handler("let")
def _let(conv, name, s, j):
    m = re.compile(r"\s*\\[a-zA-Z]+\s*=?\s*\\[a-zA-Z]+").match(s, j)
    return (m.end() if m else j), ""


@handler("multicolumn")
def _mc(conv, name, s, j):
    _, (a, b, c), j = conv.args(s, j, 0, 3)
    return j, conv.inline(c)


@handler("multirow")
def _mr(conv, name, s, j):
    _, (a, b, c), j = conv.args(s, j, 1, 3)
    return j, conv.inline(c)


@handler("makecell", "shortstack")
def _mk(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 1, 1)
    return j, conv.inline(a.replace("\\\\", " ")).strip()


@handler("caption", "caption*", "subcaption")
def _caption(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 1, 1)
    return j, f'<span class="caption-inline">{conv.inline(a)}</span>'


@handler("resizebox", "scalebox", "adjustbox", "raisebox")
def _resize(conv, name, s, j):
    n = {"resizebox": 2, "scalebox": 1, "adjustbox": 1, "raisebox": 1}[name]
    _, args, j = conv.args(s, j, 1, n + 1)
    return j, conv.inline(args[-1])


@handler("mathbb", "mathrm", "mathcal", "boldsymbol", "bm", "sqrt", "frac")
def _mathoutside(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 0, 1)
    return j, conv.inline(a)


@handler("ceil")
def _ceil(conv, name, s, j):
    _, (a,), j = conv.args(s, j, 0, 1)
    return j, "⌈" + conv.inline(a) + "⌉"


@handler("rotatebox")
def _rot(conv, name, s, j):
    _, (a, b), j = conv.args(s, j, 1, 2)
    return j, f'<span class="rot">{conv.inline(b)}</span>'


HANDLERS["textwidth"] = HANDLERS["linewidth"] = lambda conv, name, s, j: (j, "")


@handler("lipsum")
def _lip(conv, name, s, j):
    _, _, j = conv.args(s, j, 1, 0)
    return j, ""


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------


def fix_math_in_text(s):
    """Math nested in \\text{} inside math (e.g. n_{\\text{p($s$)}}) breaks both the
    $-splitting and MathJax: close the text box around it instead,
    \\text{p($s$)} -> \\text{p(}s\\text{)}; likewise \\textit{x} inside \\text{}."""
    def fix(m):
        body = m.group(2)
        body = re.sub(r"\$([^$]*)\$", lambda k: "}" + k.group(1) + "\\" + m.group(1) + "{", body)
        body = re.sub(r"\\textit\{([^{}]*)\}", lambda k: "}\\mathit{" + k.group(1) + "}\\" + m.group(1) + "{", body)
        return "\\" + m.group(1) + "{" + body + "}"
    s = re.sub(r"\\(text|mathrm)\{((?:[^{}]|\{[^{}]*\})*?(?:\$|\\textit)(?:[^{}]|\{[^{}]*\})*)\}", fix, s)
    return s.replace("\\text{}", "")


def load_chapter(rel):
    s = (SRC / rel).read_text(encoding="utf-8")
    s = strip_comments(s)
    s = expand_inputs(s, SRC)
    s = unwrap(s, "rev", 1)
    s = unwrap(s, "resizebox", 2)
    s = unwrap(s, "scalebox", 1)
    s = fix_math_in_text(s)
    # remove \iffalse blocks
    s = re.sub(r"\\iffalse.*?\\fi(?![a-zA-Z])", "", s, flags=re.S)
    s = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", "", s, flags=re.S)
    return s


def front_matter(**kw):
    lines = ["---"]
    for k, v in kw.items():
        lines.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def secspan(n):
    return f'<span class="secnum">{n}</span> ' if n else ""


def plain(h):
    t = re.sub(r"<[^>]+>", "", h)
    return html.unescape(t).strip()


def main():
    if SRC is None:
        print(__doc__)
        sys.exit(1)
    labels = parse_aux(SRC)
    bbl, bbl_order = parse_bbl(SRC / "my_thesis.bbl")
    bib = parse_bib(SRC / "tail" / "bibliography.bib")

    texts = {}
    label_page = {}
    for rel, slug, num in CHAPTERS:
        t = load_chapter(rel)
        texts[slug] = t
        for m in re.finditer(r"\\label(?:\[[^\]]*\])?\{([^}]+)\}", t):
            label_page.setdefault(m.group(1), slug)

    conv = Converter(labels, bbl, bib, label_page)
    conv.hidden_slugs = {slug for _, slug, num in CHAPTERS if num in HIDDEN_CHAPTERS}
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    meta = []
    all_cited = []
    for idx, (rel, slug, num) in enumerate(CHAPTERS):
        page = Page(slug, num, conv)
        conv.page = page
        t = texts[slug]
        t = re.sub(r"\\label\[[^\]]*\]\{", r"\\label{", t)
        if num in HIDDEN_CHAPTERS:
            # only the title and the publication it is based on; the chapter is
            # still converted (and its figures exported) but its text is discarded
            conv.body(t)
            page.toc, page.fn = [], []
            tm = re.search(r"\\chapter\{", t)
            title, _ = read_group(t, tm.end() - 1)
            page.title = conv.inline(title)
            keys = re.findall(r"\\bibentry\{([^}]+)\}", t)
            page.based_on = keys
            h = f'<div class="hidden-notice"><strong>Available upon publication.</strong> {esc(HIDDEN_CHAPTERS[num])}</div>'
            if keys:
                h += "<p>This chapter is based on:</p>" + "".join(conv.pubcard(k) for k in keys)
            page.cited = []
            meta.append(page)
            page._html = h
            continue
        h = conv.body(t)
        if slug == "appendix":
            page.title = "Appendix"
        # notes
        if page.fn:
            h += '\n<section class="footnotes" aria-label="Notes"><h2 id="notes">Notes</h2><ol>'
            for i, f in enumerate(page.fn, 1):
                h += f'<li id="fn-{i}">{f} <a class="fnback" href="#fnref-{i}" aria-label="Back to text">↩</a></li>'
            h += "</ol></section>"
        if page.cited:
            keys = [k for k in bbl_order if k in page.cited]
            h += f'\n<section class="references" aria-label="References"><h2 id="references">References</h2><ol class="reflist">'
            for k in keys:
                h += f'<li id="ref-{attr(k)}">{conv.bib_text(k)} {conv.bib_links(k)}</li>'
            h += "</ol></section>"
            page.toc.append((2, "references", "", "References"))
            for k in page.cited:
                if k not in all_cited:
                    all_cited.append(k)
        meta.append(page)
        page._html = h

    for idx, page in enumerate(meta):
        prev = meta[idx - 1] if idx > 0 else None
        nxt = meta[idx + 1] if idx + 1 < len(meta) else None
        toc_html = "".join(
            f'<li class="toc-l{lvl}"><a href="#{attr(hid)}">{secspan(n)}{t}</a></li>'
            for lvl, hid, n, t in page.toc
        )
        fm = front_matter(
            layout="thesis",
            title=plain(page.title),
            title_html=page.title,
            permalink=f"{BASE}/{page.slug}/",
            chapter_number=page.number,
            prev_url=f"{BASE}/{prev.slug}/" if prev else f"{BASE}/",
            prev_title=("Chapter " + prev.number + ": " + plain(prev.title)) if prev and prev.number.isdigit() else (plain(prev.title) if prev else "Thesis overview"),
            next_url=f"{BASE}/{nxt.slug}/" if nxt else f"{BASE}/",
            next_title=("Chapter " + nxt.number + ": " + plain(nxt.title)) if nxt and nxt.number.isdigit() else (plain(nxt.title) if nxt else "Thesis overview"),
            toc_html="<ol>" + toc_html + "</ol>",
            excerpt=f"Chapter {page.number} of the PhD thesis of Robin Zbinden (EPFL, 2026): {plain(page.title)}" if page.number.isdigit() else "Appendix of the PhD thesis of Robin Zbinden (EPFL, 2026)",
        )
        (PAGES_DIR / f"{page.slug}.html").write_text(fm + "{% raw %}\n" + page._html + "\n{% endraw %}\n", encoding="utf-8")

    # abstracts and acknowledgements
    inc = REPO / "_includes" / "thesis"
    inc.mkdir(parents=True, exist_ok=True)
    front = Page("index", "0", conv)
    conv.page = front
    ab = strip_comments((SRC / "head" / "abstracts.tex").read_text(encoding="utf-8"))
    en, fr = ab.split("\\begin{otherlanguage}{french}", 1)
    fr = fr.split("\\end{otherlanguage}")[0]
    for name, part in (("abstract_en", en), ("abstract_fr", fr)):
        part = re.sub(r"\\chapter\*\{[^}]*\}", "", part)
        part = re.sub(r"\\(begingroup|endgroup)", "", part)
        (inc / f"{name}.html").write_text(conv.body(part) + "\n", encoding="utf-8")
    ack = Page("acknowledgements", "0", conv)
    conv.page = ack
    at = strip_comments((SRC / "head" / "acknowledgements.tex").read_text(encoding="utf-8"))
    at = re.sub(r"\\chapter\*\{[^}]*\}", "", at)
    ded = strip_comments((SRC / "head" / "dedication.tex").read_text(encoding="utf-8"))
    ah = conv.body(at)
    fm = front_matter(layout="thesis", title="Acknowledgements", title_html="Acknowledgements",
                      permalink=f"{BASE}/acknowledgements/", chapter_number="", prev_url=f"{BASE}/",
                      prev_title="Thesis overview", next_url=f"{BASE}/{meta[0].slug}/",
                      next_title="Chapter 1: " + plain(meta[0].title), toc_html="",
                      excerpt="Acknowledgements of the PhD thesis of Robin Zbinden (EPFL, 2026)")
    (PAGES_DIR / "acknowledgements.html").write_text(fm + "{% raw %}\n" + ah + "\n{% endraw %}\n", encoding="utf-8")
    print("dedication source:", re.sub(r"\s+", " ", ded)[:300])

    # data file for the landing page
    data_lines = ["chapters:"]
    for page in meta:
        data_lines.append(f"  - number: {json.dumps(page.number)}")
        data_lines.append(f"    slug: {json.dumps(page.slug)}")
        data_lines.append(f"    title: {json.dumps(plain(page.title), ensure_ascii=False)}")
        data_lines.append(f"    url: {json.dumps(BASE + '/' + page.slug + '/')}")
        data_lines.append(f"    figure: {json.dumps(page.first_figure or '')}")
        data_lines.append(f"    sections: {len([1 for l, *_ in page.toc if l == 2])}")
        bo = []
        for k in page.based_on:
            bo.append({"key": k, "url": SITE_PAGES.get(k, ""), "text": plain(conv.bib_text(k)) if k in bbl else k})
        data_lines.append(f"    based_on: {json.dumps(bo, ensure_ascii=False)}")
    (REPO / "_data" / "thesis.yml").write_text("\n".join(data_lines) + "\n", encoding="utf-8")

    # report
    from collections import Counter
    cnt = Counter(WARN)
    for w, n in sorted(cnt.items()):
        print(f"WARN ({n}x): {w}")
    print("pages:", [p.slug for p in meta], "cited:", len(all_cited))


if __name__ == "__main__":
    main()
