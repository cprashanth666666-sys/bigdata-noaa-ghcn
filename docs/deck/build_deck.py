"""Checkpoint 4 presentation (Team 4): 13 slides, editable PPTX.

Every number comes from docs/deck/research-notes.md. Photos: docs/deck/photos/credits.json.
Run:  python docs/deck/build_deck.py   -> docs/T04_CP4_Presentation.pptx
"""
import json, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "docs", os.environ.get("DECK_NAME", "T04_CP4_Presentation.pptx"))
P = lambda *a: os.path.join(HERE, *a)
CREDITS = json.load(open(P("photos", "credits.json"), encoding="utf-8"))

# ---------- design system ----------
def rgb(h): return RGBColor.from_string(h.lstrip("#"))
CREAM, INK, MUTED = "#FBF6EC", "#13293D", "#5B6B7C"
CORAL, TEAL, SUN, VIOLET, LEAF = "#E4572E", "#008F8C", "#E9A400", "#6C4AB6", "#3A9B3E"
F_HEAD, F_NUM, F_BODY = "Georgia", "Bahnschrift", "Segoe UI"
W, H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


def box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.1):
    """runs: list of paragraphs; each paragraph is a list of (text, font, size, color, bold, italic)."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        for (t, font, size, color, bold, italic) in para:
            r = p.add_run(); r.text = t
            r.font.name, r.font.size, r.font.bold, r.font.italic = font, Pt(size), bold, italic
            r.font.color.rgb = rgb(color)
    return tb


def R(t, font=F_BODY, size=16, color=INK, bold=False, italic=False):
    return (t, font, size, color, bold, italic)


def picture(slide, path, x, y, w=None, h=None, crop_to=None):
    """crop_to=(w, h): centre-crop the image to that aspect, then fill the box exactly."""
    pic = slide.shapes.add_picture(path, x, y, w, h)
    if crop_to:
        iw, ih = Image.open(path).size
        target = crop_to[0] / crop_to[1]
        src = iw / ih
        if src > target:            # too wide: trim left and right
            c = (1 - target / src) / 2
            pic.crop_left = pic.crop_right = c
        else:                       # too tall: trim top and bottom
            c = (1 - src / target) / 2
            pic.crop_top = pic.crop_bottom = c
    return pic


def framed(slide, path, x, y, w=None, h=None, pad=0.05):
    """Dashboard capture on a dark frame, sized by width (or height) from the true aspect ratio."""
    iw, ih = Image.open(path).size
    if w is not None:
        h = int(w * ih / iw)
    else:
        w = int(h * iw / ih)
    p = Inches(pad)
    b = box(slide, x - p, y - p, w + 2 * p, h + 2 * p, "#0B0F16", shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.adjustments[0] = 0.02
    slide.shapes.add_picture(path, x, y, w, h)
    return h


def caption(slide, x, y, w, head, body, color):
    text(slide, x, y, w, Inches(0.95), [[R(head, F_NUM, 13, color, bold=True)], [R(body, F_BODY, 12, INK)]], spacing=1.05)


def credit(slide, key, x, y, w, color=MUTED):
    c = CREDITS[key]
    who = c["artist"].replace("\n", " ")[:60]
    text(slide, x, y, w, Inches(0.25), [[R(f"Photo: {who}, {c['license']}, Wikimedia Commons", size=8, color=color)]])


def base(n, accent, eyebrow, headline, notes):
    s = prs.slides.add_slide(BLANK)
    box(s, 0, 0, W, H, CREAM)
    box(s, 0, 0, Inches(0.18), H, accent)                                       # colour band
    text(s, Inches(0.6), Inches(0.42), Inches(9), Inches(0.35),
         [[R(eyebrow.upper(), F_NUM, 13, accent, bold=True)]])
    text(s, Inches(0.6), Inches(0.75), Inches(12.1), Inches(1.2),
         [[R(headline, F_HEAD, 30, INK, bold=True)]], spacing=1.0)
    text(s, Inches(0.6), Inches(7.05), Inches(8), Inches(0.3),
         [[R("Team 4  ·  XIME Big Data Capstone  ·  Checkpoint 4, 24 Nov 2026", F_NUM, 10, MUTED)]])
    text(s, Inches(12.2), Inches(7.05), Inches(0.6), Inches(0.3), [[R(f"{n:02d}", F_NUM, 11, accent, bold=True)]],
         align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notes
    return s


def stat(slide, x, y, w, value, label, color, vsize=44, lsize=14):
    text(slide, x, y, w, Inches(0.85), [[R(value, F_NUM, vsize, color, bold=True)]])
    text(slide, x, y + Inches(0.8), w, Inches(0.9), [[R(label, F_BODY, lsize, INK)]], spacing=1.05)


# ---------- 1. Cover ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, W, H, INK)
picture(s, P("photos", "iowa_corn.jpg"), Inches(7.2), 0, Inches(6.133), H, crop_to=(6.133, 7.5))
box(s, Inches(7.2), 0, Inches(0.12), H, SUN)
text(s, Inches(0.7), Inches(0.7), Inches(6.2), Inches(0.4), [[R("CHECKPOINT 4  ·  PIPELINE, DASHBOARD AND MODEL", F_NUM, 14, SUN, bold=True)]])
text(s, Inches(0.7), Inches(1.25), Inches(6.3), Inches(2.6),
     [[R("Weather triggers can protect Corn Belt farmers, ", F_HEAD, 34, "#FFFFFF", bold=True),
       R("if each state gets the right index", F_HEAD, 34, SUN, bold=True, italic=True)]], spacing=1.0)
text(s, Inches(0.7), Inches(3.85), Inches(6.2), Inches(0.9),
     [[R("Parametric crop insurance and basis risk: a Databricks medallion pipeline on 476 million weather readings "
         "and 2.2 million county yields, 2000 to 2025.", F_BODY, 15, "#D8DEE6")]], spacing=1.15)
text(s, Inches(0.7), Inches(4.95), Inches(6.2), Inches(1.0),
     [[R("TEAM NO. 4", F_NUM, 12, CORAL, bold=True)],
      [R("Ashish Kumar Shrivastava  ·  C. Prashanth  ·  Ishwarya Lakshmi V  ·  Reva Pradeep  ·  Shwetha Shyam Mathew",
         F_BODY, 13, "#FFFFFF")]], spacing=1.15)
box(s, Inches(0.7), Inches(6.15), Inches(2.55), Inches(0.8), "#FFFFFF")
picture(s, os.path.join(ROOT, "docs", "report", "xime_logo.png"), Inches(0.78), Inches(6.2), h=Inches(0.7))
text(s, Inches(3.45), Inches(6.3), Inches(3.6), Inches(0.6),
     [[R("Xavier Institute of Management & Entrepreneurship, Bangalore", F_BODY, 11, "#D8DEE6")],
      [R("24 November 2026", F_NUM, 11, SUN)]])
credit(s, "iowa_corn.jpg", Inches(7.45), Inches(7.15), Inches(5.6), color="#FFFFFF")
s.notes_slide.notes_text_frame.text = ("We asked whether a weather trigger can stand in for a farmer's real crop loss. "
    "The answer is yes in some states, if the index is chosen per state. The next nine slides show the data, the pipeline, "
    "the model, three findings, the dashboard, our recommendation and where the team stands.")

# ---------- 2. Problem and model ----------
s = base(2, CORAL, "The problem and the model", "Parametric cover pays on weather, so it can miss a farmer's real loss",
         "A parametric policy pays when a weather index crosses a threshold, with no loss adjuster. That is fast and cheap, "
         "but the payout and the loss can disagree. We score each trigger like a classifier: a miss is a loss year with no "
         "payout, which is basis risk. False alarms are capped at 25% so a trigger cannot win by paying every year.")
gx, gy, cw, ch = Inches(0.9), Inches(2.35), Inches(2.7), Inches(1.85)
text(s, gx + Inches(0.05), gy - Inches(0.45), cw, Inches(0.4), [[R("Farmer had a loss year", F_NUM, 14, INK, bold=True)]], align=PP_ALIGN.CENTER)
text(s, gx + cw + Inches(0.15), gy - Inches(0.45), cw, Inches(0.4), [[R("Normal year", F_NUM, 14, INK, bold=True)]], align=PP_ALIGN.CENTER)
cells = [(0, 0, TEAL, "HIT", "Trigger pays when the crop fails", "#FFFFFF"),
         (1, 0, SUN, "FALSE ALARM", "Pays in a normal year: cost to the insurer", INK),
         (0, 1, CORAL, "MISS = BASIS RISK", "Crop fails, nothing is paid: the farmer is left exposed", "#FFFFFF"),
         (1, 1, "#E4DED2", "QUIET YEAR", "No loss, no payout", INK)]
for c, r_, fill, title, desc, fg in cells:
    x, y = gx + c * (cw + Inches(0.15)), gy + r_ * (ch + Inches(0.15))
    b = box(s, x, y, cw, ch, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE); b.adjustments[0] = 0.06
    text(s, x + Inches(0.2), y + Inches(0.25), cw - Inches(0.4), ch - Inches(0.4),
         [[R(title, F_NUM, 18, fg, bold=True)], [R(desc, F_BODY, 13, fg)]], spacing=1.1)
text(s, Inches(0.25), gy + Inches(0.6), Inches(0.6), Inches(0.5), [[R("Pays", F_NUM, 13, MUTED, bold=True)]])
text(s, Inches(0.25), gy + ch + Inches(0.75), Inches(0.65), Inches(0.5), [[R("No pay", F_NUM, 13, MUTED, bold=True)]])
mx = Inches(7.0)
metrics = [(CORAL, "Miss rate", "misses ÷ loss years. Lower is better; this is the basis risk the farmer carries."),
           (SUN, "False-alarm rate ≤ 25%", "payouts in normal years ÷ normal years. Capped so a trigger cannot win by always paying."),
           (TEAL, "Loss year", "county yield below 85% of its own 2000–2025 trend (USDA NASS)."),
           (VIOLET, "Lift over random", "a trigger paying at random 1 year in 4 or 5 misses ~69–74% of losses.")]
for i, (c, t, d) in enumerate(metrics):
    y = Inches(1.95) + i * Inches(1.18)
    box(s, mx, y, Inches(0.12), Inches(0.95), c)
    text(s, mx + Inches(0.3), y, Inches(5.5), Inches(1.0), [[R(t, F_NUM, 18, c, bold=True)], [R(d, F_BODY, 14, INK)]], spacing=1.05)

# ---------- 3. Data and pipeline ----------
s = base(3, TEAL, "Data and pipeline", "476 million weather readings flow through a tested medallion pipeline",
         "Two public sources: NOAA GHCN-Daily station weather and USDA NASS county yields. Bronze keeps the raw files, "
         "Silver cleans them and links each county to its nearest usable station within 30 km, Gold holds the features, "
         "losses, trigger scores and premiums the dashboard reads. Notebook 15 runs 46 checks across every table; all pass.")
picture(s, P("photos", "station_crop.jpg"), Inches(0.6), Inches(1.95), Inches(3.3), Inches(4.85), crop_to=(3.3, 4.85))
credit(s, "station.jpg", Inches(0.6), Inches(6.82), Inches(3.5))
stats = [("476.1 M", "weather rows (NOAA GHCN-Daily)", TEAL), ("2.2 M", "county yield rows (USDA NASS)", CORAL),
         ("470", "Corn Belt counties: IA, IL, IN, MN, NE", VIOLET), ("26", "growing seasons, 2000–2025", SUN)]
for i, (v, l, c) in enumerate(stats):
    stat(s, Inches(4.3) + i * Inches(2.2), Inches(1.95), Inches(2.1), v, l, c, vsize=36, lsize=12)
steps = [("BRONZE", "Raw GHCN station-days and NASS yields, as downloaded", "#B0703C"),
         ("SILVER", "QC-flag filter, station coverage, nearest station ≤ 30 km", "#6F7D8C"),
         ("GOLD", "Weather features, loss years, trigger scores, premiums", "#C99400"),
         ("DASHBOARD", "Eight SQL views, four published pages", VIOLET)]
sx, sy, sw, sh = Inches(4.3), Inches(3.85), Inches(2.05), Inches(1.75)
for i, (t, d, c) in enumerate(steps):
    x = sx + i * (sw + Inches(0.13))
    b = box(s, x, sy, sw, sh, c, shape=MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
    b.adjustments[0] = 0.18
    text(s, x + Inches(0.32), sy + Inches(0.2), sw - Inches(0.55), sh - Inches(0.3),
         [[R(t, F_NUM, 16, "#FFFFFF", bold=True)], [R(d, F_BODY, 11, "#FFFFFF")]], spacing=1.05)
b = box(s, Inches(4.3), Inches(5.95), Inches(8.6), Inches(0.75), "#E3F2F1", shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(4.55), Inches(6.08), Inches(8.2), Inches(0.5),
     [[R("46 of 46", F_NUM, 20, TEAL, bold=True), R("   validation checks pass across every table (notebook 15, Databricks job)", F_BODY, 14, INK)]],
     anchor=MSO_ANCHOR.MIDDLE)

# ---------- 4. Losses ----------
s = base(4, SUN, "What we insure against", "Corn lost 15%+ in 1 county-year in 11, and two-thirds in 2012",
         "We fit a straight-line trend to each county's yields and flag a loss when the yield is below 85% of trend. "
         "Losses are rare in normal years and cluster in drought years: in 2012, 65% of corn county-years were losses. "
         "That clustering is what makes the insurer's worst year so expensive, as slide 7 shows.")
picture(s, P("photos", "drought_2012.jpg"), Inches(8.3), Inches(1.95), Inches(4.6), Inches(4.85), crop_to=(4.6, 4.85))
credit(s, "drought_2012.jpg", Inches(8.3), Inches(6.82), Inches(4.6))
box(s, Inches(8.3), Inches(6.25), Inches(4.6), Inches(0.55), INK)
text(s, Inches(8.5), Inches(6.25), Inches(4.3), Inches(0.55), [[R("Indiana cornfield in the 2012 drought", F_NUM, 14, "#FFFFFF", bold=True)]], anchor=MSO_ANCHOR.MIDDLE)
big = [("9.1%", "of corn county-years were losses", "977 of 10,768", CORAL),
       ("10.3%", "of soybean county-years were losses", "1,078 of 10,420", TEAL),
       ("65%", "of corn county-years were losses in 2012", "drought year; 42% for soybeans", SUN)]
for i, (v, l, sub, c) in enumerate(big):
    y = Inches(2.0) + i * Inches(1.6)
    text(s, Inches(0.7), y, Inches(2.9), Inches(1.2), [[R(v, F_NUM, 58, c, bold=True)]])
    text(s, Inches(3.65), y + Inches(0.2), Inches(4.3), Inches(1.2),
         [[R(l, F_BODY, 18, INK, bold=True)], [R(sub, F_BODY, 14, MUTED)]], spacing=1.05)
text(s, Inches(0.7), Inches(6.6), Inches(7.4), Inches(0.35),
     [[R("Loss = county yield below 85% of its own linear trend, 2000–2025. Source: USDA NASS via Gold table county_yield_trend.", F_BODY, 10, MUTED, italic=True)]])

# ---------- 5. Finding 1: best trigger ----------
s = base(5, CORAL, "Finding 1  ·  which trigger", "Heat-day triggers beat rainfall in Indiana, Illinois and Iowa",
         "For each state and crop we chose the trigger with the lowest miss rate whose false alarms stay at or under 25%. "
         "Heat-day counts win in the three eastern states; rainfall wins further west. Minnesota is the weak spot: even the best "
         "trigger misses about half of losses. Thresholds were set on the same years they were tested on, so real miss rates will be higher.")
picture(s, P("img", "chart_trigger.png"), Inches(0.5), Inches(1.85), w=Inches(8.4))
cards = [("11%", "Indiana corn: a days-above-35 °C trigger misses about 1 loss in 9", CORAL),
         ("~70%", "what a trigger paying at random would miss", INK),
         ("55%", "Minnesota corn: the best (rainfall) trigger still misses over half", TEAL)]
for i, (v, l, c) in enumerate(cards):
    y = Inches(2.0) + i * Inches(1.55)
    b = box(s, Inches(9.25), y, Inches(3.65), Inches(1.35), "#FFFFFF", line="#E4DED2", shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.adjustments[0] = 0.08
    text(s, Inches(9.45), y + Inches(0.12), Inches(3.3), Inches(1.2), [[R(v, F_NUM, 30, c, bold=True)], [R(l, F_BODY, 13, INK)]], spacing=1.0)
text(s, Inches(0.6), Inches(6.65), Inches(12), Inches(0.35),
     [[R("Best trigger per state = lowest miss rate with false-alarm rate ≤ 25%. In-sample thresholds. Source: Gold table best_trigger_region.", F_BODY, 10, MUTED, italic=True)]])

# ---------- 6. Finding 2: distance ----------
s = base(6, TEAL, "Finding 2  ·  why distance matters", "Rain triggers fail more beyond 20 km; heat triggers hold steady",
         "Rain is local: a storm can soak the station and miss the farm. So rainfall triggers miss more losses when the station "
         "is far away, rising from about half to 64% beyond 20 km. Heat is regional, so heat triggers miss about a third of losses "
         "at any distance. Station-to-station correlation tells the same story.")
picture(s, P("img", "chart_distance.png"), Inches(0.5), Inches(1.85), w=Inches(7.6))
rows = [("0.91 → 0.80", "rainfall correlation between stations, 0–10 km vs 30–40 km apart", TEAL),
        ("0.90 → 0.89", "heat-day correlation over the same distances", CORAL),
        ("87 of 470", "Corn Belt counties never have a usable station within 30 km", VIOLET)]
for i, (v, l, c) in enumerate(rows):
    y = Inches(2.05) + i * Inches(1.5)
    box(s, Inches(8.55), y, Inches(0.12), Inches(1.2), c)
    text(s, Inches(8.85), y, Inches(4.1), Inches(1.3), [[R(v, F_NUM, 28, c, bold=True)], [R(l, F_BODY, 13, INK)]], spacing=1.0)
text(s, Inches(0.6), Inches(6.65), Inches(12), Inches(0.35),
     [[R("Corn, trigger paying 1 year in 5. Sources: Gold tables trigger_eval_dist_band, corr_distance_curve, county_coverage_gaps.", F_BODY, 10, MUTED, italic=True)]])

# ---------- 7. Finding 3: price ----------
s = base(7, VIOLET, "Finding 3  ·  what cover costs", "Fair cover costs about 8.5% of sum insured, but 2012 paid 2.9× average premium",
         "Burn-cost pricing: the average past payout plus a 25% loading. In a typical year the premium covers payouts with room "
         "to spare (loss ratio 0.79), but losses cluster: in 2012 corn payouts were 2.9 times an average year's premium (2.7 times that year's). An insurer needs "
         "reserves or reinsurance for that year, not just the average.")
tiles = [("8.5%", "corn premium rate", "median USD 62 per acre", CORAL),
         ("9.1%", "soybean premium rate", "median USD 49 per acre", TEAL),
         ("0.79", "long-run loss ratio", "payouts ÷ premiums, 26 years", SUN),
         ("2.9×", "2012 corn payout vs average annual premium", "USD 29,779 in one year", VIOLET)]
for i, (v, l, sub, c) in enumerate(tiles):
    x = Inches(0.6) + (i % 2) * Inches(4.15)
    y = Inches(1.95) + (i // 2) * Inches(2.35)
    b = box(s, x, y, Inches(3.95), Inches(2.15), c, shape=MSO_SHAPE.ROUNDED_RECTANGLE); b.adjustments[0] = 0.06
    fg = INK if c == SUN else "#FFFFFF"
    text(s, x + Inches(0.3), y + Inches(0.2), Inches(3.5), Inches(1.9),
         [[R(v, F_NUM, 54, fg, bold=True)], [R(l, F_BODY, 16, fg, bold=True)], [R(sub, F_BODY, 13, fg)]], spacing=1.0)
framed(s, P("dash_hires", "p3_premium_hist.png"), Inches(9.05), Inches(1.95), Inches(3.85))
text(s, Inches(9.05), Inches(4.5), Inches(3.85), Inches(1.9),
     [[R("Assumptions", F_NUM, 14, VIOLET, bold=True)],
      [R("Illustrative prices: corn USD 4.50/bu, soybeans USD 11.00/bu. Sum insured = 85% of trend yield. "
         "Payout = 25% of sum insured when the trigger fires. One insured acre per county.", F_BODY, 12, INK)]], spacing=1.05)
text(s, Inches(0.6), Inches(6.65), Inches(12), Inches(0.35),
     [[R("Sources: Gold tables premium_county and portfolio_summary (notebook 13); dashboard page 3 histogram shown right (counties per 1-point premium band).", F_BODY, 10, MUTED, italic=True)]])

# ---------- 8. Dashboard overview ----------
s = base(8, LEAF, "Dashboard", "Four pages answer the insurer's four questions",
         "The dashboard is published on Databricks AI/BI and generated from code, so it rebuilds from the repository. "
         "Each page answers one question. Every page has a crop filter that defaults to corn; page 1 also filters by state. "
         "The next three slides show each page at full size.")
thumbs = [("p1_miss_map.png", "PAGE 1", CORAL), ("p2_index_bars.png", "PAGE 2", TEAL),
          ("p3_premium_map.png", "PAGE 3", VIOLET), ("p4_combined.png", "PAGE 4", SUN)]
TH = Inches(1.45)
ws = []
for f, _, _ in thumbs:
    iw, ih = Image.open(P("dash_hires", f)).size
    ws.append(int(TH * iw / ih))
gap = (Inches(12.13) - sum(ws)) // 3
x = Inches(0.6)
for (f, lab, c), w in zip(thumbs, ws):
    framed(s, P("dash_hires", f), x, Inches(2.0), h=TH)
    text(s, x, Inches(1.62), Inches(2), Inches(0.3), [[R(lab, F_NUM, 12, c, bold=True)]])
    x += w + gap
qs = [("1", "Where does the trigger fail farmers?", "miss-rate and station-coverage maps", CORAL),
      ("2", "Which trigger works, and why?", "index comparison, distance, correlation", TEAL),
      ("3", "What does cover cost?", "premium map, distribution, table", VIOLET),
      ("4", "How bad can a year get?", "expected and worst-year payout", SUN)]
for i, (n, q, d, c) in enumerate(qs):
    x = Inches(0.6) + i * Inches(3.1)
    b = box(s, x, Inches(3.95), Inches(0.55), Inches(0.55), c, shape=MSO_SHAPE.OVAL)
    text(s, x, Inches(3.95), Inches(0.55), Inches(0.55), [[R(n, F_NUM, 18, "#FFFFFF" if c != SUN else INK, bold=True)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.7), Inches(3.9), Inches(2.3), Inches(1.1), [[R(q, F_BODY, 14, INK, bold=True)], [R(d, F_BODY, 11, MUTED)]], spacing=1.0)
text(s, Inches(0.6), Inches(5.0), Inches(12.1), Inches(1.0),
     [[R("Built to be read by an insurer: ", F_BODY, 14, INK, bold=True),
       R("every page opens with its question, states its assumptions, and warns that thresholds are in-sample and prices illustrative. "
         "All 25 widgets read eight SQL views (notebook 14), so the dashboard and the Gold tables cannot disagree.", F_BODY, 14, INK)]], spacing=1.1)
text(s, Inches(0.6), Inches(6.65), Inches(12), Inches(0.35),
     [[R("Live captures of the published dashboard, 24 Nov 2026, crop filter = corn. Built by databricks/dashboard/build_dashboard.py.", F_BODY, 10, MUTED, italic=True)]])

# ---------- 9. Dashboard page 1 in detail ----------
s = base(9, CORAL, "Dashboard  ·  page 1", "Basis risk is highest in Minnesota; Illinois and Indiana counties are mostly pale",
         "Left map: each point is a county under its state's chosen trigger, coloured by miss rate. Minnesota counties are the darkest, "
         "matching the 55% best-trigger miss rate for Minnesota corn; Indiana and Illinois are mostly pale (11% and 16%). "
         "Right map: share of years each county had a usable station within 30 km. 87 of 470 counties never did.")
CW = Inches(5.95)
framed(s, P("dash_hires", "p1_miss_map.png"), Inches(0.6), Inches(2.15), CW)
framed(s, P("dash_hires", "p1_coverage_map.png"), Inches(6.78), Inches(2.15), CW)
caption(s, Inches(0.6), Inches(5.85), CW, "Where the trigger fails",
        "Each point is a county under its state's chosen trigger. Darker = more loss years with no payout.", CORAL)
caption(s, Inches(6.78), Inches(5.85), CW, "Where there is no station to read",
        "Light points are counties the station network leaves uncovered in most years; 87 of 470 never have a usable station within 30 km.", CORAL)
text(s, Inches(0.6), Inches(6.65), Inches(12), Inches(0.35),
     [[R("Dashboard page 1, corn, all states. Sources: Gold tables best_trigger_region, trigger_eval_county, county_coverage_gaps.", F_BODY, 10, MUTED, italic=True)]])

# ---------- 10. Dashboard page 2 in detail ----------
s = base(10, TEAL, "Dashboard  ·  page 2", "Heat triggers hold steady with distance; rain triggers miss more beyond 20 km",
         "Left: miss rate by distance from the county to its weather station, all five indices, pooled across pay frequencies. Heat-day bars "
         "stay between about 0.33 and 0.36 at every distance; season rainfall rises from about 0.56 to 0.67 at 20-30 km. "
         "Right: station-to-station correlation. Rainfall similarity drops from 0.91 to about 0.52 by 190 km; heat-day similarity stays above 0.80.")
framed(s, P("dash_hires", "p2_distance_bars.png"), Inches(0.6), Inches(2.15), CW)
framed(s, P("dash_hires", "p2_correlation.png"), Inches(6.78), Inches(2.15), CW)
caption(s, Inches(0.6), Inches(5.4), CW, "Miss rate by distance to station",
        "All pay frequencies pooled. Heat-day bars (orange, green) stay near 0.33-0.36; season rainfall climbs to 0.67 at 20-30 km. The 20-30 km band holds few loss years (36 at pay 1 in 5), so read it as a direction.", TEAL)
caption(s, Inches(6.78), Inches(5.4), CW, "Why: weather similarity decays",
        "Rainfall correlation between two stations falls from 0.91 to about 0.52 within 190 km; heat-day correlation stays above 0.80.", TEAL)
text(s, Inches(0.6), Inches(6.65), Inches(12), Inches(0.35),
     [[R("Dashboard page 2, corn. Sources: Gold tables trigger_eval_dist_band and corr_distance_curve. Slide 6 shows the single pay-1-in-5 case.", F_BODY, 10, MUTED, italic=True)]])

# ---------- 11. Dashboard pages 3 and 4 in detail ----------
s = base(11, VIOLET, "Dashboard  ·  pages 3 and 4", "A drought year like 2012 pays out 2.7 times that year's premium",
         "Left: premium per acre by county for corn (burn cost plus 25% loading). Right: yearly payout against premium for all priced counties, "
         "one insured acre each. In 2012 payouts reach USD 29.78 thousand against about USD 11 thousand of premium. Expected annual payout is USD 8,014.53.")
LW = Inches(5.2)
hl = framed(s, P("dash_hires", "p3_premium_map.png"), Inches(0.6), Inches(2.15), LW)
caption(s, Inches(0.6), Inches(2.15) + hl + Inches(0.2), LW, "Page 3: premium per acre, corn",
        "Darker = dearer cover. The median county pays USD 62 per acre; illustrative prices, 25% loading.", VIOLET)
RW = Inches(6.7)
h1 = framed(s, P("dash_hires", "p4_counters.png"), Inches(6.0), Inches(2.15), RW)
h2 = framed(s, P("dash_hires", "p4_payout_chart.png"), Inches(6.0), Inches(2.15) + h1 + Inches(0.2), RW)
caption(s, Inches(6.0), Inches(2.15) + h1 + h2 + Inches(0.4), RW, "Page 4: how bad can a year get",
        "Payouts (blue) spike to USD 29.78k in 2012; premium (orange) stays near USD 11k a year.", VIOLET)
text(s, Inches(0.6), Inches(6.65), Inches(12), Inches(0.35),
     [[R("Dashboard pages 3 and 4, corn. Sources: Gold tables premium_county and portfolio_summary (notebook 13).", F_BODY, 10, MUTED, italic=True)]])

# ---------- 12. Recommendation and India ----------
s = base(12, CORAL, "Recommendation", "Sell heat cover in IL, IN and IA; offer rain cover only near a station",
         "Because heat-day triggers miss about one loss in three or fewer and do not degrade with distance, they are the product "
         "for the eastern Corn Belt. Rainfall cover works in Nebraska but should be sold only where a usable station is within 20 km. "
         "Before a real policy, thresholds must be re-tested on years they were not fitted on. The India pilot shows the method travels, "
         "but there a trigger is a top-up to the government scheme, not a replacement.")
recs = [("1", "Heat-day trigger in Illinois, Indiana and Iowa", "misses 11–32% of corn losses, against ~70% at random", CORAL),
        ("2", "Rainfall cover in Nebraska and Minnesota only within 20 km of a station", "rain triggers miss 64% beyond 20 km", TEAL),
        ("3", "Re-test thresholds out of sample before pricing a real policy", "today's miss rates are in-sample, so optimistic", VIOLET)]
for i, (n, t, d, c) in enumerate(recs):
    y = Inches(2.0) + i * Inches(1.5)
    box(s, Inches(0.6), y, Inches(0.75), Inches(0.75), c, shape=MSO_SHAPE.OVAL)
    text(s, Inches(0.6), y, Inches(0.75), Inches(0.75), [[R(n, F_NUM, 24, "#FFFFFF", bold=True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, Inches(1.55), y - Inches(0.02), Inches(5.6), Inches(1.4), [[R(t, F_BODY, 17, INK, bold=True)], [R(d, F_BODY, 13, MUTED)]], spacing=1.05)
cx, cy, cwid, chei = Inches(7.55), Inches(1.95), Inches(5.35), Inches(4.85)
box(s, cx, cy, cwid, chei, INK, shape=MSO_SHAPE.RECTANGLE)
picture(s, P("photos", "india_rice.jpg"), cx, cy, cwid, Inches(1.85), crop_to=(5.35, 1.85))
text(s, cx + Inches(0.3), cy + Inches(2.0), cwid - Inches(0.6), Inches(0.4), [[R("NEXT MARKET  ·  INDIA PILOT", F_NUM, 13, SUN, bold=True)]])
text(s, cx + Inches(0.3), cy + Inches(2.35), cwid - Inches(0.6), Inches(2.4),
     [[R("57% ", F_NUM, 30, SUN, bold=True), R("of losses missed by the best trigger per state, vs 73% at random", F_BODY, 13, "#FFFFFF")],
      [R("8–9% ", F_NUM, 30, CORAL, bold=True), R("of sum insured to price, vs the farmer's 2% PMFBY cap", F_BODY, 13, "#FFFFFF")],
      [R("735 districts, IMD 0.25° rain grid, 1990–2025. A fast top-up to PMFBY, not a replacement.", F_BODY, 12, "#D8DEE6")]], spacing=1.05)
credit(s, "india_rice.jpg", cx, cy + chei + Inches(0.02), cwid)

# ---------- 13. Team and next steps ----------
s = base(13, SUN, "Team and next steps", "70 of 78 story points are done; two stories close the project",
         "Progress counts a story only when its notebook ran on Databricks and its checks passed. The dashboard closed today. "
         "Two stories remain: the big-data benchmark and the final report with the viva deck. All five members have write access "
         "to the GitHub repository and should commit their own work from now on.")
picture(s, os.path.join(ROOT, "docs", "report", "fig_burndown.png"), Inches(0.5), Inches(1.9), w=Inches(6.6))
team = [("shwetha123920", "Shwetha Shyam Mathew", "17 / 17"), ("IshwaryaLaksh", "Ishwarya Lakshmi V", "18 / 18"),
        ("Reva-Pradeep", "Reva Pradeep", "13 / 13"), ("Ashishshri10", "Ashish Kumar Shrivastava", "11 / 16"),
        ("cprashanth666666-sys", "C. Prashanth", "11 / 14")]
text(s, Inches(7.45), Inches(1.9), Inches(5.4), Inches(0.35), [[R("POINTS DONE BY OWNER  ·  GITHUB", F_NUM, 12, MUTED, bold=True)]])
for i, (gh, name, pts) in enumerate(team):
    y = Inches(2.25) + i * Inches(0.44)
    text(s, Inches(7.45), y, Inches(4.2), Inches(0.4), [[R(name, F_BODY, 13, INK, bold=True), R(f"  @{gh}", F_BODY, 11, MUTED)]])
    text(s, Inches(11.6), y, Inches(1.3), Inches(0.4), [[R(pts, F_NUM, 14, TEAL if pts.split(" / ")[0] == pts.split(" / ")[1] else CORAL, bold=True)]], align=PP_ALIGN.RIGHT)
nxt = [("26 Nov", "7.3 Big-data benchmark: partitioning and broadcast join timings", "IshwaryaLaksh", TEAL),
       ("27 Nov", "7.2 Final report and viva deck, findings and limits", "shwetha123920 with all five", CORAL)]
text(s, Inches(7.45), Inches(4.6), Inches(5.4), Inches(0.35), [[R("NEXT", F_NUM, 12, MUTED, bold=True)]])
for i, (d, t, who, c) in enumerate(nxt):
    y = Inches(4.95) + i * Inches(0.85)
    b = box(s, Inches(7.45), y, Inches(1.2), Inches(0.7), c, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(7.45), y, Inches(1.2), Inches(0.7), [[R(d, F_NUM, 15, "#FFFFFF", bold=True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, Inches(8.8), y, Inches(4.1), Inches(0.8), [[R(t, F_BODY, 13, INK, bold=True)], [R("@" + who, F_BODY, 11, MUTED)]], spacing=1.0)

prs.save(OUT)
print("wrote", OUT, "slides:", len(prs.slides))
