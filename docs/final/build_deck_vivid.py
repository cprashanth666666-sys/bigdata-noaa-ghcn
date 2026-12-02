"""Colour-and-photo edition of the Team 4 final presentation (10 slides, course template order).

Usage: python build_deck_vivid.py <figma_ops.json>
Base file: T04_Final_Presentation.pptx (the template already filled; its notes are kept).
Writes T04_Final_Presentation_Vivid.pptx and a JSON list of drawing operations on a
1920 x 1080 canvas, which the Figma script replays so both files share one layout.
"""
import io, json, os, sys

from PIL import Image, ImageDraw, ImageOps
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, "photos")
CROPS = os.path.join(PHOTOS, "crops")
os.makedirs(CROPS, exist_ok=True)
BASE = os.path.join(HERE, "T04_Final_Presentation.pptx")
OUT = os.path.join(HERE, "T04_Final_Presentation_Vivid.pptx")
CRED = json.load(open(os.path.join(PHOTOS, "credits.json"), encoding="utf-8"))
S = json.load(open(os.path.join(HERE, "sensitivity_holdout.json")))

REPO = "https://github.com/cprashanth666666-sys/bigdata-noaa-ghcn"
DASH = "https://dbc-d4bd1829-d2ae.cloud.databricks.com/dashboardsv3/01f1e7efb8d312aa9a04c3e417b618b0/published"
POSTING = "https://amazon.jobs/en/jobs/10582732/data-engineer-i"

INK, PAPER, WHITE = "101B3D", "FFF7E8", "FFFFFF"
CORN, LEAF, SKY, CORAL, BERRY, VIOLET = "FFC52E", "087F5B", "2352E0", "D93A26", "B8246F", "5A35D6"
MINT, BLUSH, ICE, BUTTER = "DDF5EA", "FFE3DC", "E2EAFF", "FFEFC0"
HEAD, MONO = "Bricolage Grotesque", "IBM Plex Mono"
PX = 6350                                    # EMU per canvas pixel

prs = Presentation(BASE)
slides = list(prs.slides)
OPS = []
cur = None


def rgb(h):
    return RGBColor.from_string(h)


def new_slide(i, bg, title_box, title, size, color):
    """Clear the slide, paint it, and move the template's title placeholder into place."""
    global cur
    s = slides[i - 1]
    ph = [sh for sh in s.shapes if sh.is_placeholder]
    assert len(ph) == 1, i
    ph = ph[0]
    for sh in list(s.shapes):
        if sh.shape_id != ph.shape_id:
            sh._element.getparent().remove(sh._element)
    fill = s.background.fill
    fill.solid(); fill.fore_color.rgb = rgb(bg)
    cur = {"s": s, "ph": ph, "ops": [], "title": (title_box, title, size, color), "bg": bg, "n": i}
    OPS.append({"slide": i, "bg": bg, "ops": cur["ops"]})


def title():
    """Draw the title last-but-one so it sits above photos."""
    (x, y, w, h), text, size, color = cur["title"]
    ph = cur["ph"]
    tree = cur["s"].shapes._spTree
    tree.remove(ph._element); tree.append(ph._element)
    ph.left, ph.top, ph.width, ph.height = x * PX, y * PX, w * PX, h * PX
    tf = ph.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 0.92
    r = p.add_run(); r.text = text
    f = r.font; f.size = Pt(size / 2); f.bold = True; f.name = HEAD; f.color.rgb = rgb(color)
    cur["ops"].append({"t": "text", "x": x, "y": y, "w": w, "h": h, "size": size, "font": HEAD, "color": color,
                       "bold": True, "align": "l", "valign": "t", "lh": 1.05, "paras": [[{"text": text}]], "name": "Title"})


def rect(x, y, w, h, fill, radius=0, shape="rect", line=None, name=None):
    kind = {"rect": MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
            "oval": MSO_SHAPE.OVAL, "chevron": MSO_SHAPE.CHEVRON}[shape]
    sh = cur["s"].shapes.add_shape(kind, x * PX, y * PX, w * PX, h * PX)
    if radius and shape == "rect":
        sh.adjustments[0] = min(0.5, radius / min(w, h))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    if line:
        sh.line.color.rgb = rgb(line); sh.line.width = Pt(1.5)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    if name:
        sh.name = name
    cur["ops"].append({"t": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "radius": radius,
                       "shape": shape, "line": line})
    return sh


def text(x, y, w, h, paras, size=28, color=INK, font=HEAD, bold=False, align="l", valign="t", lh=1.18, gap=0):
    """paras: str | list of paragraphs; a paragraph is str | list of runs (str or dict)."""
    if isinstance(paras, str):
        paras = [paras]
    norm = [[{"text": r} if isinstance(r, str) else r for r in ([p] if isinstance(p, (str, dict)) else p)] for p in paras]
    tb = cur["s"].shapes.add_textbox(x * PX, y * PX, w * PX, h * PX)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[valign]
    for i, runs in enumerate(norm):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = lh * 0.84           # PowerPoint multiple relative to the font's line box
        if gap and i:
            p.space_before = Pt(gap / 2)
        for run in runs:
            r = p.add_run(); r.text = run["text"]
            f = r.font
            f.name = run.get("font", font); f.size = Pt(run.get("size", size) / 2)
            f.bold = run.get("bold", bold)
            f.color.rgb = rgb(run.get("color", color))
            if run.get("url"):
                r.hyperlink.address = run["url"]; f.underline = True
                keep_text_colour(r)
            if run.get("blank"):
                mark(r)
    cur["ops"].append({"t": "text", "x": x, "y": y, "w": w, "h": h, "size": size, "font": font, "color": color,
                       "bold": bold, "align": align, "valign": valign, "lh": lh, "gap": gap, "paras": norm})
    return tb


HLINK = "http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor"


def keep_text_colour(run):
    """Links take the run's own colour, so they stay readable on dark and coloured fills."""
    h = run._r.get_or_add_rPr().find(qn("a:hlinkClick"))
    lst = h.makeelement(qn("a:extLst"), {})
    ext = lst.makeelement(qn("a:ext"), {"uri": "{A12FA001-AC4F-418D-AE19-62706E023703}"})
    ext.append(ext.makeelement("{%s}hlinkClr" % HLINK, {"val": "tx"}, nsmap={"ahyp": HLINK}))
    lst.append(ext); h.append(lst)


def mark(run):
    """Yellow highlight, dark text: a fact only the team can supply."""
    run.font.color.rgb = rgb(INK)
    rpr = run._r.get_or_add_rPr()
    hl = rpr.makeelement(qn("a:highlight"), {})
    hl.append(hl.makeelement(qn("a:srgbClr"), {"val": "FFF06A"}))
    fill = rpr.find(qn("a:solidFill"))
    fill.addnext(hl)


def photo(key, x, y, w, h, focus=(0.5, 0.5), scrim=None, name=None, alt=""):
    """Crop to the box. scrim: (hex, side, strong_alpha, weak_alpha, reach) baked into the pixels."""
    im = Image.open(os.path.join(PHOTOS, key + ".jpg")).convert("RGB")
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=focus)
    if scrim:
        for color, side, a0, a1, reach in (scrim if isinstance(scrim, list) else [scrim]):
            n = w if side in "lr" else h
            ramp = []
            for i in range(n):
                d = i if side in "lt" else n - 1 - i
                k = min(1.0, d / (n * reach))
                k = k * k * (3 - 2 * k)
                ramp.append(int(255 * (a0 + (a1 - a0) * k)))
            m = Image.new("L", (n, 1)); m.putdata(ramp)
            if side in "lr":
                m = m.resize((w, h))
            else:
                m = m.rotate(-90, expand=True).resize((w, h))
            im = Image.composite(Image.new("RGB", (w, h), "#" + color), im, m)
    fn = f"s{cur['n']:02d}_{key}.jpg"
    im.save(os.path.join(CROPS, fn), quality=86, optimize=True)
    pic = cur["s"].shapes.add_picture(os.path.join(CROPS, fn), x * PX, y * PX, w * PX, h * PX)
    pic._element.nvPicPr.cNvPr.set("descr", alt or CRED[key].get("desc", key))
    cur["ops"].append({"t": "image", "x": x, "y": y, "w": w, "h": h, "file": fn})
    return pic


def credit(key, x, y, w, color=WHITE, bg=INK, align="l", note=""):
    c = CRED[key]
    short = {"tassels": "Nicholas A. Tonelli", "iowa_fields": "inkknife_2000", "servers": "The National Archives (UK)",
             "davis_station": "Cjp24", "supercomputer": "NASA Goddard", "met_station": "Nataliya Shestakova",
             "drought_2012": "USDA", "usda_harvest": "USDA / Preston Keres", "flood_corn": "Robert Kaufmann (FEMA)",
             "iowa_harvest": "Bill Whittaker"}
    label = f"{note}Photo: {short[key]} · {c['license']}" + (" · Wikimedia Commons" if w >= 600 else " · Commons")
    rect(x, y, w, 30, bg, radius=6)
    text(x + 10, y + 2, w - 20, 26, [[{"text": label, "url": c["page"]}]], size=15, color=color, font=MONO, valign="m", align=align)


def eyebrow(x, y, label, fill, color=WHITE):
    w = int(len(label) * 13.4) + 44
    rect(x, y, w, 46, fill, radius=23)
    text(x, y + 1, w, 44, label, size=20, color=color, font=MONO, bold=True, align="c", valign="m")


def footer(n, left, color=INK, x=96):
    if left:
        text(x, 1022, 1250, 30, left, size=18, color=color, font=MONO, valign="m")
    text(1704, 1022, 128, 30, f"{n} / 10", size=18, color=color, font=MONO, align="r", valign="m")


def table(x, y, widths, rows, row_h, head_fill, head_color, fills, color=INK, size=24, bold_first=True):
    w = sum(widths)
    t = cur["s"].shapes.add_table(len(rows), len(widths), x * PX, y * PX, w * PX, row_h * len(rows) * PX).table
    tblPr = t._tbl.tblPr
    tblPr.set("bandRow", "0"); tblPr.set("firstRow", "1")
    for j, cw in enumerate(widths):
        t.columns[j].width = cw * PX
    for i, row in enumerate(rows):
        t.rows[i].height = row_h * PX
        bg = head_fill if i == 0 else fills[(i - 1) % len(fills)]
        cx = x
        for j, val in enumerate(row):
            run = {"text": val} if isinstance(val, str) else val
            cell = t.cell(i, j)
            cell.fill.solid(); cell.fill.fore_color.rgb = rgb(bg)
            cell.margin_left = cell.margin_right = 14 * PX
            cell.margin_top = cell.margin_bottom = 4 * PX
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run(); r.text = run["text"]
            f = r.font; f.name = HEAD; f.size = Pt(size / 2)
            f.bold = i == 0 or (bold_first and j == 0)
            f.color.rgb = rgb(head_color if i == 0 else color)
            if run.get("blank"):
                mark(r)
            cur["ops"].append({"t": "rect", "x": cx, "y": y + i * row_h, "w": widths[j], "h": row_h - 2, "fill": bg, "radius": 0, "shape": "rect"})
            cur["ops"].append({"t": "text", "x": cx + 14, "y": y + i * row_h, "w": widths[j] - 28, "h": row_h, "size": size, "font": HEAD,
                               "color": head_color if i == 0 else color, "bold": bool(f.bold), "align": "l", "valign": "m", "lh": 1.1,
                               "paras": [[run]]})
            cx += widths[j]


def finish():
    s = cur["s"]
    sld = s._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    tr = sld.makeelement(qn("p:transition"), {"spd": "fast"})
    tr.append(tr.makeelement(qn("p:fade"), {}))
    anchor = sld.find(qn("p:clrMapOvr"))
    anchor.addnext(tr)


# ================================================================= 1 cover
new_slide(1, INK, (96, 220, 1560, 330), "Where weather-triggered crop cover can safely be piloted", 96, WHITE)
photo("tassels", 0, 0, 1920, 1080, focus=(0.5, 0.35), scrim=[(INK, "l", 0.96, 0.0, 0.88), (INK, "b", 0.97, 0.0, 0.55)],
      alt="Storm clouds building over a green cornfield")
eyebrow(96, 130, "ABDA SKILL-GAP CAPSTONE · FINAL PRESENTATION", CORN, INK)
title()
rect(96, 576, 120, 12, CORN); rect(222, 576, 120, 12, CORAL); rect(348, 576, 120, 12, SKY)
text(96, 620, 1500, 40, [["Team T04 · ", {"text": "[team name]", "blank": True}, " · Target role: Data Engineer I, Amazon · XIME Bengaluru"]], size=28, color=WHITE)
members = [("Ashish Kumar Shrivastava", "BA05010", CORN, INK), ("C. Prashanth", "BA05015", CORAL, WHITE),
           ("Ishwarya Lakshmi V", "BA05023", SKY, WHITE), ("Reva Pradeep", "BA05047", LEAF, WHITE),
           ("Shwetha Shyam Mathew", "BA05054", BERRY, WHITE)]
for k, (nm, roll, fill, fg) in enumerate(members):
    x = 96 + k * 348
    rect(x, 740, 330, 196, fill, radius=22)
    text(x + 22, 760, 292, 70, nm, size=28, color=fg, bold=True, lh=1.08)
    text(x + 22, 846, 290, 28, roll, size=20, color=fg, font=MONO)
    text(x + 22, 888, 290, 30, [[{"text": "[course role]", "blank": True}]], size=20, font=MONO)
text(96, 1022, 900, 30, [[{"text": "[date] · [time] · [venue]", "blank": True}]], size=18, font=MONO, valign="m")
credit("tassels", 1250, 24, 646, align="r")
text(1704, 1022, 128, 30, "1 / 10", size=18, color=WHITE, font=MONO, align="r", valign="m")
finish()

# ================================================================= 2 client brief
new_slide(2, PAPER, (730, 150, 1100, 150), "The client brief: Data Engineer I at Amazon", 62, INK)
photo("iowa_fields", 0, 0, 640, 1080, focus=(0.62, 0.5), scrim=(INK, "b", 0.55, 0.0, 0.35), alt="Rows of corn around a farmstead in Iowa")
credit("iowa_fields", 16, 1030, 608)
eyebrow(730, 76, "1 · THE CLIENT BRIEF", SKY)
title()
rect(730, 330, 540, 640, SKY, radius=28)
text(766, 362, 470, 44, "The posting", size=36, color=WHITE, bold=True)
lab = lambda t: {"text": t, "bold": True, "color": CORN}
text(766, 430, 470, 470, [
    [lab("Level and location  "), "1+ years basic · Bengaluru"],
    [lab("Must-have  "), "SQL, scripting, modelling and ETL, big data, AWS, testing"],
    [lab("Nice-to-have  "), "Spark, Hadoop, Hive or EMR; an ETL tool"],
    [lab("Business skills  "), "gather needs; explain simply"],
    [lab("Source  "), {"text": "amazon.jobs, job 10582732", "url": POSTING}, ", accessed 27 Oct 2026"],
], size=27, color=WHITE, gap=26)
text(766, 906, 470, 40, "Copied by hand; source in Appendix A.", size=21, color=ICE)
rect(1292, 330, 540, 250, CORN, radius=28)
text(1328, 358, 470, 40, "Business problem", size=34, bold=True)
text(1328, 414, 470, 150, "Before each season, a product head picks which weather trigger to sell, where, and at what price.", size=27)
text(1292, 616, 540, 40, "Research questions", size=34, bold=True)
for k, (q, c) in enumerate([("Which posting skills show our largest gaps?", CORAL), ("How often do weather triggers miss crop losses?", LEAF), ("Did the build shrink our top-three gaps?", VIOLET)]):
    y = 676 + k * 100
    rect(1292, y, 540, 88, WHITE, radius=20)
    rect(1308, y + 14, 60, 60, c, shape="oval")
    text(1308, y + 14, 60, 60, str(k + 1), size=30, color=WHITE, bold=True, align="c", valign="m")
    text(1388, y + 6, 430, 76, q, size=24, valign="m", lh=1.1)
footer(2, "ABDA Skill-Gap Capstone · T04", x=730)
finish()

# ================================================================= 3 skill gap
new_slide(3, INK, (96, 146, 1180, 140), "Top gaps: big data, AWS and test automation", 56, WHITE)
photo("servers", 1300, 0, 620, 1080, focus=(0.38, 0.5), scrim=(INK, "l", 1.0, 0.0, 0.4), alt="Aisle of server racks with green and blue status lights")
credit("servers", 1318, 1030 - 44, 584)
eyebrow(96, 76, "2 · SKILL GAP, BEFORE THE BUILD", CORAL)
title()
for k, (score, nm, sub, c) in enumerate([("6.0", "Big data and MPP", "team average 0.0", CORAL), ("6.0", "AWS data services", "team average 0.0", BERRY), ("5.6", "Test automation", "team average 0.2", VIOLET)]):
    x = 96 + k * 392
    rect(x, 312, 368, 250, c, radius=28)
    text(x + 28, 324, 320, 120, score, size=104, color=WHITE, bold=True)
    text(x + 28, 458, 320, 40, nm, size=30, color=WHITE, bold=True)
    text(x + 28, 508, 320, 30, sub, size=19, color=WHITE, font=MONO)
table(96, 598, [500, 130, 190, 170], [
    ["Skill in the ad", "Type", "Team avg", "Gap score"],
    ["Big data / MPP · top 3", "Must", "0.0", "6.0"],
    ["AWS data services · top 3", "Must", "0.0", "6.0"],
    ["Test automation · top 3", "Must", "0.2", "5.6"],
    ["Building ETL pipelines", "Must", "0.6", "4.8"],
    ["Data modelling, warehousing", "Must", "0.8", "4.4"],
    ["All 10 skills are in the report", "", "", ""],
], 52, CORN, INK, [WHITE, ICE], size=23)
rect(1110, 598, 440, 364, PAPER, radius=24)
text(1140, 622, 390, 36, "How we scored it", size=30, bold=True)
text(1140, 672, 390, 66, "Gap = Importance × (3 − team avg)", size=23, color=VIOLET, font=MONO, bold=True)
text(1140, 752, 390, 200, ["Importance: must-have 2, nice-to-have 1.", "Rating: 0 never heard of it, 1 know the idea, 2 used it with help, 3 can do it alone.", "Honesty rule: a 3 needs a cell the member can explain. Ratings are provisional."], size=20, gap=14)
footer(3, "ABDA Skill-Gap Capstone · T04", color=WHITE)
finish()

# ================================================================= 4 research design
new_slide(4, PAPER, (96, 270, 1700, 90), "We built a pipeline, then stress-tested its answers", 62, WHITE)
photo("davis_station", 0, 0, 1920, 440, focus=(0.5, 0.3), scrim=[(INK, "l", 0.88, 0.1, 0.9), (INK, "b", 0.7, 0.0, 0.6)], alt="Automatic weather station on a tripod beside farm fields")
credit("davis_station", 1290, 20, 606, align="r")
eyebrow(96, 196, "3 · RESEARCH DESIGN AND DATA", CORN, INK)
title()
steps = [("CP1", "Identify", "Posting and gap matrix", CORAL), ("CP2", "Define", "Decision, data, checks", BERRY),
         ("CP3", "Build", "Bronze and silver tables", VIOLET), ("CP4", "Demonstrate", "Gold tables and dashboard", SKY),
         ("Final", "Evaluate", "Quality, held-out tests", LEAF), ("Today", "Communicate", "Report and this demo", CORN)]
for k, (cp, nm, sub, c) in enumerate(steps):
    x = 96 + k * 292
    fg = INK if c == CORN else WHITE
    rect(x, 480, 276, 232, c, radius=24)
    text(x + 22, 500, 236, 30, cp, size=22, color=fg, font=MONO, bold=True)
    text(x + 22, 548, 244, 40, nm, size=32 if nm != "Communicate" else 31, color=fg, bold=True)
    text(x + 22, 608, 232, 90, sub, size=23, color=fg)
facts = [("DATASET", [["NOAA weather, USDA yields, ", {"text": "AWS registry", "url": "https://registry.opendata.aws/noaa-ghcn/"}]], MINT, LEAF),
         ("LICENCE", [[{"text": "CC0 1.0", "url": "https://creativecommons.org/publicdomain/zero/1.0/"}, "; US government works"]], BLUSH, CORAL),
         ("SIZE", ["476 M weather rows, 2000–2025"], ICE, SKY),
         ("ONE ROW IS", ["One station, day and weather element"], BUTTER, INK)]
for k, (h, body, bg, c) in enumerate(facts):
    x = 96 + k * 437
    rect(x, 752, 421, 220, bg, radius=24)
    text(x + 28, 778, 370, 30, h, size=21, color=c, font=MONO, bold=True)
    text(x + 28, 828, 370, 120, body, size=32, lh=1.12)
footer(4, [["Design science: ", {"text": "Peffers et al., 2007", "url": "https://doi.org/10.2753/MIS0742-1222240302"}, " · ", {"text": "Hevner et al., 2004", "url": "https://doi.org/10.2307/25148625"}]])
finish()

# ================================================================= 5 pipeline
new_slide(5, PAPER, (96, 150, 1700, 90), "Pipeline: raw file to decision in five layers", 62, INK)
eyebrow(96, 76, "4 · WHAT WE BUILT", VIOLET)
title()
layers = [("RAW", "Public files", "NOAA (AWS S3), NASS and Census into Volumes", "/Volumes/…", SKY),
          ("BRONZE", "As-is", "476 M weather rows in Delta tables", "Gap: big data", "A9501F"),
          ("SILVER", "Clean", "Flags out; 90% complete station-years; within 30 km", "Gap: ETL", "52607A"),
          ("GOLD", "Business", "Trigger scores and premiums by county", "Gap: modelling", CORN),
          ("DASHBOARD", "Decision", "4 pages built on 8 gold views", "Gap: explaining", LEAF)]
for k, (h, nm, body, gapline, c) in enumerate(layers):
    x = 96 + k * 352
    fg = INK if c == CORN else WHITE
    rect(x, 286, 320, 372, c, radius=26)
    text(x + 26, 310, 270, 30, h, size=21, color=fg, font=MONO, bold=True)
    text(x + 26, 356, 280, 50, nm, size=40, color=fg, bold=True)
    text(x + 26, 434, 270, 140, body, size=26, color=fg)
    text(x + 26, 600, 280, 32, gapline, size=20, color=fg, font=MONO, bold=True)
    if k < 4:
        rect(x + 304, 448, 62, 48, INK, shape="chevron")
photo("supercomputer", 0, 700, 1920, 380, focus=(0.5, 0.62), scrim=(INK, "b", 0.8, 0.15, 0.8), alt="Rows of computing cabinets lit blue in a NASA data centre")
rect(96, 742, 840, 240, WHITE, radius=24)
text(130, 766, 780, 40, "Quality log table", size=32, bold=True)
text(130, 822, 780, 140, "pipeline_validation: 46 of 46 checks passed, 16 Nov. dq_report logs null rates and quality flags.", size=27)
rect(984, 742, 840, 240, CORN, radius=24)
text(1018, 766, 780, 40, "Run and reproduce", size=32, bold=True)
text(1018, 822, 780, 140, [["Notebooks 00→15 run as Databricks jobs; one rerun needed. Code and README: ", {"text": "GitHub repo", "url": REPO}]], size=27)
footer(5, [["Medallion layers: ", {"text": "Armbrust et al., CIDR 2021", "url": "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"}]], color=WHITE)
credit("supercomputer", 1290, 708, 606, align="r")
finish()

# ================================================================= 6 data quality
new_slide(6, PAPER, (96, 150, 1180, 150), "99.74% of weather rows pass QC; 46 of 46 checks pass", 58, INK)
photo("met_station", 1350, 0, 570, 1080, focus=(0.52, 0.5), scrim=(INK, "b", 0.6, 0.0, 0.3), alt="Meteorological station with instrument shelters and a mast on a lawn")
credit("met_station", 1362, 1030, 546)
eyebrow(96, 76, "5 · DATA QUALITY", LEAF)
title()
for k, (big, small, c) in enumerate([("476.1 M", "Rows loaded to bronze", SKY), ("474.9 M", "Weather rows with no NOAA flag (99.74%)", LEAF), ("46 / 46", "Pipeline checks passed, 16 Nov 2026", BERRY)]):
    x = 96 + k * 400
    rect(x, 326, 376, 220, c, radius=28)
    text(x + 28, 348, 330, 90, big, size=68, color=WHITE, bold=True)
    text(x + 28, 448, 320, 80, small, size=23, color=WHITE)
table(96, 584, [220, 390, 310, 256], [
    ["Dimension", "Rule", "Failing rows", "What we did"],
    ["Completeness", "Station-year has ≥ 90% of season days", "444,770 of 592,992 station-years", "Station-year not used"],
    ["Validity", "No NOAA flag; yield is a number", "1,242,172 weather; 105 yields", "Filtered out"],
    ["Uniqueness", "One station per county-year", "0 of 55,388", "None needed"],
    ["Consistency", "Hit, miss, false-alarm counts add up", "0 of 13,159", "None needed"],
], 80, INK, WHITE, [WHITE, MINT], size=22)
footer(6, [["Quality dimensions: ", {"text": "Wang & Strong, 1996", "url": "https://doi.org/10.1080/07421222.1996.11518099"}]])
finish()

# ================================================================= 7 findings
codes = [("Illinois", "17"), ("Indiana", "18"), ("Iowa", "19"), ("Nebraska", "31"), ("Minnesota", "27")]
held = [round(100 * S[f"{c}_corn"]["nested"]) for _, c in codes]
rand = [round(100 * (1 - S[f"{c}_corn"]["nested_pay"])) for _, c in codes]
assert held == [18, 45, 30, 26, 72], held
new_slide(7, PAPER, (500, 150, 1330, 90), "Only Iowa and Nebraska clearly beat chance in both tests", 46, INK)
photo("drought_2012", 0, 0, 420, 1080, focus=(0.55, 0.5), scrim=(INK, "b", 0.85, 0.0, 0.35), alt="Two people examining drought-damaged corn in Indiana in 2012")
text(28, 920, 366, 80, "Indiana corn in the 2012 drought", size=28, color=WHITE, bold=True, valign="b")
credit("drought_2012", 12, 1030, 396)
eyebrow(500, 76, "6 · FINDINGS", CORAL)
title()
rect(500, 260, 880, 720, WHITE, radius=28)
text(536, 284, 820, 66, "Corn, each year held out: share of loss county-years with no payout (%)", size=24, bold=True)
cd = CategoryChartData()
cd.categories = [n for n, _ in codes]
cd.add_series("Our trigger", held)
cd.add_series("Random trigger, same pay rate", rand)
gf = cur["s"].shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, 520 * PX, 356 * PX, 840 * PX, 550 * PX, cd)
gf._element.nvGraphicFramePr.cNvPr.set("descr", "Corn miss rates with each year held out: Illinois 18, Indiana 45, Iowa 30, Nebraska 26, Minnesota 72 percent; random triggers miss 70 to 81 percent")
ch = gf.chart
ch.font.name = HEAD; ch.font.size = Pt(11); ch.font.color.rgb = rgb(INK)
ch.has_title = False
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
va = ch.value_axis
va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = 100
ch.category_axis.format.line.color.rgb = rgb(INK)
pl = ch.plots[0]; pl.gap_width = 60; pl.overlap = -5
for ser, c in zip(pl.series, [CORAL, "C9CFDE"]):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(c)
    ser.invert_if_negative = False
pl.has_data_labels = True
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(12); pl.data_labels.font.bold = True
cur["ops"].append({"t": "bars", "x": 536, "y": 380, "w": 808, "h": 500, "cats": [n for n, _ in codes],
                   "series": [{"name": "Our trigger", "color": CORAL, "values": held}, {"name": "Random trigger, same pay rate", "color": "C9CFDE", "values": rand}]})
text(536, 926, 820, 34, [[{"text": "Open the live dashboard (Databricks sign-in)", "url": DASH}]], size=22, color=SKY, bold=True, align="c")
ia, ne = S["19_corn"], S["31_corn"]
assert (ia["fwd_missed"], ia["fwd_loss"], ne["fwd_missed"], ne["fwd_loss"]) == (10, 17, 6, 25)
cards = [("F1 · HELD OUT", "IA 30%, NE 26% missed", "Random would miss 76% and 70%. Indiana rises from 11% in-sample to 45%.", CORAL),
         ("F2 · 2016–2025", "IA 59%, NE 24% missed", "Random 90% and 72%. Illinois missed 6 of 7, Indiana 3 of 3.", SKY),
         ("F3 · DISTANCE", "Far stations hurt rain cover", "20–30 km: season-rain cover missed 64% (36 losses). 87 of 470 counties have no usable station within 30 km.", LEAF)]
for k, (h, big, body, c) in enumerate(cards):
    y = 260 + k * 244
    rect(1404, y, 428, 232, c, radius=24)
    text(1430, y + 18, 380, 28, h, size=19, color=WHITE, font=MONO, bold=True)
    text(1430, y + 54, 392, 40, big, size=28, color=WHITE, bold=True)
    text(1430, y + 104, 384, 120, body, size=21, color=WHITE, lh=1.14)
footer(7, [["Chart guidance: ", {"text": "Kelleher & Wagener, 2011", "url": "https://doi.org/10.1016/j.envsoft.2010.12.006"}]], x=500)
finish()

# ================================================================= 8 recommendation
new_slide(8, INK, (96, 190, 1560, 480), "Because the data shows Iowa and Nebraska corn triggers set on 2000–2015 miss 59% and 24% of 2016–2025 losses (random: 90%, 72%), we recommend a one-season pilot of both, with the limit that the test has only 17 and 25 losses.", 62, WHITE)
photo("usda_harvest", 0, 0, 1920, 1080, focus=(0.5, 0.7), scrim=[("7A1F12", "t", 0.97, 0.62, 1.0)], alt="Tractor and harvester working a seed corn field near a grain elevator in Iowa")
eyebrow(96, 96, "7 · OUR RECOMMENDATION", CORN, INK)
title()
for k, (h, body, c) in enumerate([("OWNER", "Product head at the insurer", SKY), ("SUCCESS METRIC", "Misses below random; false alarms ≤ 25%", LEAF), ("EXPECTED EFFECT", "Direction only: more losses paid than a random trigger at equal cost", VIOLET)]):
    x = 96 + k * 584
    rect(x, 724, 560, 230, WHITE, radius=26)
    rect(x + 28, 750, 300, 44, c, radius=22)
    text(x + 28, 751, 300, 42, h, size=19, color=WHITE, font=MONO, bold=True, align="c", valign="m")
    text(x + 30, 820, 500, 116, body, size=31, bold=True, lh=1.12)
footer(8, "ABDA Skill-Gap Capstone · T04", color=WHITE)
credit("usda_harvest", 1270, 24, 626, bg="7A1F12", align="r")
finish()

# ================================================================= 9 governance
new_slide(9, PAPER, (96, 150, 1700, 90), "Public data, no personal records; study use only", 62, INK)
eyebrow(96, 76, "8 · GOVERNANCE AND LIMITS", BERRY)
title()
tiles = [("Licence", [["GHCN-Daily ", {"text": "CC0 1.0", "url": "https://creativecommons.org/publicdomain/zero/1.0/"}, "; NASS and Census are US government works, credited."]], SKY),
         ("Privacy", [["No personal data; withheld yields never inferred (", {"text": "DPDP Act, 2023", "url": "https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf"}, ")."]], VIOLET),
         ("Bias", ["87 of 470 counties never have a usable station within 30 km, so remote farmers could be left without cover."], BERRY),
         ("Data quality", ["Only 25% of station-years are complete enough, so some counties lean on a farther station."], LEAF)]
for k, (h, body, c) in enumerate(tiles):
    x = 96 + k * 437
    rect(x, 286, 421, 340, c, radius=28)
    text(x + 28, 314, 370, 50, h, size=40, color=WHITE, bold=True)
    text(x + 28, 394, 370, 220, body, size=27, color=WHITE)
photo("flood_corn", 0, 668, 1920, 412, focus=(0.5, 0.72), scrim=(INK, "b", 0.72, 0.1, 0.7), alt="Flooded corn field in Illinois, June 2008")
rect(96, 726, 1736, 250, WHITE, radius=26)
text(132, 756, 1660, 90, [[{"text": "Biggest limit: ", "color": CORAL, "bold": True}, "the later-year test has only 17 (Iowa) and 25 (Nebraska) loss county-years, bunched in a few seasons."]], size=32)
text(132, 872, 1660, 90, [[{"text": "Platform: ", "color": SKY, "bold": True}, "Free Edition is serverless, with a daily quota and non-commercial use; premiums are study results, not quotes (", {"text": "Databricks limits", "url": "https://docs.databricks.com/aws/en/getting-started/free-edition-limitations"}, ")."]], size=27)
footer(9, [["Bias: ", {"text": "Mehrabi et al., 2021", "url": "https://doi.org/10.1145/3457607"}, " · Datasheets: ", {"text": "Gebru et al., 2021", "url": "https://doi.org/10.1145/3458723"}]], color=WHITE)
credit("flood_corn", 1290, 676, 606, align="r")
finish()

# ================================================================= 10 gap closed
new_slide(10, INK, (96, 150, 1720, 90), "After-ratings pending; two top gaps only partly practised", 56, WHITE)
photo("iowa_harvest", 0, 640, 1920, 440, focus=(0.7, 0.75), scrim=[(INK, "t", 1.0, 0.0, 0.45), (INK, "b", 0.8, 0.0, 0.3)], alt="Red combine harvesting corn in Iowa at the end of the day")
eyebrow(96, 76, "9 · GAP CLOSED AND WHAT WE LEARNED", LEAF)
title()
table(96, 288, [330, 190, 190, 400], [
    ["Top-3 skill", "Gap before", "Gap after", "Work as proof"],
    ["Big data / MPP", "6.0", {"text": "[ rate ]", "blank": True}, "PySpark, nb 05–13"],
    ["AWS data services", "6.0", {"text": "[ rate ]", "blank": True}, "S3 reads only, nb 01, 03"],
    ["Test automation", "5.6", {"text": "[ rate ]", "blank": True}, "Checks, nb 15; no unit tests"],
], 74, CORN, INK, [WHITE, ICE], size=24)
rect(1242, 288, 590, 244, CORAL, radius=24)
text(1272, 310, 540, 40, "What broke, and the fix", size=30, color=WHITE, bold=True)
text(1272, 366, 540, 160, ["Casting “(D)” yields failed → try_cast, then drop.", "Same-year scores flattered us → held-out tests."], size=24, color=WHITE, gap=18)
rect(1242, 552, 590, 140, SKY, radius=24)
text(1272, 570, 540, 36, "Next step", size=30, color=WHITE, bold=True)
text(1272, 622, 540, 60, "Refit on past years only; add unit tests.", size=24, color=WHITE)
doi = lambda t, u: {"text": t, "url": u}
text(96, 616, 1110, 76, [["References: ", doi("Hevner et al., 2004", "https://doi.org/10.2307/25148625"), " · ", doi("Peffers et al., 2007", "https://doi.org/10.2753/MIS0742-1222240302"), " · ", doi("Armbrust et al., 2021", "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"), " · ", doi("Wang & Strong, 1996", "https://doi.org/10.1080/07421222.1996.11518099"), " · full list in the report"]], size=19, color=ICE)
text(96, 872, 1200, 90, "Questions welcome", size=72, color=WHITE, bold=True)
footer(10, "ABDA Skill-Gap Capstone · T04", color=WHITE)
credit("iowa_harvest", 1290, 968, 606, align="r")
finish()

# ------------------------------------------------------------------ notes, properties, save
n7 = slides[6].notes_slide.notes_text_frame
n7.text = n7.text.replace("this slide's chart shows what happens when that advantage is removed", "this slide's chart shows each year held out, beside a random trigger with the same pay rate")
cp = prs.core_properties
cp.author = cp.last_modified_by = "Team T04"
cp.title = "T04 Final Presentation: weather-triggered crop cover"
cp.language = "en-GB"
prs.save(OUT)
json.dump(OPS, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
assert len(Presentation(OUT).slides) == 10
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB")
