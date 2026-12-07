"""Team 4 final presentation, restructured to the faculty's 11-slide order plus appendix.

Usage: python build_deck_final.py
Reads: T04_Final_Presentation.pptx (theme and layout only), photos/, figs/, sensitivity_holdout.json
Writes: T04_Final_Presentation_v2.pptx

Main deck: 1 cover, 2 business problem, 3 data, 4 workflow, 5 architecture, 6 medallion layers,
7 insurer findings, 8 farmer findings, 9 insights and recommendation, 10 learnings, 11 thank you.
Appendix: client brief, skill gap, data quality, governance, dashboard tours, references.
Every number comes from research-notes.md or the report appendices.
"""
import json, os

from PIL import Image, ImageOps
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Pt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # docs/final
PHOTOS = os.path.join(HERE, "photos")
FIGS = os.path.join(HERE, "figs")
CROPS = os.path.join(PHOTOS, "crops")
os.makedirs(CROPS, exist_ok=True)
BASE = os.path.join(HERE, "T04_Final_Presentation.pptx")
OUT = os.environ.get("DECK_OUT") or os.path.join(HERE, "2026-12-07", "T04_Final_Presentation_v4.pptx")
CRED = json.load(open(os.path.join(PHOTOS, "credits.json"), encoding="utf-8"))
S = json.load(open(os.path.join(HERE, "sensitivity_holdout.json")))

REPO = "https://github.com/cprashanth666666-sys/bigdata-noaa-ghcn"
DASH = "https://dbc-d4bd1829-d2ae.cloud.databricks.com/dashboardsv3/01f1e7efb8d312aa9a04c3e417b618b0/published"
POSTING = "https://amazon.jobs/en/jobs/10582732/data-engineer-i"

INK, PAPER, WHITE = "101B3D", "FFF7E8", "FFFFFF"
CORN, LEAF, SKY, CORAL, BERRY, VIOLET = "FFC52E", "087F5B", "2352E0", "D93A26", "B8246F", "5A35D6"
MINT, BLUSH, ICE, BUTTER = "DDF5EA", "FFE3DC", "E2EAFF", "FFEFC0"
BRONZE, SILVER = "A9501F", "52607A"
HEAD, MONO = "Segoe UI", "Consolas"          # both ship with Windows, so the deck renders the same everywhere
PX = 6350                                    # EMU per canvas pixel (1920 x 1080 canvas)
MAIN = 11

prs = Presentation(BASE)
# keep the theme and layouts, drop the old slides
for sldId in list(prs.slides._sldIdLst):
    prs.part.drop_rel(sldId.rId)
    prs.slides._sldIdLst.remove(sldId)
LAYOUT = prs.slide_layouts[1]
cur = None


def rgb(h):
    return RGBColor.from_string(h)


def set_notes(slide, notes):
    """The template's notes master has no body placeholder, so add one to the notes slide when missing."""
    ns = slide.notes_slide
    if ns.notes_text_frame is None:
        xml = ('<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
               'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
               '<p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
               '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
               '<p:spPr><a:xfrm><a:off x="685800" y="4400550"/><a:ext cx="5486400" cy="3600450"/></a:xfrm>'
               '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
               '<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-GB"/></a:p></p:txBody></p:sp>')
        from lxml import etree
        ns.shapes._spTree.append(etree.fromstring(xml))
    ns.notes_text_frame.text = notes


def new_slide(bg, title_box, title_text, size, color, notes=""):
    global cur
    s = prs.slides.add_slide(LAYOUT)
    phs = list(s.placeholders)
    tph = [p for p in phs if p.placeholder_format.type == 1][0]
    for p in phs:
        if p.shape_id != tph.shape_id:
            p._element.getparent().remove(p._element)
    fill = s.background.fill
    fill.solid(); fill.fore_color.rgb = rgb(bg)
    cur = {"s": s, "ph": tph, "title": (title_box, title_text, size, color), "n": len(prs.slides)}
    if notes:
        set_notes(s, notes)


def title():
    (x, y, w, h), t, size, color = cur["title"]
    ph = cur["ph"]
    tree = cur["s"].shapes._spTree
    tree.remove(ph._element); tree.append(ph._element)
    ph.left, ph.top, ph.width, ph.height = x * PX, y * PX, w * PX, h * PX
    tf = ph.text_frame
    tf.clear(); tf.word_wrap = True; tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT; p.line_spacing = 0.92
    r = p.add_run(); r.text = t
    f = r.font; f.size = Pt(size / 2); f.bold = True; f.name = HEAD; f.color.rgb = rgb(color)


def rect(x, y, w, h, fill, radius=0, shape="rect", line=None):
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
    return sh


def text(x, y, w, h, paras, size=28, color=INK, font=HEAD, bold=False, align="l", valign="t", lh=1.18, gap=0):
    """paras: str | list of paragraphs; a paragraph is str | list of runs (str or dict)."""
    if isinstance(paras, str):
        paras = [paras]
    norm = [[{"text": r} if isinstance(r, str) else r for r in ([p] if isinstance(p, (str, dict)) else p)] for p in paras]
    tb = cur["s"].shapes.add_textbox(x * PX, y * PX, w * PX, h * PX)
    tf = tb.text_frame
    tf.word_wrap = True; tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[valign]
    for i, runs in enumerate(norm):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = lh * 0.84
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
    return tb


HLINK = "http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor"


def keep_text_colour(run):
    """Links take the run's own colour, so they stay readable on dark and coloured fills."""
    h = run._r.get_or_add_rPr().find(qn("a:hlinkClick"))
    lst = h.makeelement(qn("a:extLst"), {})
    ext = lst.makeelement(qn("a:ext"), {"uri": "{A12FA001-AC4F-418D-AE19-62706E023703}"})
    ext.append(ext.makeelement("{%s}hlinkClr" % HLINK, {"val": "tx"}, nsmap={"ahyp": HLINK}))
    lst.append(ext); h.append(lst)


def photo(key, x, y, w, h, focus=(0.5, 0.5), scrim=None, alt=""):
    """Crop a licensed photo to the box; scrim = (hex, side, strong_alpha, weak_alpha, reach) baked in."""
    im = Image.open(os.path.join(PHOTOS, key + ".jpg")).convert("RGB")
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=focus)
    if scrim:
        for color, side, a0, a1, reach in (scrim if isinstance(scrim, list) else [scrim]):
            n = w if side in "lr" else h
            ramp = []
            for i in range(n):
                d = i if side in "lt" else n - 1 - i
                k = min(1.0, d / (n * reach)); k = k * k * (3 - 2 * k)
                ramp.append(int(255 * (a0 + (a1 - a0) * k)))
            m = Image.new("L", (n, 1)); m.putdata(ramp)
            m = m.resize((w, h)) if side in "lr" else m.rotate(-90, expand=True).resize((w, h))
            im = Image.composite(Image.new("RGB", (w, h), "#" + color), im, m)
    fn = f"v2_s{cur['n']:02d}_{key}.jpg"
    im.save(os.path.join(CROPS, fn), quality=86, optimize=True)
    pic = cur["s"].shapes.add_picture(os.path.join(CROPS, fn), x * PX, y * PX, w * PX, h * PX)
    pic._element.nvPicPr.cNvPr.set("descr", alt or CRED[key].get("desc", key))


def figure(name, x, y, w, crop=None, alt="", frame=True, max_h=None):
    """Place a screenshot at width w (height from its aspect). crop = (l, t, r, b) in source pixels. Returns height."""
    im = Image.open(os.path.join(FIGS, name + ".png")).convert("RGB")
    if crop:
        im = im.crop(crop)
    h = round(w * im.height / im.width)
    if max_h and h > max_h:
        h = max_h; w = round(h * im.width / im.height)
    im = im.resize((min(im.width, w * 2), min(im.height, h * 2)), Image.LANCZOS)
    fn = f"v2_s{cur['n']:02d}_{name}.png"
    im.save(os.path.join(CROPS, fn), optimize=True)
    if frame:
        rect(x - 8, y - 8, w + 16, h + 16, WHITE, radius=14, line="C9CFDE")
    pic = cur["s"].shapes.add_picture(os.path.join(CROPS, fn), x * PX, y * PX, w * PX, h * PX)
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return w, h


SHORT = {"tassels": "Nicholas A. Tonelli", "iowa_fields": "inkknife_2000", "servers": "The National Archives (UK)",
         "davis_station": "Cjp24", "supercomputer": "NASA Goddard", "met_station": "Nataliya Shestakova",
         "drought_2012": "USDA", "usda_harvest": "USDA / Preston Keres", "flood_corn": "Robert Kaufmann (FEMA)",
         "iowa_harvest": "Bill Whittaker"}


def credit(key, x, y, w, color=WHITE, bg=INK, align="l"):
    c = CRED[key]
    label = f"Photo: {SHORT[key]} · {c['license']} · Commons"
    rect(x, y, w, 30, bg, radius=6)
    text(x + 10, y + 2, w - 20, 26, [[{"text": label, "url": c["page"]}]], size=15, color=color, font=MONO, valign="m", align=align)


def eyebrow(x, y, label, fill, color=WHITE):
    w = int(len(label) * 13.4) + 44
    rect(x, y, w, 46, fill, radius=23)
    text(x, y + 1, w, 44, label, size=20, color=color, font=MONO, bold=True, align="c", valign="m")


def footer(left, color=INK, x=96, label=None):
    if left:
        text(x, 1022, 1350, 30, left, size=18, color=color, font=MONO, valign="m")
    lab = label or f"{cur['n']} / {MAIN}"
    text(1704, 1022, 128, 30, lab, size=18, color=color, font=MONO, align="r", valign="m")


def table(x, y, widths, rows, row_h, head_fill, head_color, fills, color=INK, size=24, bold_first=True, head_h=None):
    w = sum(widths)
    head_h = head_h or row_h
    total = head_h + row_h * (len(rows) - 1)
    t = cur["s"].shapes.add_table(len(rows), len(widths), x * PX, y * PX, w * PX, total * PX).table
    t._tbl.tblPr.set("bandRow", "0"); t._tbl.tblPr.set("firstRow", "1")
    for j, cw in enumerate(widths):
        t.columns[j].width = cw * PX
    for i, row in enumerate(rows):
        t.rows[i].height = (head_h if i == 0 else row_h) * PX
        bg = head_fill if i == 0 else fills[(i - 1) % len(fills)]
        for j, val in enumerate(row):
            run = {"text": val} if isinstance(val, str) else val
            cell = t.cell(i, j)
            cell.fill.solid(); cell.fill.fore_color.rgb = rgb(bg)
            cell.margin_left = cell.margin_right = 14 * PX
            cell.margin_top = cell.margin_bottom = 4 * PX
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            r = cell.text_frame.paragraphs[0].add_run(); r.text = run["text"]
            f = r.font; f.name = HEAD; f.size = Pt(size / 2)
            f.bold = i == 0 or (bold_first and j == 0)
            f.color.rgb = rgb(head_color if i == 0 else color)


def finish():
    sld = cur["s"]._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    tr = sld.makeelement(qn("p:transition"), {"spd": "fast"})
    tr.append(tr.makeelement(qn("p:fade"), {}))
    sld.find(qn("p:clrMapOvr")).addnext(tr)


def card(x, y, w, h, fill, label, body, fg=WHITE, label_size=19, body_size=25, body_y=58, gap=10, radius=24):
    """Coloured card: mono label on top, body paragraphs below."""
    rect(x, y, w, h, fill, radius=radius)
    text(x + 26, y + 20, w - 52, 28, label, size=label_size, color=fg, font=MONO, bold=True)
    text(x + 26, y + body_y, w - 52, h - body_y - 14, body, size=body_size, color=fg, gap=gap, lh=1.14)


# ================================================================= 1 cover
new_slide(INK, (96, 220, 1560, 330), "Where weather-triggered crop cover can safely be piloted", 96, WHITE,
          notes="Welcome. Team 4 built a Databricks pipeline on public weather and crop-yield data to show where weather-triggered crop "
                "insurance misses real losses, and what to pilot first. Target role for the course: Data Engineer I, Amazon.")
photo("tassels", 0, 0, 1920, 1080, focus=(0.5, 0.35), scrim=[(INK, "l", 0.96, 0.0, 0.88), (INK, "b", 0.97, 0.0, 0.55)],
      alt="Storm clouds building over a green cornfield")
eyebrow(96, 130, "ABDA SKILL-GAP CAPSTONE · FINAL PRESENTATION", CORN, INK)
title()
rect(96, 576, 120, 12, CORN); rect(222, 576, 120, 12, CORAL); rect(348, 576, 120, 12, SKY)
text(96, 620, 1500, 40, "Team 4 (T04) · Target role: Data Engineer I, Amazon · XIME Bengaluru", size=28, color=WHITE)
members = [("Ashish Kumar Shrivastava", "BA05010", CORN, INK, "Governance Guardian and developer"),
           ("C. Prashanth", "BA05015", CORAL, WHITE, "Project Captain"),
           ("Ishwarya Lakshmi V", "BA05023", SKY, WHITE, "Data Wrangler"),
           ("Reva Pradeep", "BA05047", LEAF, WHITE, "Analyst"),
           ("Shwetha Shyam Mathew", "BA05054", BERRY, WHITE, "Storyteller")]
for k, (nm, roll, fill, fg, role) in enumerate(members):
    x = 96 + k * 348
    rect(x, 740, 330, 196, fill, radius=22)
    text(x + 22, 760, 292, 70, nm, size=28, color=fg, bold=True, lh=1.08)
    text(x + 22, 846, 290, 28, roll, size=20, color=fg, font=MONO)
    text(x + 22, 880, 292, 52, role, size=19, color=fg, font=MONO, lh=1.1)
credit("tassels", 1250, 24, 646, align="r")
footer(None, color=WHITE)
finish()

# ================================================================= 2 business problem
new_slide(PAPER, (600, 150, 1230, 200), "Weather cover can miss the farmers it is meant to protect", 62, INK,
          notes="Why: parametric cover pays when a weather number crosses a threshold, with no loss inspection. Its weak point is basis risk: "
                "the farm fails but the station says fine, so nothing is paid. Purpose: measure that miss rate county by county from public data "
                "and price the cover. Who benefits: the insurer's product head, who decides what to sell, and the farmer, who learns the real chance of being paid.")
photo("drought_2012", 0, 0, 520, 1080, focus=(0.55, 0.5), scrim=(INK, "b", 0.85, 0.0, 0.35), alt="Two people examining drought-damaged corn in Indiana in 2012")
text(28, 900, 466, 100, "Indiana corn in the 2012 drought", size=30, color=WHITE, bold=True, valign="b")
credit("drought_2012", 12, 1030, 496)
eyebrow(600, 76, "1 · THE BUSINESS PROBLEM", CORAL)
title()
text(600, 362, 1230, 130, "Weather-triggered (parametric) cover pays fast when rain or heat crosses a set line. But if the station says “fine” while the farm fails, the farmer gets nothing.", size=30)
card(600, 520, 396, 340, CORAL, "WHY IT MATTERS",
     ["A real loss with no payout is a miss.", "Insurers do not know which trigger misses least, where, or at what price."], body_size=29, body_y=64, gap=16)
card(1017, 520, 396, 340, SKY, "OUR PURPOSE",
     ["Measure the miss rate county by county from 26 years of public weather and yield data.", "Then price the cover and choose where to pilot."], body_size=29, body_y=64, gap=16)
card(1434, 520, 396, 340, LEAF, "WHO BENEFITS",
     [[{"text": "Insurer product head: ", "bold": True}, "which trigger, what price, where not to sell."],
      [{"text": "Farmer: ", "bold": True}, "knows the cost and the real chance of being paid."]], body_size=29, body_y=64, gap=16)
rect(600, 888, 1230, 100, CORN, radius=22)
text(630, 888, 1170, 100, [[{"text": "476 M", "bold": True}, " weather rows  ·  ", {"text": "470", "bold": True}, " counties  ·  ", {"text": "5", "bold": True}, " Corn Belt states  ·  ", {"text": "2000–2025", "bold": True}]],
     size=32, valign="m", align="c")
footer("ABDA Skill-Gap Capstone · T04", x=600)
finish()

# ================================================================= 3 data
new_slide(INK, (96, 146, 1700, 100), "Three public sources feed the pipeline: 476 million weather rows", 56, WHITE,
          notes="NOAA GHCN-Daily is the weather: one row per station, day and element, read from the public AWS S3 bucket. USDA NASS gives annual county yields for corn and soybeans, "
                "which we turn into loss years. The Census gazetteer gives each county's centre, so we can find the nearest weather station. All three are public; "
                "GHCN-Daily is CC0 and NASS and Census are US government works. The India pilot is exploratory and does not support the recommendation.")
eyebrow(96, 76, "2 · THE DATA", CORN, INK)
title()
cols = [("NOAA GHCN-DAILY · WEATHER", SKY, "476.1 M rows", "2000–2025 · 79,944 station IDs · AWS S3 bucket noaa-ghcn-pds",
         [("One row is", "one station, one day, one weather element"),
          ("Features", "station_id, date, element (PRCP rain, TMAX and TMIN heat), value, q_flag"),
          ("Used for", "rain and heat triggers; q_flag removes bad readings")]),
        ("USDA NASS QUICK STATS · YIELDS", LEAF, "2.2 M yield rows", "From a 23.9 M-row crops file · corn and soybeans · by county and year",
         [("One row is", "one county, crop and year"),
          ("Features", "state and county code, commodity, year, yield value"),
          ("Used for", "loss label: yield below 85% of the county trend")]),
        ("US CENSUS GAZETTEER · COUNTIES", VIOLET, "3,222 counties", "2024 file · 470 Corn Belt counties used (IL, IN, IA, MN, NE)",
         [("One row is", "one county"),
          ("Features", "county code, name, centre latitude and longitude"),
          ("Used for", "distance from each county to its nearest weather station")])]
for k, (hd, c, big, sub, feats) in enumerate(cols):
    x = 96 + k * 584
    rect(x, 286, 560, 560, c, radius=28)
    text(x + 28, 308, 504, 28, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(x + 28, 346, 504, 76, big, size=56, color=WHITE, bold=True)
    text(x + 28, 424, 504, 66, sub, size=21, color=WHITE, font=MONO, lh=1.1)
    for j, (a, b) in enumerate(feats):
        y = 510 + j * 110
        rect(x + 28, y, 504, 98, WHITE, radius=16)
        text(x + 46, y + 8, 468, 26, a.upper(), size=17, color=c, font=MONO, bold=True)
        text(x + 46, y + 36, 468, 60, b, size=22, lh=1.08)
rect(96, 872, 1728, 112, CORN, radius=24)
text(126, 876, 1668, 104, [[{"text": "How they join:  ", "bold": True}, "weather station → nearest usable station within 30 km of the county centre → county-year weather features, matched to the county's yield → loss year or not."]],
     size=27, valign="m", lh=1.12)
footer("Licences: GHCN-Daily CC0 1.0; NASS and Census are US government works. India pilot (IMD, DES) is exploratory.", color=WHITE)
finish()

# ================================================================= 4 workflow
new_slide(PAPER, (96, 150, 1720, 100), "Six steps turn raw files into a price and a no-sell list", 62, INK,
          notes="This is the project's own workflow, not a generic one. Notebooks 01 to 03 ingest. 04 to 07 clean and link counties to usable stations. 08 to 10 build weather features and the loss label. "
                "11 and 12 score every trigger. 13 prices. 14 and 15 publish the dashboard views and run 46 checks. The three decisions at the bottom are what the insurer's product head actually asks.")
eyebrow(96, 76, "3 · OUR WORKFLOW", VIOLET)
title()
steps = [("1", "Ingest", "nb 01–03", "NOAA, NASS and Census files into Volumes, then Delta tables", SKY),
         ("2", "Clean and link", "nb 04–07", "Drop flagged readings; keep station-years ≥ 90% complete; link each county to a station within 30 km", BERRY),
         ("3", "Features and loss", "nb 08–10", "Season rain, driest 30 days, heat days, dry spell. Loss = yield below 85% of trend", VIOLET),
         ("4", "Score triggers", "nb 11–12", "5 indices × 5 pay rates: hits, misses, false alarms, and effect of distance", CORAL),
         ("5", "Price", "nb 13", "Burn-cost premium plus 25% loading; worst-year payout", "B77A00"),
         ("6", "Validate, publish", "nb 14–15", "8 views, a 4-page dashboard, 46 of 46 checks passed", LEAF)]
for k, (n, nm, nb, body, c) in enumerate(steps):
    x = 96 + k * 292
    rect(x, 286, 276, 400, c, radius=24)
    rect(x + 22, 308, 56, 56, WHITE, shape="oval")
    text(x + 22, 308, 56, 56, n, size=30, color=c, bold=True, align="c", valign="m")
    text(x + 92, 316, 170, 40, nb, size=21, color=WHITE, font=MONO, bold=True, valign="m")
    text(x + 22, 384, 238, 80, nm, size=32, color=WHITE, bold=True, lh=1.05)
    text(x + 22, 470, 236, 206, body, size=24, color=WHITE, lh=1.1)
text(96, 716, 1720, 40, "THE THREE DECISIONS IT ANSWERS", size=22, color=VIOLET, font=MONO, bold=True)
qs = [("Which trigger should we sell?", "Held-out miss rate by state", CORAL), ("At what price?", "Premium per acre and worst-year payout", SKY),
      ("Where should we not sell?", "Counties with no usable station within 30 km", LEAF)]
for k, (q, a, c) in enumerate(qs):
    x = 96 + k * 584
    rect(x, 764, 560, 210, WHITE, radius=24)
    rect(x, 764, 14, 210, c, radius=7)
    text(x + 40, 786, 500, 80, q, size=32, bold=True, lh=1.05)
    text(x + 40, 880, 500, 80, [[{"text": "Answer: ", "bold": True, "color": c}, a]], size=24, lh=1.1)
footer("Notebook code: github.com/cprashanth666666-sys/bigdata-noaa-ghcn")
finish()

# ================================================================= 5 architecture
new_slide(INK, (96, 150, 1720, 100), "Free Databricks runs the pipeline, from S3 to dashboard", 58, WHITE,
          notes="Databricks Free Edition is the platform: Unity Catalog holds the Volumes and Delta tables in workspace.default, PySpark notebooks run on serverless compute, "
                "a Databricks Job runs notebooks 06 to 15, and a SQL warehouse serves the AI/BI dashboard. Source data comes from the public AWS S3 bucket. "
                "GitHub holds the notebooks. Small Python scripts run on a laptop to build the dashboard, run the held-out test and export the PARIS page. "
                "Free Edition limits: serverless only, one small SQL warehouse, a daily quota and non-commercial use, which is why we filter early and partition weather by year.")
eyebrow(96, 76, "4 · ARCHITECTURE AND SOFTWARE", CORN, INK)
title()
blocks = [("SOURCES", SKY, ["AWS S3 public bucket noaa-ghcn-pds (weather)", "USDA NASS Quick Stats (yields)", "US Census Gazetteer (county centres)"]),
          ("STORAGE", BERRY, ["Unity Catalog, catalog workspace.default", "Volumes hold the raw files", "Delta tables hold every layer"]),
          ("COMPUTE", VIOLET, ["PySpark and SQL notebooks", "Serverless compute", "Databricks Job runs nb 06–15"]),
          ("SERVE", LEAF, ["SQL warehouse (2X-Small)", "8 views, named v_*", "AI/BI dashboard, 4 pages"]),
          ("USERS", CORN, ["Insurer product head", "Farmer, through the PARIS page", "(offline HTML, no sign-in)"])]
for k, (hd, c, items) in enumerate(blocks):
    x = 96 + k * 352
    fg = INK if c == CORN else WHITE
    rect(x, 286, 316, 420, c, radius=26)
    text(x + 26, 308, 270, 32, hd, size=24, color=fg, font=MONO, bold=True)
    text(x + 26, 360, 270, 330, items, size=27, color=fg, gap=20, lh=1.1)
    if k < 4:
        rect(x + 322, 470, 28, 40, WHITE, shape="chevron")
rect(96, 736, 1000, 250, WHITE, radius=26)
text(130, 758, 940, 36, "Code and control", size=32, bold=True)
text(130, 806, 940, 170, [[{"text": "GitHub repo ", "bold": True}, "holds databricks/ (notebooks), notebooks_ipynb/ and the README."],
                          [{"text": "Python on a laptop ", "bold": True}, "runs the dashboard builder, the held-out test and the PARIS export; the Databricks CLI imports notebooks."]],
     size=26, gap=12, lh=1.1)
rect(1124, 736, 700, 250, CORN, radius=26)
text(1156, 758, 640, 36, "Free Edition limits", size=32, bold=True)
text(1156, 806, 640, 170, "Serverless only, one small SQL warehouse, a daily quota and non-commercial use. So we filter early and partition weather by year.",
     size=26, lh=1.1)
footer("Platform limits: docs.databricks.com/aws/en/getting-started/free-edition-limitations", color=WHITE)
finish()

# ================================================================= 6 medallion
new_slide(PAPER, (96, 150, 1720, 100), "Bronze keeps it raw, silver cleans it, gold answers the question", 58, INK,
          notes="Bronze is the files as published: raw units, NOAA flags kept, weather partitioned by year. Silver turns yields into numbers, keeps only station-years that are at least 90 percent complete, "
                "and links every county-year to its nearest usable station within 30 km. Gold holds the features, the loss label, the trigger scores and the premiums that the dashboard reads. "
                "A quality log table, pipeline_validation, recorded 46 of 46 checks passed on 16 November 2026.")
eyebrow(96, 76, "5 · BRONZE, SILVER, GOLD", BERRY)
title()
layers = [("BRONZE", "Raw, as published", BRONZE, WHITE, "476.1 M", "weather rows loaded",
           ["ghcn_daily · ghcn_stations", "nass_crops_raw"],
           ["Raw units kept: tenths of mm and °C", "NOAA quality flags kept", "Weather partitioned by year"]),
          ("SILVER", "Clean and linked", SILVER, WHITE, "55,388", "county-years, 0 duplicates",
           ["nass_county_yields · us_counties", "station_year_quality · county_year_station"],
           ["Yields cast to numbers; 105 non-numeric dropped", "Station-year kept if ≥ 90% complete: 148,222 of 592,992", "Nearest usable station within 30 km"]),
          ("GOLD", "Ready for decisions", CORN, INK, "13,159", "trigger scores, 0 mismatches",
           ["county_year_weather_features · county_yield_trend", "trigger_eval_county · premium_county"],
           ["Features: season rain, driest 30 days, heat days", "Loss year: yield below 85% of trend", "25 triggers scored; premium = burn cost + 25%"])]
for k, (hd, sub, c, fg, big, bl, tabs, buls) in enumerate(layers):
    x = 96 + k * 588
    rect(x, 270, 548, 580, c, radius=28)
    text(x + 28, 290, 490, 30, hd, size=24, color=fg, font=MONO, bold=True)
    text(x + 28, 326, 490, 46, sub, size=38, color=fg, bold=True)
    text(x + 28, 388, 490, 70, big, size=58, color=fg, bold=True)
    text(x + 28, 458, 490, 28, bl, size=21, color=fg, font=MONO)
    text(x + 28, 502, 490, 80, tabs, size=18, color=fg, font=MONO, lh=1.15, gap=2)
    text(x + 28, 592, 490, 250, [["• " + b] for b in buls], size=23, color=fg, gap=10, lh=1.1)
    if k < 2:
        rect(x + 552, 540, 32, 44, INK, shape="chevron")
rect(96, 876, 1728, 112, WHITE, radius=24)
text(130, 880, 1660, 104, [[{"text": "Quality log: ", "bold": True, "color": CORAL}, "dq_report records null rates and flag shares; pipeline_validation passed 46 of 46 checks on 16 Nov 2026. ",
                           {"text": "The dashboard reads 8 views built on gold.", "bold": True}]], size=26, valign="m", lh=1.12)
footer([["Medallion layers: ", {"text": "Armbrust et al., CIDR 2021", "url": "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"}]])
finish()

# ================================================================= 7 insurer findings
new_slide(PAPER, (96, 150, 1720, 90), "Insurers get a trigger, a price and a no-sell list", 62, INK,
          notes="This is the USA map from the PARIS dashboard insurer view, corn, held-out test. Colour and number give the share of loss years that each state's best weather trigger did not pay: Illinois 18 percent, Nebraska 26, Iowa 30, Indiana 45 and Minnesota 72. "
                "Green is under 30 percent, amber 30 to under 50, magenta 50 or more. Held out means that for each year, the trigger is chosen without that year. The page headline reads: charge 8.5 percent of sum insured, once per season, "
                "and keep 2.9 years of average premium ready for a 2012-type year. Later years can be worse: on 2016 to 2025 the triggers missed 24 to 100 percent of losses.")
eyebrow(96, 76, "6 · FINDINGS FOR THE INSURANCE COMPANY", CORAL)
title()
w, h = figure("p2_ins_map", 104, 270, 600, crop=(0, 0, 1170, 1245), max_h=620, alt="PARIS USA map for corn, held-out test: share of loss years missed by state, Illinois 18, Nebraska 26, Iowa 30, Indiana 45, Minnesota 72 percent")
text(96, 270 + h + 24, 640, 90, "PARIS insurer view, USA map, US corn. Share of loss years each state's best trigger misses when each year is held out (lower is better): green under 30%, amber 30–50%, magenta 50% or more.",
     size=19, color=SKY, lh=1.1)
cards7 = [("TRIGGER", SKY, "Sell Iowa heat-day and Nebraska rain cover: held-out misses of 30% and 26%, against about 76% and 70% for a random trigger."),
          ("PRICE", LEAF, "Median corn premium is 8.5% of sum insured ($62.04 an acre). The trigger pays 25% of sum insured when it fires."),
          ("RESERVE", VIOLET, "In 2012 payouts reached 2.70× that year's premium (2.92× an average year). Size the reserve for a 2012-type year."),
          ("NO-SELL LIST", CORAL, "87 of 470 counties have no usable station within 30 km, and rain cover misses 64% of losses at 20–30 km. Do not sell there.")]
for k, (hd, c, body) in enumerate(cards7):
    y = 270 + k * 178
    rect(780, y, 1044, 162, c, radius=22)
    text(806, y + 14, 990, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(806, y + 46, 994, 112, body, size=28, color=WHITE, lh=1.08)
footer("In-sample miss rates are optimistic: the held-out test is the one to plan on.")
finish()

# ================================================================= 8 farmer findings
new_slide(PAPER, (96, 150, 1720, 90), "Farmers learn what cover costs, when it pays and where it fails", 58, INK,
          notes="This is the PARIS farmer view. The headline says: expect a damaging corn season about once a decade; cover costs about 62 dollars an acre a season and pays a quarter of the sum insured when it fires, but it can miss a real loss. "
                "Out of 100 Indiana seasons about 9 are crop losses, and the trigger pays in about 27, so some payouts arrive in good years and some bad years get nothing. "
                "On the right are three real seasons in Shelby County, Indiana: in 2012 the crop was 39 percent of trend and the cover paid; in 2002 harvest was 89 percent of trend, not a counted loss, yet it paid, which is a false alarm; "
                "in 2010 harvest was also 89 percent of trend, not below the 85 percent line, and it did not pay. Below is one season in money for one acre insured for 730 dollars: pay 62.04, get 183 if the trigger fires and nothing if not. "
                "Prices of 4.50 and 11.00 dollars a bushel are assumptions, so premiums are study results, not quotes.")
eyebrow(96, 76, "7 · FINDINGS FOR THE FARMER", LEAF)
title()
# left: the farmer headline and the two dot grids, cropped from the PARIS farmer view so the text stays readable
wa, ha = figure("dash_farm_term", 104, 270, 880, crop=(0, 0, 1080, 420), alt="PARIS farmer headline: expect a damaging corn season about once a decade; cover costs about 62 dollars an acre a season and pays a quarter of the sum insured when it fires, but it can miss a real loss")
text(104, 270 + ha + 24, 420, 34, [[{"text": "9", "bold": True, "color": BERRY}, " of 100 seasons are crop losses"]], size=22, lh=1.0)
text(560, 270 + ha + 24, 424, 34, [["The trigger pays in about ", {"text": "27", "bold": True, "color": LEAF}, " of 100"]], size=22, lh=1.0, align="r")
wb, hb = figure("dash_farm_term", 104, 270 + ha + 64, 880, crop=(340, 585, 1690, 925), alt="Two grids of 100 dots: 9 of 100 seasons are crop losses; the trigger pays in about 27 of 100")
text(96, 270 + ha + 64 + hb + 22, 900, 70, [[{"text": "PARIS farmer view, Indiana corn. ", "bold": True}, "The trigger pays more often than losses happen: it pays in some good years and misses some bad ones."]],
     size=21, color=INK, lh=1.1)
# right: three real seasons in Shelby County, Indiana, rebuilt natively from the PARIS "Three real seasons" and "One season in money" panels
text(1040, 262, 784, 34, "Shelby County, Indiana, corn: three real seasons", size=24, bold=True)
seasons = [("2012 · HIT", LEAF, "Harvest 62.4 of 162 trend bu/ac (39%). A real loss, and the cover paid."),
           ("2002 · FALSE ALARM", VIOLET, "Harvest 121.9 of 137.5 (89%). Not a counted loss, yet the cover paid."),
           ("2010 · NO PAYMENT", SKY, "Harvest 139.7 of 157.1 (89%). Not below the 85% line, and no payment.")]
for k, (hd, c, body) in enumerate(seasons):
    y = 306 + k * 128
    rect(1040, y, 784, 116, c, radius=20)
    text(1062, y + 10, 740, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(1062, y + 40, 744, 72, body, size=24, color=WHITE, lh=1.08)
rect(1040, 700, 784, 188, WHITE, radius=20, line="C9CFDE")
text(1062, 708, 740, 30, [[{"text": "One acre insured for $730, one season", "bold": True}]], size=22)
for k, (big, lab, c) in enumerate([("$62.04", "you pay", CORN), ("$183", "if the trigger fires", LEAF), ("$0", "if it does not, even if the crop failed", CORAL)]):
    x = 1062 + k * 250
    text(x, 746, 236, 56, big, size=44, color=c, bold=True)
    text(x, 806, 236, 70, lab, size=20, color=INK, lh=1.05)
for k, (big, lab, c) in enumerate([("18–72%", "of loss years missed, by state (held out)", SKY), ("87 of 470", "counties: no usable station nearby", LEAF)]):
    x = 1040 + k * 396
    rect(x, 908, 384, 82, c, radius=18)
    text(x + 16, 908, 150, 82, big, size=32, color=WHITE, bold=True, valign="m")
    text(x + 172, 908, 200, 82, lab, size=19, color=WHITE, valign="m", lh=1.05)
footer("Premiums use assumed prices of $4.50 (corn) and $11.00 (soybeans) a bushel: study results, not quotes.")
finish()

# ================================================================= 9 insights and recommendation
new_slide(INK, (96, 150, 1720, 90), "Pilot Iowa heat-day and Nebraska rain cover for one season", 60, WHITE,
          notes="Insights first: scoring a trigger on the years that built it flatters it, so judge on held-out and later-year tests. On 2016 to 2025, Iowa missed 59 percent of losses against 90 for a random trigger, "
                "and Nebraska 24 against 72. Illinois and Indiana have only 7 and 3 later loss county-years, so we cannot support a sale. The recommendation is a one-season limited pilot, with the limit that the later test rests "
                "on only 17 and 25 loss county-years. A refit on past years only that shows no edge would change our mind.")
eyebrow(96, 76, "8 · INSIGHTS AND RECOMMENDATION", CORN, INK)
title()
rect(96, 270, 780, 440, WHITE, radius=28)
text(128, 290, 720, 64, "Corn, 2016–2025: share of loss county-years missed (%)", size=24, bold=True, lh=1.1)
cd = CategoryChartData()
cd.categories = ["Iowa (10 of 17 missed)", "Nebraska (6 of 25 missed)"]
cd.add_series("Our trigger", [59, 24])
cd.add_series("Random trigger, same pay rate", [90, 72])
gf = cur["s"].shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, 116 * PX, 350 * PX, 740 * PX, 350 * PX, cd)
gf._element.nvGraphicFramePr.cNvPr.set("descr", "Iowa corn triggers miss 59 percent of 2016 to 2025 losses against 90 percent for random; Nebraska 24 against 72")
ch = gf.chart
ch.font.name = HEAD; ch.font.size = Pt(12); ch.font.color.rgb = rgb(INK)
ch.has_title = False
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = 110
ch.category_axis.format.line.color.rgb = rgb(INK)
pl = ch.plots[0]; pl.gap_width = 60; pl.overlap = -5
for ser, c in zip(pl.series, [CORAL, "C9CFDE"]):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(c); ser.invert_if_negative = False
pl.has_data_labels = True; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(14); pl.data_labels.font.bold = True
text(96, 730, 780, 36, "WHAT THE DATA TELLS US", size=20, color=CORN, font=MONO, bold=True)
ins = [(CORAL, "Scoring on the same years flatters a trigger: Indiana corn missed 11% in-sample but 45% held out."),
       (SKY, "Iowa and Nebraska keep their edge in later years, and in Iowa without 2012."),
       (LEAF, "One drought matters: 2012 made 55 of Iowa's 145 corn loss county-years.")]
for k, (c, t) in enumerate(ins):
    y = 774 + k * 76
    rect(96, y + 8, 18, 18, c, shape="oval")
    text(130, y, 746, 72, t, size=22, color=WHITE, lh=1.08)
rect(910, 270, 914, 724, WHITE, radius=28)
text(944, 290, 840, 32, "RECOMMENDATION FOR THE PRODUCT HEAD", size=21, color=CORAL, font=MONO, bold=True)
recs = [("ACTION", CORAL, "Before the 2027 season, offer limited corn cover. Iowa: days above 35 °C, paying in the worst 20% of years. Nebraska: April–September rain, worst 25%, only with a usable station within 20 km.", 200),
        ("DO NOT SELL YET", BERRY, "Weather-only corn cover in Illinois, Indiana or Minnesota.", 100),
        ("SUCCESS METRIC", LEAF, "After each harvest, misses stay below a random trigger's and false alarms stay at or under 25%.", 120),
        ("MAIN LIMIT", SKY, "The later-year test has only 17 (Iowa) and 25 (Nebraska) loss county-years.", 100),
        ("WOULD CHANGE OUR MIND", VIOLET, "A refit on past years only that shows Iowa or Nebraska no better than random: drop that cover.", 120)]
y = 336
for hd, c, body, hh in recs:
    rect(944, y, 12, hh - 10, c, radius=6)
    text(976, y - 2, 820, 26, hd, size=18, color=c, font=MONO, bold=True)
    text(976, y + 26, 820, hh - 30, body, size=25, lh=1.08)
    y += hh + 8
footer("Expected effect: direction only. More loss years paid than a random payout at the same cost.", color=WHITE)
finish()

# ================================================================= 10 learnings
new_slide(PAPER, (96, 150, 1720, 90), "We applied six big data concepts and learned from what broke", 58, INK,
          notes="Left: each big data concept and where it shows up in the repo. Right: what broke and what we learned. Honest gaps: no streaming, no Glue, Redshift or EMR, no unit-test framework, and AWS use stopped at reading the public S3 bucket. "
                "After the project each member re-rated all ten skills: team mean 2.8 of 3. On those self-ratings the top gaps narrowed: big data 6.0 to 0.8, AWS 6.0 to 0.8, test automation 5.6 to 0.4. "
                "They are self-ratings, not tests: AWS and ETL-tool ratings (2.6 each) run ahead of the evidence.")
eyebrow(96, 76, "9 · LEARNINGS AND BIG DATA CONCEPTS", VIOLET)
title()
table(96, 270, [270, 560, 190], [
    ["Concept", "How we used it", "Where"],
    ["Volume and variety", "476.1 M weather rows, 23.9 M crop rows, three file types", "nb 01–03"],
    ["Distributed processing", "PySpark joins and rolling windows over ghcn_daily", "nb 05–09"],
    ["Partitioning, early filters", "Weather partitioned by year; filter first to fit the quota", "nb 01, 03"],
    ["Lakehouse, Delta tables", "Bronze, silver and gold tables in Unity Catalog", "nb 02–13"],
    ["Quality and testing", "46 checks; 99.74% of rows pass NOAA flags", "nb 04, 15"],
    ["Orchestration", "Databricks job nb 06–15: one failure, fixed, rerun passed", "nb 14"],
], 100, INK, WHITE, [WHITE, ICE], size=22, head_h=56)
text(96, 940, 1020, 60, "Not covered: streaming, Glue, Redshift, EMR and a unit-test framework. AWS use stopped at reading the public S3 bucket.", size=20, color=CORAL, lh=1.1)
lc = [("CASTING “(D)” YIELDS FAILED", CORAL, "Serverless runs ANSI mode. Fix: try_cast, then drop."),
      ("SAME-YEAR SCORES FLATTERED US", SKY, "Indiana corn: 11% missed in-sample, 45% held out. Fix: held-out tests."),
      ("FIRST JOB RUN SHOWED WRONG SUMMARIES", VIOLET, "Fix: corrected two notebooks and added the 46-check validation."),
      ("NEXT STEP", LEAF, "Refit triggers and trends on past years only; add unit tests.")]
for k, (hd, c, body) in enumerate(lc):
    y = 270 + k * 180
    rect(1140, y, 684, 166, c, radius=22)
    text(1166, y + 16, 640, 26, hd, size=18, color=WHITE, font=MONO, bold=True)
    text(1166, y + 50, 636, 110, body, size=27, color=WHITE, lh=1.08)
footer("Team after-ratings (0–3): mean 2.8. Top gaps 6.0 / 6.0 / 5.6 → 0.8 / 0.8 / 0.4 (self-rated). Appendix A2.")
finish()

# ================================================================= 11 thank you
new_slide(INK, (96, 300, 1500, 190), "Thank you", 150, WHITE,
          notes="Close with the ask: a one-season Iowa and Nebraska corn pilot. Links: GitHub repo and published Databricks dashboard (needs workspace sign-in).")
photo("iowa_harvest", 0, 0, 1920, 1080, focus=(0.7, 0.7), scrim=[(INK, "l", 0.97, 0.0, 0.9), (INK, "b", 0.9, 0.0, 0.5), (INK, "t", 0.6, 0.0, 0.3)],
      alt="Red combine harvesting corn in Iowa at the end of the day")
eyebrow(96, 200, "10 · QUESTIONS WELCOME", CORN, INK)
title()
text(96, 520, 1300, 120, "The ask: a one-season pilot of Iowa heat-day and Nebraska rain corn cover.", size=40, color=WHITE, bold=True, lh=1.1)
links = [("CODE", [[{"text": "GitHub repo: bigdata-noaa-ghcn", "url": REPO}]], SKY),
         ("DASHBOARD", [[{"text": "Databricks dashboard (sign-in needed)", "url": DASH}]], BERRY),
         ("PARIS PAGE", ["docs/dashboard/insights_dashboard.html, offline"], LEAF)]
for k, (hd, body, c) in enumerate(links):
    x = 96 + k * 464
    rect(x, 700, 440, 150, c, radius=24)
    text(x + 24, 716, 392, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(x + 24, 756, 394, 90, body, size=24, color=WHITE, lh=1.1)
text(96, 900, 1500, 40, "Team 4 · Ashish Kumar Shrivastava · C. Prashanth · Ishwarya Lakshmi V · Reva Pradeep · Shwetha Shyam Mathew", size=22, color=WHITE)
credit("iowa_harvest", 1290, 968, 606, align="r")
footer(None, color=WHITE)
finish()

# ================================================================= A1 client brief
new_slide(PAPER, (730, 150, 1100, 150), "The client brief: Data Engineer I at Amazon", 62, INK,
          notes="Appendix. The posting was copied by hand at Checkpoint 1; the team did not scrape it, apply or contact the employer.")
photo("iowa_fields", 0, 0, 640, 1080, focus=(0.62, 0.5), scrim=(INK, "b", 0.55, 0.0, 0.35), alt="Rows of corn around a farmstead in Iowa")
credit("iowa_fields", 16, 1030, 608)
eyebrow(730, 76, "APPENDIX A1 · THE CLIENT BRIEF", SKY)
title()
rect(730, 330, 1100, 640, SKY, radius=28)
text(766, 362, 1030, 44, "The posting", size=36, color=WHITE, bold=True)
lab = lambda t: {"text": t, "bold": True, "color": CORN}
text(766, 430, 1030, 470, [
    [lab("Level and location  "), "1+ years basic · Bengaluru. No member has held such a role, so that line is not met."],
    [lab("Must-have  "), "SQL, scripting, data modelling and ETL, big data and MPP, AWS data services, test automation"],
    [lab("Nice-to-have  "), "Spark, Hadoop, Hive or EMR; an ETL tool"],
    [lab("Business skills  "), "gather needs from stakeholders; explain complex ideas simply"],
    [lab("Source  "), {"text": "amazon.jobs, job 10582732", "url": POSTING}, ", accessed 27 Oct 2026, copied by hand"],
], size=31, color=WHITE, gap=30)
footer("ABDA Skill-Gap Capstone · T04", x=730, label="A1")
finish()

# ================================================================= A2 skill gap
new_slide(INK, (96, 146, 1180, 140), "Top gaps narrowed: big data, AWS and test automation", 56, WHITE,
          notes="Appendix. Gap score is importance times 3 minus the team average rating. Before-ratings are provisional, from resume evidence at Checkpoint 1. "
                "After the project each member re-rated all ten skills. Big data went from a team average of 0.0 to 2.6 (gap 6.0 to 0.8), AWS from 0.0 to 2.6 (6.0 to 0.8), test automation from 0.2 to 2.8 (5.6 to 0.4); ETL pipelines and modelling reached 3.0. "
                "Overall after-scores: Ashish 2.8, Prashanth 3.0, Shwetha 3.0, Ishwarya 2.6, Reva 2.6; mean 2.8. These are self-ratings: AWS use stopped at reading a public S3 bucket and no ETL tool was used, so those two ratings run ahead of the evidence.")
photo("servers", 1300, 0, 620, 1080, focus=(0.38, 0.5), scrim=(INK, "l", 1.0, 0.0, 0.4), alt="Aisle of server racks with green and blue status lights")
credit("servers", 1318, 986, 584)
eyebrow(96, 76, "APPENDIX A2 · SKILL GAP, BEFORE AND AFTER", CORAL)
title()
for k, (score, nm, sub, c) in enumerate([("6.0", "Big data and MPP", "avg 0.0 → 2.6 · gap now 0.8", CORAL), ("6.0", "AWS data services", "avg 0.0 → 2.6 · gap now 0.8", BERRY), ("5.6", "Test automation", "avg 0.2 → 2.8 · gap now 0.4", VIOLET)]):
    x = 96 + k * 392
    rect(x, 312, 368, 250, c, radius=28)
    text(x + 28, 324, 320, 120, score, size=104, color=WHITE, bold=True)
    text(x + 28, 458, 320, 40, nm, size=30, color=WHITE, bold=True)
    text(x + 28, 508, 320, 30, sub, size=19, color=WHITE, font=MONO)
table(96, 598, [400, 96, 130, 136, 110, 126], [
    ["Skill in the ad", "Type", "Avg before", "Gap before", "After", "Gap after"],
    ["Big data / MPP · top 3", "Must", "0.0", "6.0", "2.6", "0.8"],
    ["AWS data services · top 3", "Must", "0.0", "6.0", "2.6", "0.8"],
    ["Test automation · top 3", "Must", "0.2", "5.6", "2.8", "0.4"],
    ["Building ETL pipelines", "Must", "0.6", "4.8", "3.0", "0.0"],
    ["Data modelling, warehousing", "Must", "0.8", "4.4", "3.0", "0.0"],
    ["All 10 skills and every member's ratings are in the report", "", "", "", "", ""],
], 52, CORN, INK, [WHITE, ICE], size=21)
rect(1110, 598, 440, 364, PAPER, radius=24)
text(1140, 622, 390, 36, "How we scored it", size=30, bold=True)
text(1140, 672, 390, 66, "Gap = Importance × (3 − team avg)", size=23, color=VIOLET, font=MONO, bold=True)
text(1140, 752, 390, 200, ["Importance: must-have 2, nice-to-have 1.", "After, self-rated: Ashish 2.8 · Prashanth 3.0 · Shwetha 3.0 · Ishwarya 2.6 · Reva 2.6. Mean 2.8.", "AWS and ETL-tool ratings run ahead of the evidence."], size=20, gap=12)
footer("ABDA Skill-Gap Capstone · T04", color=WHITE, label="A2")
finish()

# ================================================================= A3 data quality
new_slide(PAPER, (96, 150, 1180, 150), "99.74% of weather rows pass QC; 46 of 46 checks pass", 58, INK,
          notes="Appendix. Source: research-notes.md, queried 30 November 2026 against workspace.default.")
photo("met_station", 1350, 0, 570, 1080, focus=(0.52, 0.5), scrim=(INK, "b", 0.6, 0.0, 0.3), alt="Meteorological station with instrument shelters and a mast on a lawn")
credit("met_station", 1362, 1030, 546)
eyebrow(96, 76, "APPENDIX A3 · DATA QUALITY", LEAF)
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
footer([["Quality dimensions: ", {"text": "Wang & Strong, 1996", "url": "https://doi.org/10.1080/07421222.1996.11518099"}]], label="A3")
finish()

# ================================================================= A4 governance
new_slide(PAPER, (96, 150, 1700, 90), "Public data, no personal records; study use only", 62, INK,
          notes="Appendix. The biggest limit is the thin later-year test: 17 loss county-years in Iowa and 25 in Nebraska, bunched in a few seasons.")
eyebrow(96, 76, "APPENDIX A4 · GOVERNANCE AND LIMITS", BERRY)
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
footer([["Bias: ", {"text": "Mehrabi et al., 2021", "url": "https://doi.org/10.1145/3457607"}, " · Datasheets: ", {"text": "Gebru et al., 2021", "url": "https://doi.org/10.1145/3458723"}]], color=WHITE, label="A4")
credit("flood_corn", 1290, 676, 606, align="r")
finish()

# ================================================================= A5 dashboard tour: Databricks pages 1-2
new_slide(PAPER, (96, 150, 1720, 90), "Databricks dashboard, pages 1–2: where triggers fail", 58, INK,
          notes="Appendix. These are the first two pages of the published Databricks AI/BI dashboard, corn filter, screenshots from 24 November 2026. Their miss rates are in-sample; the held-out tests replace them for decisions.")
eyebrow(96, 76, "APPENDIX A5 · DASHBOARD TOUR (DATABRICKS)", SKY)
title()
w, h = figure("dbx_p12", 104, 270, 1100, alt="Databricks dashboard pages 1 and 2: county miss-rate map, station coverage map, miss rate by station distance, weather similarity against distance")
reads = [("MISS-RATE MAP", CORAL, "Darker counties miss more real losses. Find where a farmer is most likely to go unpaid."),
         ("COVERAGE MAP", SKY, "Light points are counties with a usable station in few years: too thin to price."),
         ("MISS BY DISTANCE", BERRY, "Heat misses stay near 33%; season-rain misses rise from 53% to 64% by 20–30 km."),
         ("SIMILARITY CURVE", LEAF, "Rain correlation falls from 0.91 to 0.80 by 30–40 km; heat stays near 0.89.")]
for k, (hd, c, body) in enumerate(reads):
    y = 270 + k * 178
    rect(1250, y, 574, 162, c, radius=22)
    text(1274, y + 14, 530, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(1274, y + 46, 530, 112, body, size=24, color=WHITE, lh=1.08)
text(96, 270 + h + 30, 1110, 90, "Business impact: rain cover needs a nearby station, so the insurer should limit it to counties the coverage map shows as well served. These miss rates are in-sample.",
     size=22, color=INK, lh=1.12)
footer("Screenshots: Databricks AI/BI dashboard, corn filter, 24 Nov 2026", label="A5")
finish()

# ================================================================= A6 dashboard tour: Databricks pages 3-4
new_slide(PAPER, (96, 150, 1720, 90), "Databricks dashboard, pages 3–4: what cover costs", 58, INK,
          notes="Appendix. Pages 3 and 4 of the Databricks dashboard: premium map and distribution, headline money tiles, and payout against premium by year for a portfolio of one insured acre per county.")
eyebrow(96, 76, "APPENDIX A6 · DASHBOARD TOUR (DATABRICKS)", VIOLET)
title()
w, h = figure("dbx_p34", 104, 270, 1000, alt="Databricks dashboard pages 3 and 4: premium per acre map, premium rate distribution, expected and worst-year payout tiles, payout against premium by year")
reads = [("PREMIUM MAP AND HISTOGRAM", CORAL, "Most counties price at 8–9% of sum insured; the corn median is 8.5% ($62.04 an acre)."),
         ("MONEY TILES", SKY, "Portfolio of one acre per county: expected payout $8,014.53 a year; worst year 2012 at $29.78k."),
         ("PAYOUT VS PREMIUM", LEAF, "Payouts spike in 2002 and 2012 and sit below premium most years after 2013."),
         ("WORST-YEAR LOSS RATIO", VIOLET, "2012 payouts were 2.70× that year's premium: the number that sizes the reserve.")]
for k, (hd, c, body) in enumerate(reads):
    y = 270 + k * 178
    rect(1150, y, 674, 162, c, radius=22)
    text(1174, y + 14, 630, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(1174, y + 46, 630, 112, body, size=24, color=WHITE, lh=1.08)
footer("Pricing at burn cost plus 25% gives a 0.79 long-run loss ratio by construction: it is not evidence of profit.", label="A6")
finish()

# ================================================================= A7 PARIS: season-by-season and worst year
new_slide(PAPER, (96, 150, 1720, 90), "PARIS insurer view: bad years come in bursts", 58, INK,
          notes="Appendix. PARIS insurer view, US corn. Payout beat premium in 8 of 26 seasons. The worst years were 2012 (2.70), 2002 (1.86) and 2011 (1.77). Same 2012 corn season three ways: 2.92 times an average year's premium, "
                "2.70 times that year's own premium, 3.72 times an average expected payout.")
eyebrow(96, 76, "APPENDIX A7 · PARIS INSURER VIEW", BERRY)
title()
w, h = figure("p2_ins_year", 104, 270, 780, alt="PARIS bar chart: corn payout against premium by season 2000 to 2025; payout beat premium in 8 of 26 seasons; 2012 loss ratio 2.70")
w2, h2 = figure("p2_ins_max", 104, 270 + h + 34, 780, alt="PARIS worst year in multiples of average premium: 2012 corn 2.92 times, soybeans 2.81 times, expected payout 0.785 times")
reads = [("8 OF 26 SEASONS", CORAL, "Payout beat the premium collected in 8 of 26 seasons. Magenta bars are those seasons."),
         ("BURSTS", VIOLET, "2011 and 2012 were back to back (1.77, 2.70) and 2002 reached 1.86. Savings from quiet years must cover them."),
         ("2012 THREE WAYS", SKY, "2.92× an average year's premium, 2.70× that year's own premium, 3.72× the average expected payout."),
         ("WHAT TO DO", LEAF, "Size the reserve for a 2012-type year, not for the average one.")]
for k, (hd, c, body) in enumerate(reads):
    y = 270 + k * 178
    rect(1000, y, 824, 162, c, radius=22)
    text(1024, y + 14, 780, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(1024, y + 46, 780, 112, body, size=24, color=WHITE, lh=1.08)
footer("One insured acre per county, corn. Source: PARIS page built from the gold tables.", label="A7")
finish()

# ================================================================= A8 prototype: what changed and how it was tested
new_slide(PAPER, (96, 150, 1720, 90), "The PARIS prototype now explains itself, and we tested that", 56, INK,
          notes="Appendix. The 5 December revision of the PARIS page opens each view with a Start here block in plain words and four steps, then fifteen picture cards, one number each. "
                "Specialist panels such as state rings, the slope chart, the county hexagon map and the reserve runway were deleted, and a USA map and an India map were added. "
                "The embedded county data block is byte-identical before and after, so no number changed. An AI reader playing a Class 10 student, given only screenshots and visible text, scored the earlier page 6 out of 10. "
                "It understood what is sold, what it costs and that a loss can go unpaid, but was unsure how often, and which pay frequency to believe: 1 in 4, 27 percent, 25 percent. These come from different analyses. "
                "The exact trigger level is not shown. This was not tested with real students, phones, screen readers or farmers.")
eyebrow(96, 76, "APPENDIX A8 · PROTOTYPE REVISION AND TEST", BERRY)
title()
w, h = figure("p2_ins_glance", 104, 270, 800, alt="PARIS insurer view At a glance: fifteen picture cards, one number each, including 8.5 percent price, 62.04 dollars an acre, 0.785 loss ratio, 2.92 times in 2012, held-out misses 17.9 to 72.4 percent, 8 of 26 seasons, 230 counties priced, 87 counties with no usable station")
text(96, 270 + h + 24, 830, 64, "PARIS insurer view, At a glance: fifteen cards, one number each, under a Start here block that explains the product in four steps.",
     size=19, color=SKY, lh=1.1)
reads8 = [("WHAT CHANGED", SKY, "Plain-language Start here, 15 picture cards, tap-to-define words, USA and India maps. Specialist panels were deleted."),
          ("NO NUMBER CHANGED", LEAF, "The embedded county data block is byte-identical before and after (SHA-256 checked); headline figures recomputed and matched."),
          ("READER TEST", VIOLET, "An AI reader playing a Class 10 student scored the earlier page 6 of 10: clear on price and unpaid losses, unsure how often."),
          ("LIMIT", CORAL, "Not tested with real students, phones or farmers. The exact trigger level is still not shown on the page.")]
for k, (hd, c, body) in enumerate(reads8):
    y = 270 + k * 178
    rect(1000, y, 824, 162, c, radius=22)
    text(1024, y + 14, 780, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(1024, y + 46, 780, 112, body, size=24, color=WHITE, lh=1.08)
footer("Source: PARIS_Dashboard_Change_Specification, 5 December 2026 (docs/dashboard).", label="A8")
finish()


# ================================================================= A9 model and why (added 7 Dec 2026)
new_slide(PAPER, (96, 150, 1720, 90), "The product is a weather rule, not machine learning", 58, INK,
          notes="Appendix. The model has three layers, none of them machine learning. A: an ordinary least squares trend of yield on year per county and crop; a year below 85 percent of trend is a loss. "
                "B: a trigger that pays when a weather index is in the worst 20 percent of that county's own years, scored as hit, miss or false alarm. C: a premium of payout frequency times 25 percent payout times one plus 25 percent loading; for corn about 27 percent times 0.25 times 1.25 is 8.5 percent. "
                "Why a rule: a policy needs an exact contractible rule, a county has only 20 to 26 yearly yields, the rule can be audited, and it measures basis risk directly. "
                "Rejected: a trigger mixing all indexes (corn miss 46.6 to 51.1 percent), a random trigger, yield cover as the product, and stations beyond 30 km. "
                "Features: season rain, driest 30 days, heat days above 30 and 35 degrees, longest dry spell. Settings are fixed, not tuned: 85 percent loss line, 25 percent payout, 25 percent loading, 30 km.")
eyebrow(96, 76, "APPENDIX A9 · THE MODEL AND WHY", SKY)
title()
left9 = [("A · LOSS LABEL", SKY, "OLS trend per county and crop. A yield under 85% of trend is a loss year. Notebooks 10 and 20."),
         ("B · TRIGGER", LEAF, "Pays when a weather index is in the worst 20% of that county's own years. Scored hit, miss, false alarm."),
         ("C · PRICE", VIOLET, "Premium = pay rate × 25% payout × (1 + 25% loading). Corn: 27% × 0.25 × 1.25 = 8.5%."),
         ("NOT MACHINE LEARNING", INK, "Trend, rule and pricing are classical statistics. Only notebook 23 uses ML, as a challenger.")]
right9 = [("WHY A RULE", CORAL, "A contract needs an exact rule; counties have only 20 to 26 yearly points; basis risk is measured directly."),
          ("REJECTED", BERRY, "Mixed-index trigger (miss 47% to 51%), random trigger, yield cover as the product, stations beyond 30 km."),
          ("FEATURES", SKY, "Season rain, driest 30 days, heat days above 30 and 35 °C, dry spell. Filters: 90% complete, 30 km, 15 years, 40% tie cap."),
          ("SETTINGS", LEAF, "Fixed, not tuned: 85% loss line, 25% payout, 25% loading, 30 km. Git shows no tuning search.")]
for col, items, x in ((0, left9, 96), (1, right9, 996)):
    for k, (hd, c, body) in enumerate(items):
        y = 270 + k * 178
        rect(x, y, 828, 162, c, radius=22)
        text(x + 24, y + 14, 780, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
        text(x + 24, y + 46, 780, 112, body, size=24, color=WHITE, lh=1.08)
footer("Source: notebooks 10, 11, 13; settings read from the code and git history.", label="A9")
finish()

# ================================================================= A10 fit statistics (added 7 Dec 2026)
new_slide(PAPER, (96, 150, 1720, 90), "R² says weather explains about a tenth of loss years", 58, INK,
          notes="Appendix. These R-squared figures are not in any notebook; we calculated them from the county data embedded in the PARIS page, in-sample. "
                "Yield trend: median R-squared 0.42 for corn and 0.50 for soybeans, so time explains about half of the yield variation. "
                "Trigger against loss: squared correlation 0.115 for all corn, 0.17 for Illinois and Indiana, 0.02 for Minnesota, so one index explains about 10 percent of loss years and Minnesota's rain rule is nearly useless. "
                "Station distance: rain correlation squared falls from 0.83 at 0 to 10 km to 0.27 at 185 km, while heat only falls from 0.81 to 0.67. "
                "Price sensitivity: loading of 15, 25 and 40 percent gives 7.8, 8.5 and 9.5 percent. Loading and payout share move price; only pay rate, index and loss line move the miss rate. "
                "Check: our rebuilt Iowa corn counts, 99 hits and 46 misses, match the published 31.7 percent miss rate.")
eyebrow(96, 76, "APPENDIX A10 · FIT STATISTICS", VIOLET)
title()
rows10 = [["Measure", "Result", "What it means"],
          ["Yield trend R²", "Corn 0.42 · Soy 0.50", "Time explains about half of yield variation; weather must explain the rest."],
          ["Trigger vs loss R²", "All corn 0.115 · IL, IN 0.17 · MN 0.02", "One index explains about 10% of loss years; Minnesota's rain rule is nearly useless."],
          ["Rain station r²", "0.83 at 0–10 km → 0.27 at 185 km", "Rain triggers degrade with distance; heat holds up (r² 0.81 → 0.67)."],
          ["Loading and price", "15% → 7.8% · 25% → 8.5% · 40% → 9.5%", "Loading and payout share move price; only pay rate, index and loss line move the miss rate."]]
table(96, 270, [340, 560, 824], rows10, 128, INK, WHITE, [WHITE, ICE], size=24, head_h=72)
rect(96, 880, 1728, 100, BUTTER, radius=20)
text(124, 880, 1672, 100, "Not from a notebook: these R² values are our calculation from the data embedded in the PARIS page, in-sample. Check: rebuilt Iowa corn counts (99 hits, 46 misses) match the published 31.7% miss rate.",
     size=24, color=INK, valign="m", lh=1.08)
footer("Held-out is less kind: Indiana corn misses 45.3% (11% in-sample), Minnesota 72.4%.", label="A10")
finish()

# ================================================================= A11 ML challenger (added 7 Dec 2026)
new_slide(PAPER, (96, 150, 1720, 90), "Six ML models: a modest gain, so the trigger stays", 58, INK,
          notes="Appendix. Notebook 23 ran as a one-time serverless Databricks job on 7 December 2026, run 1076091764521253, and wrote ml_model_comparison and ml_feature_importance. "
                "Six scikit-learn models were fitted on 2000 to 2015 and tested on 2016 to 2025, with settings chosen by cross-validation that holds out whole years. Each model is compared at the percentile trigger's payout volume, about 18 percent of years. "
                "The random forest classifier is best, AUC 0.81 for both crops. It misses 47.1 percent of corn losses against 57.6 for the trigger, and 40.2 percent of soybean losses against 56.3. "
                "Test R-squared is only 0.06 to 0.10. The gain is 10 to 16 points, but the test years hold only 85 corn and 87 soybean loss years, so a miss rate carries about five points of error, and forest results moved up to six points between two runs. "
                "Top inputs were heat days and season rain relative to the county's own history. Ridge alpha 1000 and logistic C 0.01 sat at the edge of their grids: heavy shrinkage. Decision: keep the percentile trigger; a random forest score is future work.")
eyebrow(96, 76, "APPENDIX A11 · MACHINE-LEARNING CHALLENGER", CORAL)
title()
rows11 = [["Model", "Corn missed", "Soy missed", "AUC corn / soy"],
          ["Percentile trigger (now)", "57.6%", "56.3%", "-"],
          ["Random forest classifier", "47.1%", "40.2%", "0.81 / 0.81"],
          ["Gradient boosting regressor", "51.8%", "48.3%", "0.71 / 0.77"],
          ["Ridge regression", "49.4%", "56.3%", "0.71 / 0.76"],
          ["Logistic regression", "56.5%", "50.6%", "0.69 / 0.74"]]
table(96, 270, [470, 200, 200, 270], rows11, 92, INK, WHITE, [WHITE, ICE], size=24, head_h=72)
text(96, 868, 1140, 120, "Missed = loss years missed when each model pays as often as the trigger (about 18% of years). Test years hold only 85 corn and 87 soybean loss years. Databricks job run 1076091764521253.",
     size=21, color=SKY, lh=1.1)
cards11 = [("BEST MODEL", SKY, "Random forest classifier, AUC 0.81. Weather alone gives test R² of only 0.06 to 0.10."),
           ("NOT PROVEN", CORAL, "Gain is 10 to 16 points, but about ±5 points of error, and forests moved up to 6 points between runs."),
           ("DECISION", LEAF, "Keep the percentile trigger: easier to contract and explain, and nearly as good. ML score = future work.")]
for k, (hd, c, body) in enumerate(cards11):
    y = 270 + k * 230
    rect(1290, y, 534, 210, c, radius=22)
    text(1314, y + 16, 490, 26, hd, size=19, color=WHITE, font=MONO, bold=True)
    text(1314, y + 52, 490, 150, body, size=24, color=WHITE, lh=1.08)
footer("Source: notebook 23, tables ml_model_comparison and ml_feature_importance (workspace.default).", label="A11")
finish()

# ================================================================= A9 references
new_slide(PAPER, (96, 150, 1720, 90), "References behind the method and the numbers", 58, INK,
          notes="Appendix. Full APA list is in the final report. Sources and exact queries for every number are in docs/final/research-notes.md.")
eyebrow(96, 76, "APPENDIX A12 · REFERENCES", LEAF)
title()
refs = [("Design science", "Hevner et al., 2004, MIS Quarterly · Peffers et al., 2007, JMIS", "https://doi.org/10.2753/MIS0742-1222240302"),
        ("Lakehouse and medallion", "Armbrust et al., 2021, CIDR", "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"),
        ("Data quality", "Wang & Strong, 1996, JMIS", "https://doi.org/10.1080/07421222.1996.11518099"),
        ("Basis risk in index insurance", "Jensen, Barrett & Mude, 2016, AJAE · Clarke, 2016, AEJ: Micro", "https://doi.org/10.1093/ajae/aaw046"),
        ("Weather data", "Menne et al., 2012, GHCN-Daily · AWS Registry of Open Data", "https://registry.opendata.aws/noaa-ghcn/"),
        ("Bias and fairness", "Mehrabi et al., 2021, ACM Computing Surveys", "https://doi.org/10.1145/3457607"),
        ("Chart guidance", "Kelleher & Wagener, 2011, Environmental Modelling & Software", "https://doi.org/10.1016/j.envsoft.2010.12.006")]
for k, (a, b, u) in enumerate(refs):
    y = 280 + k * 96
    rect(96, y, 1728, 84, WHITE if k % 2 == 0 else ICE, radius=16)
    text(120, y, 420, 84, a, size=24, bold=True, valign="m")
    text(560, y, 1240, 84, [[{"text": b, "url": u}]], size=22, color=SKY, valign="m")
footer("Full reference list in the final report. Every number is traced in docs/final/research-notes.md.", label="A12")
finish()

# ------------------------------------------------------------------ properties, save
cp = prs.core_properties
cp.author = cp.last_modified_by = "Team T04"
cp.title = "T04 Final Presentation: weather-triggered crop cover"
cp.language = "en-GB"
prs.save(OUT)
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB,", len(prs.slides), "slides")
