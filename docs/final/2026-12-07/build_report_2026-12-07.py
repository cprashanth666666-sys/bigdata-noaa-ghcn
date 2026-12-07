"""Chapter-style final report for Team 4 (mirrors the 11-slide deck order).

Usage: python build_report_chapters.py
Base: T04_Final_Report_updated.docx (page setup and styles only; body is cleared)
Writes: 2026-12-07/T04_Final_Report_v4.docx (v2 plus section 3.4, Appendix I and the team after-ratings)

Faculty feedback applied: fewer tables (the body keeps one; the rest are in appendices), prose explanation,
no research questions, chapters in the deck's order, dashboards and images inside the chapters, and every figure
followed by what it shows, the inference and the business impact.
All numbers come from research-notes.md, sensitivity_holdout.json, the dashboard screenshots and the earlier report.
"""
import ast, os, re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # docs/final
FIG = os.path.join(HERE, "figs")
BASE = os.path.join(HERE, "T04_Final_Report_updated.docx")
OUT = os.environ.get("REPORT_OUT") or os.path.join(HERE, "2026-12-07", "T04_Final_Report_v4.docx")
FONT = "Times New Roman"

REPO = "https://github.com/cprashanth666666-sys/bigdata-noaa-ghcn"
DASH_URL = "https://dbc-d4bd1829-d2ae.cloud.databricks.com/dashboardsv3/01f1e7efb8d312aa9a04c3e417b618b0/published"
POSTING = "https://amazon.jobs/en/jobs/10582732/data-engineer-i"
BOARD = "https://github.com/users/cprashanth666666-sys/projects/1"

# references come from the earlier build script so the list stays identical
_src = open(os.path.join(HERE, "build_report.py"), encoding="utf-8").read()
REFS = ast.literal_eval("{" + _src.split("REFS = {", 1)[1].split("\n}\ncited", 1)[0] + "\n}")
cited = []

doc = Document(BASE)
body = doc.element.body
for el in list(body.iterchildren()):
    if el.tag != qn("w:sectPr"):
        body.remove(el)

# Figure order is fixed here so prose can refer to any figure by number.
FIG_ORDER = ["workflow", "architecture", "ev_s3", "ev_catalog", "medallion", "ev_valid", "ins_glance", "ins_term", "ins_map", "held_out", "distance",
             "dbx12", "dbx34", "ins_year", "ins_max", "ins_calc", "farm_term", "farm_story", "farm_example", "farm_county", "farm_map", "farm_compare",
             "later", "ev_spark", "ev_job1", "ev_job2"]
FN = {k: i + 1 for i, k in enumerate(FIG_ORDER)}
_fig_seen, _tab = [], [0]


def Fg(k):
    return f"Figure {FN[k]}"


def cite(text):
    def sub(m):
        nums = []
        for k in m.group(1).split(","):
            if k not in REFS:
                raise KeyError(k)
            if k not in cited:
                cited.append(k)
            nums.append(cited.index(k) + 1)
        return "".join(f"[{n}]" for n in sorted(nums))
    return re.sub(r"\{([a-z]+(?:,[a-z]+)*)\}", sub, text)


TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\[\[.+?\]\]|https?://[^\s;|]+[^\s;|.,)])")


def hyperlink(par, url, text, size=None):
    rid = par.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for slot in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(slot), FONT)
    rpr.append(rf)
    c = OxmlElement("w:color"); c.set(qn("w:val"), "1D5A63"); rpr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    if size:
        s = OxmlElement("w:sz"); s.set(qn("w:val"), str(int(size * 2))); rpr.append(s)
    r.append(rpr)
    t = OxmlElement("w:t"); t.text = text; r.append(t); h.append(r)
    par._p.append(h)


def runs(par, text, size=11, bold=False, italic=False):
    for piece in TOKEN.split(cite(text)):
        if not piece:
            continue
        if piece.startswith("http"):
            hyperlink(par, piece, piece, size)
            continue
        b, i, hl = bold, italic, False
        if piece.startswith("**"):
            piece, b = piece[2:-2], True
        elif piece.startswith("[["):
            piece, hl = "[" + piece[2:-2] + "]", True
        elif piece.startswith("*") and len(piece) > 2 and piece.endswith("*"):
            piece, i = piece[1:-1], True
        r = par.add_run(piece)
        r.bold, r.italic = b or None, i or None
        fonts = r._r.get_or_add_rPr().get_or_add_rFonts()
        for slot in ("w:ascii", "w:hAnsi", "w:cs"):
            fonts.set(qn(slot), FONT)
        r.font.size = Pt(size)
        if hl:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return par


def fmt(p, before=0, after=6, line=1.15, align=None, keep=False, indent=None):
    f = p.paragraph_format
    f.space_before, f.space_after, f.line_spacing = Pt(before), Pt(after), line
    if keep:
        f.keep_with_next = True
    if indent is not None:
        f.left_indent = Inches(indent)
    if align is not None:
        p.alignment = align


def para(text, after=6, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, **kw):
    p = doc.add_paragraph()
    runs(p, text, size=size, **kw)
    fmt(p, after=after, align=align)
    return p


def head(text, level):
    p = doc.add_paragraph(style=f"Heading {level}")
    size = {1: 16, 2: 13, 3: 11.5}[level]
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(size); r.font.color.rgb = RGBColor(0, 0, 0)
    fonts = r._r.get_or_add_rPr().get_or_add_rFonts()
    for slot in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(slot), FONT)
    fmt(p, before={1: 18, 2: 12, 3: 8}[level], after=6, line=1.0, keep=True)
    return p


def chapter(text):
    p = head(text, 1)
    if len(doc.paragraphs) > 12:
        p.paragraph_format.page_break_before = True
    return p


def figure(key, filename, width, caption, alt, crop=None):
    """Picture centred, caption below. Figures are numbered by FIG_ORDER."""
    _fig_seen.append(key)
    assert FIG_ORDER[len(_fig_seen) - 1] == key, (key, FIG_ORDER[len(_fig_seen) - 1])
    path = os.path.join(FIG, filename)
    if crop:
        from PIL import Image
        im = Image.open(path).convert("RGB").crop(crop)
        path = os.path.join(FIG, "_crop_" + filename)
        im.save(path)
    p = doc.add_paragraph()
    fmt(p, before=4, after=2, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep=True)
    shape = p.add_run().add_picture(path, width=Inches(width))
    shape._inline.docPr.set("descr", alt)
    c = doc.add_paragraph()
    runs(c, f"**Figure {FN[key]}.** {caption}", size=9.5, italic=False)
    fmt(c, after=6, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)


def reading(shows, inference, impact):
    """The three paragraphs that follow every visualisation."""
    for lead, txt in (("What it shows. ", shows), ("Inference. ", inference), ("Business impact. ", impact)):
        p = doc.add_paragraph()
        runs(p, f"**{lead}**" + txt, size=11)
        fmt(p, after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0.15)
    doc.paragraphs[-1].paragraph_format.space_after = Pt(10)


def cell_text(cell, text, size, bold=False):
    p = cell.paragraphs[0]
    runs(p, text, size=size, bold=bold)
    fmt(p, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)


def table(rows, widths, caption=None, size=8.5, shade=True):
    """Caption above, header shaded light grey; widths in inches (sum <= 7.0 for 0.75 in margins on Letter)."""
    assert sum(widths) <= 7.0 + 1e-6, sum(widths)
    if caption:
        _tab[0] += 1
        c = doc.add_paragraph()
        runs(c, f"**Table {_tab[0]}.** {caption}", size=9.5)
        fmt(c, before=6, after=3, line=1.0, keep=True)
    t = doc.add_table(rows=len(rows), cols=len(widths))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 1440)))
    for i, (row, vals) in enumerate(zip(t.rows, rows)):
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for cell, v, w in zip(row.cells, vals, widths):
            cell.width = Inches(w)
            cell_text(cell, v, size, bold=i == 0)
            if i == 0 and shade:
                shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "E7E7E7")
                cell._tc.get_or_add_tcPr().append(shd)
    spacer = doc.add_paragraph(); fmt(spacer, after=4, line=1.0)
    return t


def field(par, instr, size=11):
    r = par.add_run()
    for kind, val in (("begin", None), (None, instr), ("separate", None), ("t", "Right-click and choose Update field to build the list."), ("end", None)):
        if kind in ("begin", "separate", "end"):
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind); r._r.append(e)
        elif kind == "t":
            t = OxmlElement("w:t"); t.text = val; r._r.append(t)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = val; r._r.append(it)
    r.font.size = Pt(size); r.font.name = FONT


# footer: page number
sec = doc.sections[0]
fp = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
for r in list(fp.runs):
    r._r.getparent().remove(r._r)
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
field(fp, "PAGE", size=9)

# =============================================================== front matter
p = doc.add_paragraph(); runs(p, "Where weather-triggered crop cover can safely be piloted", size=20, bold=True)
fmt(p, after=2, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
p = doc.add_paragraph(); runs(p, "Basis risk and pricing for US Corn Belt corn: a Databricks big data project for an insurer and its farmers", size=13, italic=True)
fmt(p, after=8, line=1.05, align=WD_ALIGN_PARAGRAPH.LEFT)
table([["Field", "Entry"],
       ["Team", "T04 (Team 04), ABDA Skill-Gap Capstone, XIME Bengaluru"],
       ["Members and roles", "Ashish Kumar Shrivastava (BA05010), Governance Guardian and developer; C. Prashanth (BA05015), Project Captain and Scrum Master; Ishwarya Lakshmi V (BA05023), Data Wrangler; Reva Pradeep (BA05047), Analyst; Shwetha Shyam Mathew (BA05054), Storyteller and Product Owner"],
       ["Target posting", "Data Engineer I, Amazon, Bengaluru (Job ID 10582732), accessed 27 October 2026: " + POSTING],
       ["Code and workspace", REPO + " (folders databricks/ and notebooks_ipynb/); Databricks catalog workspace.default"],
       ["AI assistance", "Declared in Appendix G."]], [1.4, 5.6], size=9, shade=True)

head("Abstract", 2)
para("Weather-triggered crop cover pays a farmer when rain or heat crosses an agreed line, without any loss inspection. Its weak point is basis risk: "
     "the farm fails while the weather station reads normal, and nothing is paid. Before each season an insurer's product head must decide which trigger to sell in each state, "
     "at what price, and where not to sell. We built a Databricks Free Edition pipeline that turns 476 million NOAA weather rows and USDA county yields for 470 Corn Belt counties (2000–2025) "
     "into weather triggers, scores each trigger against real yield losses, and prices it. The results are shown in two dashboards, one for the insurer and one for the farmer.")
para("With each year held out, the best corn trigger in each of Illinois, Indiana, Iowa and Nebraska misses 18% to 45% of loss years, against 72% in Minnesota. "
     "On 2016 to 2025, Iowa (59% missed) and Nebraska (24%) still beat a random trigger (90% and 72%), while Illinois and Indiana have too few later losses to support a sale. "
     "We therefore recommend a one-season pilot of heat-day corn cover in Iowa and rainfall cover in Nebraska. The main limit is a thin later-year test: only 17 and 25 loss county-years.")

head("Contents", 2)
p = doc.add_paragraph(); field(p, 'TOC \\o "1-2" \\h \\z \\u'); fmt(p, after=6)

# =============================================================== 1 business problem
chapter("1. The business problem")
head("1.1 Why it matters", 2)
para("A farmer's income rests on a few weeks of weather. In a drought or a heatwave the harvest falls, and the cost lands on the household before any claim is settled. "
     "Traditional crop insurance pays after an adjuster inspects the field, which is slow and costly to run. Parametric, or index, insurance removes the inspection: it pays a fixed share of the sum insured "
     "when a measured weather value, such as days above 35 °C or total season rain, crosses a threshold agreed in advance {barnett}.")
para("The speed has a price. The payout depends on a weather station, not on the farm. If the station records a normal season while the farm suffers, the farmer is not paid. We call that a **miss**. "
     "If the station records a bad season and the farm is fine, the insurer pays for no loss, which we call a **false alarm**. "
     "Together these two errors are basis risk, and the literature names it as a central obstacle to demand for index insurance {clarke,jensen}.")
head("1.2 The decision we support", 2)
para("The person who has to act on this is the insurer's product head. Before each growing season, that person must choose which weather trigger to sell in each Corn Belt state, "
     "set a premium that covers the payouts, and decide where cover should not be sold at all. Today the choice rests on judgement, because nobody has measured, county by county and year by year, "
     "how often each trigger misses a real loss.")
head("1.3 Purpose and who benefits", 2)
para("The purpose of this project is to replace that judgement with evidence. Using 26 years of public weather and crop-yield data, we measure how often each trigger misses, price the cover from the same history, "
     "and recommend where a first pilot is safe. Two groups benefit. The **insurer's product head** gets a trigger to sell, a price and a reserve to hold, and a list of places where cover should not be sold. "
     "The **farmer** gets an honest picture of what the cover costs, how often it pays, and how often it would have missed a real loss, so that nobody buys protection that is unlikely to pay.")
head("1.4 Scope and boundaries", 2)
para("The study covers Iowa, Illinois, Indiana, Minnesota and Nebraska (470 counties), corn and soybeans, 2000 to 2025, and uses a batch bronze, silver and gold PySpark pipeline with burn-cost pricing and a four-page dashboard. "
     "It leaves out streaming, machine-learning models, paid AWS services such as Glue, Redshift and EMR, and real commercial pricing. "
     "Free Edition is the course platform and the team had no budget for more. An exploratory India pilot (notebooks 16 to 22) is described only as a limit, because it does not support the recommendation.")
para("The project is also the team's practical answer to a client brief: Amazon's Data Engineer I posting in Bengaluru, which asks for SQL, data modelling and ETL, big data and AWS skills. "
     "The posting, our skill-gap scoring and the evidence behind it are in Appendices A and B.")

# =============================================================== 2 data
chapter("2. The data")
head("2.1 Three public sources", 2)
para("The pipeline rests on three public sources, summarised in Table 1. The weather comes from NOAA's Global Historical Climatology Network Daily (GHCN-Daily) {menne,ghcn}, which we read directly from the "
     "public AWS S3 bucket noaa-ghcn-pds {registry}. One row is one station, one day and one weather element, such as rainfall (PRCP) or maximum temperature (TMAX). "
     "After loading 2000 to 2025 the table holds 476,111,232 rows from 79,944 station IDs.")
para("The crop yields come from the USDA National Agricultural Statistics Service Quick Stats crops file {nass}. The raw file has 23,948,579 rows; the annual county yields for corn and soybeans, "
     "once non-numeric values are removed, come to 2,219,444 rows. One row is one county, crop and year. These yields let us decide, for every county and year, whether the season was a loss. "
     "The third source is the US Census county gazetteer {census}, which gives each county a centre point. With it we can measure the distance from a county to its nearest weather station.")
table([["Source", "One row is", "Size", "Key fields", "Licence"],
       ["NOAA GHCN-Daily (weather)", "one station, day and element", "476.1 M rows, 2000–2025", "station_id, date, element, value, q_flag", "CC0 1.0"],
       ["USDA NASS Quick Stats (yields)", "one county, crop and year", "23.9 M raw rows; 2.2 M annual yields", "county code, commodity, year, yield value", "US government work"],
       ["US Census gazetteer (counties)", "one county", "3,222 counties", "county code, centre latitude and longitude", "US government work"]],
      [1.55, 1.3, 1.45, 1.8, 0.9], caption="The three sources at a glance", size=8.5)
head("2.2 How the files reach Databricks", 2)
para("Notebooks 01 to 03 download the files into Unity Catalog Volumes (/Volumes/workspace/default/bigdata and agri_yield) and write them as Delta tables. "
     "The Volume is only a landing zone: each raw weather file is deleted after it has been loaded, which kept us inside the Free Edition storage and compute quota. "
     "Notebook 03 extended the weather back from 2019 to 2000 because seven years were too few to judge a trigger.")
head("2.3 What is wrong with the raw data", 2)
para("The raw data is not ready to use. NOAA attaches a quality flag to 1,242,172 weather rows, which fail its own checks. NASS withholds some county yields to protect individual farms and writes them as text such as “(D)”. "
     "Stations also open and close, so a station can be missing for part of a season: only 25.0% of station-years (148,222 of 592,992) have at least 90% of the April to September days we need. "
     "These three facts shape everything downstream, and Chapter 5 shows how each is handled. The datasheet-style description of the sources follows the practice in {gebru}.")
head("2.4 A note on the India pilot", 2)
para("Late in the project we tried the same method in India, using IMD gridded rainfall and temperature and district yields from the Directorate of Economics and Statistics. "
     "That work is exploratory and sits outside the recommendation; it is described under the limitations in Chapter 10.")

# =============================================================== 3 workflow
chapter("3. Our workflow")
para("The workflow is specific to this project: it starts from raw weather and yield files and ends in three answers for the product head. It has six steps, shown in " + Fg("workflow") + ".")
figure("workflow", "r_workflow.png", 6.9, "The project workflow: six steps and the three decisions it answers.",
       "Six workflow steps from ingest to validate and publish, with the three decisions: which trigger, what price, where not to sell")
reading("Six numbered steps with the notebooks that perform them, and under them the three questions the product head actually asks.",
        "The work is a chain in which every step feeds the next: a weak step early, such as linking a county to a far station, would show up as a higher miss rate at the end.",
        "Each decision maps to one step of the chain, so the product head can see where an answer comes from and which step to challenge.")
head("3.1 Steps one and two: ingest, clean and link", 2)
para("Ingest (notebooks 01 to 03) lands the three sources as Delta tables. Cleaning and linking (notebooks 04 to 07) then does three things. It records data quality in a report table. "
     "It keeps only station-years in which at least 90% of the April to September days have both rain and maximum temperature. And it links each county in each year to the nearest such station within 30 km, using the distance between the county centre and the station. "
     "Counties with no usable station within 30 km in a given year are dropped for that year, which is a deliberate choice: we would rather not price a county than price it from a distant station.")
head("3.2 Steps three and four: features, loss label and trigger scoring", 2)
para("For every county and year we compute the weather features that a farmer or an insurer would recognise: total April to September rain, the driest 30-day rain total, the number of July and August days above 30 °C and 35 °C, "
     "and the longest dry spell (days with under 1 mm). The loss label comes from the yield: a county-year is a **loss** when its yield falls below 85% of the county's own linear trend, "
     "which needs at least 15 years of yields.")
para("A trigger is one feature with one threshold. We score five indices at five pay rates, which is 25 candidate triggers. Each county-year is then a **hit** (loss and payout), a **miss** (loss, no payout), "
     "a **false alarm** (payout, no loss) or a quiet season (neither). The basis-risk measure is the miss rate: the share of loss years with no payout. "
     "For each state and crop we pick the trigger with the fewest misses among those with at most 25% false alarms. A random trigger that pays at the same rate misses one minus its pay rate of losses, "
     "and we use that as the baseline every real trigger has to beat.")
head("3.3 Steps five and six: price, validate and publish", 2)
para("The price of a trigger is its burn cost: the average payout over the years we can observe, with a 25% loading on top. A payout is fixed at 25% of the sum insured, and the sum insured is 85% of the county trend yield times a price per bushel. "
     "Those prices, 4.50 US dollars for corn and 11.00 for soybeans, are our assumptions, so premiums are study results and not quotes. "
     "Finally, notebook 14 builds eight views for the dashboard and notebook 15 runs 46 checks on every table. We then added held-out and later-year tests, which Chapters 6 and 8 explain.")


head("3.4 The model, its fit and a machine-learning check", 2)
para("The model behind the product is not machine learning. It is a weather-index rule. An ordinary least squares trend gives each county its normal yield, a year below 85% of that trend is a loss, and a trigger pays when a weather index falls in the worst 20% of that county's own years. "
     "We chose a rule because an insurance policy must say exactly when money is paid, because a county has only 20 to 26 yearly yields, and because hits, misses and false alarms measure basis risk directly. Appendix I gives the features, filters, settings and rejected options.")
para("Two fit statistics show the limit of the approach. We calculated them from the data embedded in the PARIS page; no notebook computes them. The yield trend has a median R-squared of 0.42 for corn and 0.50 for soybeans, "
     "and a trigger explains about 10% of which years are loss years (squared correlation 0.10 to 0.12). Weather alone therefore leaves most of the loss pattern unexplained, which is why basis risk stays high.")
para("To test whether machine learning would do better, notebook 23 fits six models on 2000 to 2015 and tests them on 2016 to 2025. It ran as a Databricks job on 7 December 2026 (run 1076091764521253). "
     "The best model, a random forest classifier, missed 47.1% of corn losses and 40.2% of soybean losses when forced to pay as often as the trigger, against 57.6% and 56.3% for the percentile trigger. "
     "The test years hold only 85 corn and 87 soybean loss years, so we call the gain suggestive and keep the percentile trigger as the product because it is easier to contract and explain.")

# =============================================================== 4 architecture
chapter("4. Architecture and software")
para("Databricks Free Edition is the platform for the whole project. " + Fg("architecture") + " shows how a file travels from a public source to a user.")
figure("architecture", "r_architecture.png", 6.9, "Architecture: from public sources through Databricks to the insurer and the farmer.",
       "Five columns: sources, storage, compute, serve and users, with GitHub and Free Edition limits underneath")
reading("Data flows left to right. The sources are the public S3 bucket, NASS and the Census. They land in Unity Catalog Volumes and Delta tables, are processed by PySpark and SQL notebooks on serverless compute, "
        "and are served through a small SQL warehouse to a four-page AI/BI dashboard. Underneath sit the GitHub repository and the Python scripts that run on a laptop.",
        "Everything the product head sees is produced by code that is stored and versioned, not by hand-edited spreadsheets. The same notebooks that wrote the gold tables also feed the dashboard views.",
        "The insurer can rerun the analysis next season by adding a year of data, and a reviewer can trace any number back to a notebook. The cost is zero, which matters for a pilot that has not yet earned a budget.")
head("4.1 Databricks", 2)
para("Databricks holds the storage, the compute and the serving. Unity Catalog organises the data: raw files sit in Volumes and every table, from bronze to gold, is a Delta table in the catalog workspace.default. "
     "The notebooks are written in PySpark and SQL and run on serverless compute. A Databricks Job runs notebooks 06 to 15 in order, and a SQL warehouse (2X-Small) serves eight views named v_* to the AI/BI dashboard.")
head("4.2 GitHub and local scripts", 2)
para("The notebooks live in a GitHub repository ({repo}) in two forms: source files in databricks/ and notebook exports in notebooks_ipynb/. A few small Python scripts run on a laptop. "
     "One builds and deploys the Databricks dashboard from code, one reruns the held-out tests, and one exports the gold tables into the offline PARIS page. The Databricks command-line tool imports notebooks into the workspace.".replace("{repo}", REPO))
head("4.3 Limits of the free platform", 2)
para("Free Edition is serverless only, with one small SQL warehouse, a daily quota and non-commercial terms {databricks}. These limits changed how we worked: we filtered early, partitioned the weather table by year, "
     "and deleted raw files after loading. They also set the boundary of the project, because Glue, Redshift and EMR, which the job posting names, are paid services.")
figure("ev_s3", "ev_s3_ingest.png", 5.2, "Notebook 01 reads the public AWS S3 bucket into a Unity Catalog Volume (screenshot, 2 December 2026).",
       "Databricks notebook cell reading the noaa-ghcn-pds S3 bucket into a Volume")
reading("The first notebook reads the weather files straight from the public S3 bucket and writes them into a Volume.",
        "This is the only AWS service we used, and only to read public data: our AWS skill stayed at the first rung, with no Glue, Redshift or EMR.",
        "No keys, no cost and no private data are involved, so the ingest step can be rerun by anyone. It also marks honestly where a production version would need real AWS services.")
figure("ev_catalog", "ev_catalog.png", 2.0, "Unity Catalog schema workspace.default and its tables (screenshot, 2 December 2026).",
       "Catalog explorer listing the tables of the workspace.default schema")
reading("The schema holds one Delta table per layer output, from ghcn_daily and nass_crops_raw to the gold tables and the pipeline_validation log.",
        "The catalogue is the data model of the project: names tell a reader which layer a table belongs to and which notebook wrote it.",
        "A new analyst can find the right table without asking the team, which shortens the hand-over time for the insurer.")

# =============================================================== 5 medallion
chapter("5. Bronze, silver and gold layers")
para("The pipeline follows the lakehouse medallion pattern {armbrust}: bronze keeps the data as it arrived, silver cleans and links it, and gold holds the tables that answer the business question. "
     + Fg("medallion") + " shows the layers and the notebooks that build them.")
figure("medallion", "c_pipeline.png", 6.9, "Business decision, data and medallion pipeline (drawn in Figma from notebooks 00–15).",
       "Five panels: raw files, bronze, silver, gold and dashboard, with the quality log underneath")
reading("Five panels from public files to the dashboard, each with the notebooks that build it, and a quality log under the whole chain.",
        "Each layer has one job, so a problem can be placed: a wrong total is either a loading problem (bronze), a linking problem (silver) or a scoring problem (gold).",
        "The product head can ask for a change at the right layer, such as a stricter 90% rule in silver, without redoing the whole analysis.")
head("5.1 Bronze: as published", 2)
para("Bronze holds ghcn_daily and ghcn_stations, plus the raw NASS crops table nass_crops_raw. The weather keeps its raw units (tenths of a millimetre and tenths of a degree Celsius) and its NOAA quality flags, "
     "and it is partitioned by year. Nothing is thrown away here, because a later question may need the original values. The table holds 476.1 million weather rows and 23.9 million crop rows.")
head("5.2 Silver: clean and linked", 2)
para("Silver turns the raw tables into something one can join. Yields are cast to numbers with try_cast, because serverless Databricks runs in ANSI mode and a plain cast fails on a value such as “(D)”; 105 non-numeric yields are dropped. "
     "The table station_year_quality keeps a station-year only if at least 90% of the 183 April to September days have rain and maximum temperature; 148,222 of 592,992 station-years pass. "
     "The table county_year_station then links each county-year to its nearest usable station within 30 km. It holds 55,388 county-years and no duplicates.")
head("5.3 Gold: ready for decisions", 2)
para("Gold holds the tables the dashboard reads: the yearly weather features, the longest dry spell, the county yield trend and loss label, the scores of all 25 triggers (13,159 county-level scores, none with inconsistent counts), "
     "the best trigger per state and crop, and the premium and portfolio tables. Eight views named v_* sit on top of these tables for the dashboard.")
head("5.4 Quality checks", 2)
para("Quality is checked in two places. The table dq_report records null rates and flag shares; pipeline_validation records the result of 46 checks across all modules, and all 46 passed on 16 November 2026. "
     "Against the quality dimensions in {wang}, completeness is the weak spot (444,770 of 592,992 station-years are too patchy and are not used), validity needed filtering (1,242,172 flagged weather rows and 105 non-numeric yields), "
     "and uniqueness and consistency produced no failures. Appendix C lists the full results.")
figure("ev_valid", "ev_validation.png", 5.4, "Notebook 15 output: 46 of 46 pipeline checks passed (screenshot, 2 December 2026).",
       "Notebook output listing pipeline validation checks, all passing")
reading("The final notebook checks row counts and content rules for every module and writes the verdicts to a table; every row reads as passed.",
        "99.74% of weather rows carry no NOAA flag and the derived tables are internally consistent, so the numbers in later chapters are not the product of a broken join or a silent cast failure.",
        "A reader can trust the headline figures enough to act on them. The limit is that these are assertions, not a unit-test framework, so a code change could still break something that the checks do not look at.")

# =============================================================== 6 insurer
chapter("6. Findings for the insurance company")
para("This chapter answers the product head's three questions in turn: which trigger to sell, what to charge and reserve, and where not to sell. We show the findings through the PARIS dashboard (Parametric Agri Risk Insurance System), "
     "an offline page built from the gold tables, and through the published Databricks dashboard. Miss rates are given in two ways: **in-sample**, scored on the years that set the trigger, and **held out**, where each year is scored by a trigger chosen without it. "
     "The held-out rate is the honest one.")
head("6.1 The insurer's view at a glance", 2)
para("The revised PARIS page opens each view with a plain-language block called Start here, which says what is sold, in four steps: pay the price once before the season, the weather is recorded, it is compared with a set level called the trigger, and the cover pays 25% of the sum insured if the level is crossed and nothing if it is not. "
     "Under it sit fifteen picture cards with one number each (" + Fg("ins_glance") + "), and then the headline decision (" + Fg("ins_term") + ").")
figure("ins_glance", "p2_ins_glance.png", 6.4, "PARIS insurer view for US corn: the At a glance cards.",
       "Fifteen cards: price 8.5 percent, 62.04 dollars an acre, loss ratio 0.785, 2012 payout 2.92 times, held-out misses 17.9 to 72.4 percent, later years 24 to 100 percent, 1 in 4 seasons, 25 percent payout, 8 of 26 seasons, 230 counties priced, 87 without a station")
reading("One number per card. Price: 8.5% of the sum insured, which is a median of $62.04 an acre (range $35.54 to $96.18 across 230 priced counties). Paid out per premium dollar: 0.785 over 2000 to 2025. The 2012 payout was 2.92 times an average year's premium. "
        "Held out, the best trigger in each state missed 17.9% (Illinois) to 72.4% (Minnesota) of loss years, and 24% to 100% in 2016 to 2025. The cover pays about one season in four, 25% of the sum insured when it fires; payouts beat premium in 8 of 26 seasons; and 87 counties have no usable weather station.",
        "Price and risk appear side by side before any chart. The same page that says 8.5% also says that a real loss can go unpaid in between a fifth and almost three quarters of cases, depending on state, and that later years can be worse.",
        "The product head can see the whole offer on one screen. The same screen tells a farmer what is being bought and tells a sceptical reader that the product has limits, which makes the price easier to defend.")
figure("ins_term", "p2_ins_term.png", 6.3, "PARIS insurer view: the headline decision, the price build-up and the contract terms.",
       "Headline to charge 8.5 percent of sum insured and keep 2.9 years of premium; numbers 8.5 percent, 62.04 dollars, 0.785, 2.92 times; 80 percent expected payout and 20 percent loading; contract terms")
reading("The headline reads: charge 8.5% of the sum insured for corn cover, once per season, and keep 2.9 years of average premium ready for a 2012-type year; on the held-out test the trigger missed 17.9% to 72.4% of loss years, depending on state. "
        "The bar below splits the price into 80% expected payout and 20% loading. The contract strip gives the terms: one crop season renewed each year, a payout of 25% of the sum insured when the index crosses its threshold, a sum insured of 85% of trend yield times price, and a payout about one season in four.",
        "Because the price adds 25% on top of expected payouts, 80% of each premium dollar is meant to be paid back. The actual figure over 2000 to 2025 was 0.785, close to that design value, so the price tracks the history it was built from.",
        "The 20% loading is the only margin the insurer holds, and it must cover expenses and the cost of capital for a bad year. A real price needs a view on both before this study price is used.")
head("6.2 Which trigger to sell", 2)
para("Notebook 11 picks, for each state, the trigger with the fewest misses among those with at most 25% false alarms. " + Fg("ins_map") + " shows the held-out result on a map of the five states.")
figure("ins_map", "p2_ins_map.png", 6.2, "PARIS insurer view: USA map of the corn miss rate by state, held-out test.",
       "Map of Illinois, Indiana, Iowa, Minnesota and Nebraska coloured by held-out miss rate, with ranked bars and a note on Indiana")
reading("Colour and the printed percentage give the share of loss years that each state's best weather trigger did not pay, on the held-out test: Illinois 18%, Nebraska 26%, Iowa 30%, Indiana 45% and Minnesota 72%. Green is under 30%, amber is 30% to under 50% and magenta is 50% or more. A note under the map warns that on 2016 to 2025 Indiana missed 3 of 3 loss years, and a button opens the other tests.",
        "Where the cover is sold changes how reliable it is: the same product misses fewer than one loss in five in Illinois and more than two in three in Minnesota. Colour is never the only cue, because every state also carries its number and a ranked bar.",
        "One reliability figure for the whole Corn Belt would be wrong in both directions. The map tells the product head which states can carry a launch and which cannot, and the later-years note guards against reading the held-out figure as the worst case.")
para("Scored on the same years that set its thresholds, the choices look better still. " + Fg("held_out") + " compares that in-sample score with the held-out score and with a random trigger.")
figure("held_out", "c_corn.png", 6.6, "Corn: miss rate (share of loss county-years with no payout), 2000–2025. Soybeans are in Appendix E {kelleher}.",
       "Dot plot: in-sample, held-out and random miss rates for five states")
reading("For each state, an open circle gives the in-sample miss rate, a filled circle the held-out rate, and a grey bar the rate of a random trigger that pays as often. "
        "Held out, Illinois misses 18% (16% in-sample), Indiana 45% (11%), Iowa 30% (32%), Nebraska 26% (28%) and Minnesota 72% (55%); random triggers miss 70% to 81%.",
        "Four states clearly beat chance. Indiana's apparently excellent in-sample result was largely an artefact of scoring on the same years, and Minnesota's trigger sits close to a random one (72% against 81%). "
        "Iowa and Nebraska hold up almost unchanged when the year is held out.",
        "Plan on the held-out figure. Selling Indiana on its 11% would promise farmers four times better protection than the data supports, and Minnesota should not be sold on weather alone.")
head("6.3 Where not to sell", 2)
para("A weather trigger is only as good as the station behind it. " + Fg("distance") + " shows how the miss rate changes as the nearest usable station gets farther from the county.")
figure("distance", "c_distance.png", 6.6, "Corn: miss rate by distance to the station, trigger paying in 20% of years (in-sample).",
       "Bars of miss rate by distance band for heat-day and rain triggers")
reading("At 0–10, 10–20 and 20–30 km the corn heat-day trigger misses 33%, 32% and 32% of losses, while the season-rain trigger misses 53%, 51% and 64%. "
        "Rain similarity between stations falls from a correlation of 0.91 to 0.80 by 30 to 40 km, whereas heat stays near 0.89.",
        "Heat is regional, so a station 30 km away still sees much the same heat. Rain is local, so a distant rain gauge says little about the farm. Rain cover therefore needs a close station, and heat cover is more forgiving.",
        "The insurer should sell rain-based cover only where a usable station is close. In 87 of the 470 counties no usable station lies within 30 km in any year, and in 155 counties a usable station exists in fewer than half the years. Those counties go on the no-sell list.")
figure("dbx12", "dbx_p12.png", 6.6, "Databricks dashboard pages 1 and 2 (corn filter, 24 November 2026): county miss rate, station coverage, miss rate by distance and station similarity.",
       "Databricks dashboard: county miss-rate map, coverage map, miss by distance and similarity curve")
reading("The top row maps each county's miss rate (darker is worse) and the share of years in which a usable station lies within 30 km (lighter counties are poorly covered). "
        "The bottom row repeats the distance finding for all five indices, and shows rain correlation between stations falling steadily with distance while heat correlation barely moves.",
        "Miss rates and coverage are not spread evenly: a handful of counties carry most of the pain, and the light-coloured counties on the coverage map are the ones where a farmer is least likely to be paid.",
        "The maps turn the no-sell list into a place-by-place tool. The miss rates on this dashboard are in-sample, so they are used to locate problems, while the held-out figures set the price and the offer.")
head("6.4 What to charge and what to reserve", 2)
para("The price of each trigger is its burn cost plus a 25% loading. For corn the median premium is 8.5% of the sum insured (USD 62.04 an acre) and for soybeans 9.1% (USD 48.95), at our assumed prices of 4.50 and 11.00 US dollars a bushel. "
     "Within corn, the median premium is 7.8% (USD 59.30) in Iowa and 8.5% (USD 59.24) in Nebraska.")
figure("dbx34", "dbx_p34.png", 6.3, "Databricks dashboard pages 3 and 4 (corn filter, 24 November 2026): premium map and distribution, money tiles, payout against premium by year.",
       "Databricks dashboard: premium per acre map, premium distribution, payout tiles and payout versus premium by year")
reading("The premium map and histogram show that most counties price at 8% to 9% of the sum insured. The tiles give the portfolio of one insured acre per county: an expected annual payout of USD 8,014.53, "
        "a worst-year payout of USD 29.78 thousand in 2012, and a worst-year loss ratio of 2.7. The line chart plots payout against premium for each year.",
        "Payouts are small in most years and spike in a few: 2002 and 2012 stand out, and from 2014 onwards payouts sit below the premium collected for most years. The long-run loss ratio of 0.79 follows from pricing at burn cost plus 25%, so it is by construction and not a sign of profit.",
        "Premium alone does not make the product safe. The reserve has to be sized for a bad year, not an average one, and the premium level is a floor that a real price must cover with expenses and capital cost on top.")
figure("ins_year", "p2_ins_year.png", 6.4, "PARIS insurer view: corn payout against premium by season, portfolio of one insured acre per county.",
       "Bar chart of payout by season 2000 to 2025 with premium ticks; 2012 loss ratio 2.70")
reading("Each bar is a season's payout and each tick is that season's premium; magenta bars are seasons in which payout beat premium. Payout beat premium in 8 of 26 seasons, and the worst loss ratios were 2012 (2.70), 2002 (1.86) and 2011 (1.77).",
        "Bad seasons come in bursts: 2011 and 2012 were back to back, 2002 and 2005 to 2007 also ran above premium, and in 2012 alone 65.4% of corn county-years were losses at once.",
        "An insurer cannot rely on one good year to pay for the next bad one. The savings from quiet seasons must be held back and be large enough to carry a run of bad ones.")
figure("ins_max", "p2_ins_max.png", 6.4, "PARIS insurer view: the worst year, in multiples of average premium.",
       "Bars of 2012 corn and soybean payout as multiples of average premium, with USD figures underneath")
reading("The same 2012 corn season is measured three ways: 2.92 times an average year's premium (USD 29,779 against USD 10,210), 2.70 times that year's own premium, and 3.72 times the average expected payout. Soybeans reach 2.81 times an average premium.",
        "Which yardstick to use is a business choice, but all three say the same thing: a 2012-type year pays out close to three years of premium at once.",
        "This is the number that sizes the reserve. The product head should be able to survive a 2012-type year without a second round of funding.")

figure("ins_calc", "p2_ins_calc.png", 4.4, "PARIS insurer view: Size the book, for 10,000 insured acres of corn.",
       "Calculator panel: 10000 acres of corn, premium 620,400 dollars, expected payout 496,320 dollars, 2012-type payout 1,811,568 dollars, capital beyond premium 1,191,168 dollars", crop=(0, 0, 1130, 609))
reading("The calculator scales the published per-acre medians to an insurer's own number of acres. For 10,000 acres of corn it gives a premium of $620,400 a season, an expected payout of $496,320, a 2012-type payout of $1,811,568, and $1,191,168 of capital needed beyond that season's premium.",
        "The 2012 figure is the premium times the 2012 multiple of 2.92, so a book of this size needs about two times its yearly premium on top of what it collects in the bad year. The page itself notes that medians do not add exactly, so the figures are a sizing guide and not a forecast.",
        "This turns the reserve rule into money the product head can take to a finance committee or a reinsurer: the question becomes whether $1.2 million of capital for 10,000 acres is available, not whether the product is attractive on average.")

# =============================================================== 7 farmer
chapter("7. Findings for the farmer")
para("The same data tells the farmer a different story. A farmer does not need a portfolio loss ratio; the questions are what the cover costs, how often it pays, and how often it would have failed to pay when the crop did. "
     "The Farmer tab of the PARIS page answers these in plain words, with each term defined where it appears.")
head("7.1 What it costs and how often it pays", 2)
figure("farm_term", "p2_farm_term.png", 6.0, "PARIS farmer view, Indiana corn: cost, payout rule and how often the cover pays.",
       "Farmer view headline and two grids of 100 dots: 9 loss seasons and 27 payout seasons per 100")
reading("The headline reads: expect a damaging corn season about once a decade; cover costs about USD 62.04 an acre a season and pays a quarter of the sum insured when it fires, but it can miss a real loss. "
        "For Indiana the cover did not pay in 45.3% of loss years on the held-out test, and in 2016 to 2025 it missed 3 of 3 loss years. "
        "Two grids of 100 seasons show that about 9 are crop losses while the trigger pays in about 27.",
        "The trigger pays more often than losses happen, so some payouts arrive in good years and some bad years get nothing. These are two separate counts, not the same seasons. 2012 was the worst year, when 65.4% of county-years were losses.",
        "A farmer can see that the cover is a partial protection with a real chance of a miss, and can decide whether it fits alongside other cover. Honest framing also protects the insurer from complaints after a missed loss.")
head("7.2 Three real seasons and one season in money", 2)
para("A rate such as 27% is hard to feel. The farmer view therefore picks one county, Shelby in Indiana, and shows three real seasons, then follows one acre through a season in dollars. A loss year here means a harvest below 85% of the county's normal trend.")
figure("farm_story", "p2_farm_story.png", 6.4, "PARIS farmer view: three real seasons in Shelby County, Indiana, corn.",
       "Three cards: 2012 harvest 62.4 against trend 162 and paid; 2002 harvest 121.9 against 137.5 and paid; 2010 harvest 139.7 against 157.1 and did not pay")
reading("In 2012 the harvest was 62.4 bushels an acre against a trend of 162, or 39% of trend: a real loss, and the cover paid. In 2002 the harvest was 121.9 against 137.5 (89%), not a counted loss, yet the cover paid, which is a false alarm. In 2010 the harvest was 139.7 against 157.1, also 89% of trend, not below the 85% line, and the cover did not pay. "
        "The note below says Shelby missed 0 of 2 loss years in these 26 seasons.",
        "The same 89% harvest produced a payment in 2002 and none in 2010, because the trigger follows the weather and not the yield. The cover pays on heat, and heat does not line up with every shortfall.",
        "A farmer learns that a harvest 11% under trend may get nothing, and that a payment does not prove a loss. The insurer gets a plain way to explain why two similar seasons were treated differently before a dispute arises.")
figure("farm_example", "p2_farm_example.png", 6.4, "PARIS farmer view: one season in money for one acre of corn insured for USD 730.",
       "Three bars: you pay 62.04 dollars, trigger fires you get 183 dollars, trigger does not fire you get 0 dollars even if your crop failed")
reading("For one acre of corn insured for $730 (backed out of the median premium, so a derived figure), the farmer pays $62.04 once, receives $183 if the trigger fires, and receives $0 if it does not fire, even if the crop failed. "
        "The calculator on the same page extends this to ten seasons: the farmer pays about $621 and can expect about $496 back, with the trigger firing in about 27% of seasons.",
        "The payout is a fixed amount, not worked out from how much crop was lost. Over many seasons the farmer pays more than is expected back, because the price carries the 25% loading, and no US subsidy is modelled.",
        "For a farmer the value of the cover lies in cash arriving at a bad moment, not in a profit over time. Saying this plainly is what keeps the product honest, and it tells the insurer that sales must rest on cash-flow protection and not on expected return.")
head("7.3 Look up your own county", 2)
figure("farm_county", "p2_farm_county.png", 6.5, "PARIS county lookup for Shelby, Indiana, corn: yield by year, loss years and trigger payments.",
       "Search box and a county card with a line chart of yield, loss years and payout rings, and a hit, miss and false alarm grid")
reading("For Shelby, Indiana, a usable station lies within 30 km in all 26 seasons (median distance 0.5 km). The trigger, days above 35 °C set to pay about one season in four, costs 8.4% of the sum insured (USD 62.38 an acre) and paid in 27% of seasons. "
        "The loss years were 2011 and 2012 and the trigger paid in both: 2 hits, 0 misses, 5 false alarms and 19 quiet seasons. A note says that county results are in-sample and that there is no held-out figure for a single county.",
        "Shelby is a good case: the trigger caught both real losses, and the five false alarms are the price of that protection. Other counties did miss losses, which is why the lookup exists.",
        "The lookup lets a farmer test the cover against their own history before buying. The insurer, in turn, can use it to explain why a given county was or was not offered cover.")
head("7.4 Where the cover misses more", 2)
figure("farm_map", "p2_farm_map.png", 6.3, "PARIS farmer view: map of corn miss rate by state on the held-out test.",
       "Map of five Corn Belt states coloured by held-out corn miss rate with ranked bars")
reading("Each state carries its held-out miss rate and a colour: green below 30%, amber from 30% to under 50%, magenta from 50%. Illinois (18%) and Nebraska (26%) are green, Iowa (30%) and Indiana (45%) amber, and Minnesota (72%) magenta. "
        "The side panel shows the selected state's rank and the plain-language reading: in Indiana the cover did not pay in 45.3% of loss years.",
        "Where a farmer lives matters as much as what is bought. Minnesota farmers on this trigger would miss roughly seven losses in ten.",
        "A farmer in a magenta state is better served by a yield-based policy, which pays on the farm's own yield, than by weather cover alone. Farmers in the 87 counties with no usable station should ask for a closer station or a yield-based policy.")

head("7.5 How it compares with a yield policy", 2)
figure("farm_compare", "p2_farm_compare.png", 6.4, "PARIS farmer view: weather cover and yield cover are different, with questions to ask before buying.",
       "Table comparing weather cover and yield cover on what is measured, when it pays, how much and the weak spot, and five questions to ask before buying")
reading("The table sets the weather cover against a yield cover on four rows: what is measured (weather at a station or grid against harvest yield), when it pays, how much (a fixed 25% of the sum insured against an amount that depends on the size of the shortfall), and the weak spot (it can miss a real loss against yield having to be measured first). Five questions follow, such as which station is used, how far it is, what level triggers payment, and how many past loss years it missed.",
        "The two covers fail in different ways: weather cover is quick and cheap to run but can miss, yield cover follows the loss but needs the yield measured first. The questions turn the study's own findings, station distance and past misses, into things a farmer can ask a seller.",
        "A farmer in a state where the held-out miss rate is high can use the table to see why a yield-based policy may fit better. The page marks the table as general description and the questions as judgement, not results from the project data, so a team member should confirm the wording before it is relied on.")

# =============================================================== 8 insights
chapter("8. Insights and recommendation")
head("8.1 What the data tells us", 2)
para("**Scoring a trigger on the years that built it flatters it.** Indiana corn missed 11% of losses in-sample but 45% when each year was held out, and Minnesota's trigger moved from 55% to 72%. "
     "The held-out and later-year tests, not the in-sample score, are the ones to plan on.")
para("**Iowa and Nebraska keep an edge in later years.** We set thresholds on 2000 to 2015 and tested them on 2016 to 2025, as " + Fg("later") + " shows. Iowa corn missed 10 of 17 losses (59%) against 90% for a random trigger, "
     "and Nebraska missed 6 of 25 (24%) against 72%. Without the drought year 2012, in-sample misses were 51% in Iowa and 35% in Nebraska, so the result does not rest on one season.")
figure("later", "r_later_years.png", 6.0, "Corn, 2016–2025: share of loss county-years missed by the trigger set on 2000–2015, against a random trigger.",
       "Dot plot of later-year miss rates for five states against random triggers")
reading("Each row is a state. The dot is the share of 2016 to 2025 loss county-years the trigger missed, with the number of losses beside the state name, and the grey bar is a random trigger paying at the same rate.",
        "Iowa, Minnesota and Nebraska beat chance; Nebraska by a wide margin. Illinois (6 of 7 missed) and Indiana (3 of 3) have too few losses in those years to show anything, and their dots sit at or near the random bars. Minnesota, near chance in the held-out test, is not a sale.",
        "Only Iowa and Nebraska pass both tests, so only they go forward. The sample is small, with 17 and 25 loss county-years, which is why the recommendation is a limited pilot and not a launch.")
para("**One drought carries much of the loss history.** The year 2012 accounts for 52 of Illinois's 140 and 55 of Iowa's 145 corn loss county-years. "
     "**Rain cover weakens with distance**, as Chapter 6 showed, and pricing at burn cost gives corn premiums of about 8% to 9% of the sum insured.")
head("8.2 Recommendation to the product head", 2)
para("Because the data shows that Iowa's heat-day trigger and Nebraska's rainfall trigger, set on 2000 to 2015, miss 59% and 24% of 2016 to 2025 corn losses against 90% and 72% for random triggers, "
     "we recommend a limited one-season pilot of those two corn covers, with the limit that the test rests on only 17 and 25 loss county-years.")
para("**Action.** Before the 2027 season, offer limited corn cover. In Iowa, pay when days above 35 °C put the season in the worst 20% of years. In Nebraska, pay on April to September rain in the worst 25% of years, "
     "and only where a usable station lies within 20 km. Offer both only where the county's past pay rate is at most 40%. Make no new weather-only corn sales in Illinois, Indiana or Minnesota yet.")
para("**Expected effect.** Direction only: more loss years paid than a random payout at the same cost. A miss rate of 24% to 59% still leaves many farmers unpaid, and buyers must be told. "
     "Indicative median corn premiums are 7.8% of the sum insured (USD 59.30 an acre) in Iowa and 8.5% (USD 59.24) in Nebraska.")
para("**How to measure success.** After each harvest, add the season to trigger_eval_county. Success means a miss rate below that of a random trigger with the same pay rate and false alarms of at most 25%. "
     "One season will not settle the question, so judge on accumulated loss county-years.")
para("**What would change our mind.** A rerun that fits the trigger and the trend on past years only, in which Iowa or Nebraska does no better than random, means that cover should be dropped. "
     "Illinois or Indiana beating random on a much larger loss sample would justify reconsidering them.")

# =============================================================== 9 learnings
chapter("9. Learnings and big data concepts")
head("9.1 Big data concepts we applied", 2)
para("**Volume and variety.** The weather table has 476.1 million rows and the crops file 23.9 million, from three different formats: station-day readings, county-year survey estimates and a gazetteer. Handling them together needed a distributed engine rather than a spreadsheet.")
para("**Distributed processing.** PySpark did the heavy joins and rolling windows over ghcn_daily, including the distance join between counties and stations and the rolling 30-day rain window (notebooks 05 to 09). " + Fg("ev_spark") + " shows one such step.")
figure("ev_spark", "ev_pyspark.png", 5.4, "Notebook 08: broadcast join and rolling window over ghcn_daily (screenshot, 2 December 2026).",
       "Databricks notebook code with a broadcast join and a rolling window over the weather table")
reading("A small table of county-station links is broadcast to every worker and joined to the large weather table, then a window function computes rolling rain totals.",
        "Broadcasting the small side avoids shuffling 476 million rows, which is what makes the job fit inside a free daily quota.",
        "The insurer can add years of weather without the run time growing out of reach, which keeps the yearly refresh of the pricing cheap.")
para("**Partitioning and early filtering.** Weather is partitioned by year and every notebook filters to the April to September season and the needed elements first. This was the answer to the Free Edition quota.")
para("**Lakehouse and Delta tables.** Bronze, silver and gold are Delta tables in Unity Catalog, so each layer is a durable, queryable table and not a temporary file (Chapter 5).")
para("**Data quality and testing.** 46 checks, a quality log and the NOAA flags give the pipeline a measurable standard. The checks are assertions inside a notebook; we did not build a unit-test framework.")
para("**Orchestration.** A Databricks Job ran notebooks 06 to 15 in order. The first run, on 16 November, failed at notebook 14; after the fix a rerun of notebooks 07 to 09, 11 and 13 to 15 succeeded " + f"({Fg('ev_job1')} and {Fg('ev_job2')}).")
figure("ev_job1", "ev_job_first.png", 6.5, "Job run 39815730124059: first run of notebooks 06–15; notebook 14 failed (screenshot, 2 December 2026).",
       "Databricks job run showing tasks nb06 to nb15, with nb14 failed")
reading("The job graph lists each notebook as a task; ten tasks ran and one, notebook 14 (dashboard views), failed.",
        "A job run shows a failure immediately and points to the task, which a manual run of notebooks one by one might have hidden for days.",
        "For the insurer, a scheduled job with a visible failure is the difference between a refresh that works every season and a spreadsheet that is quietly out of date.")
figure("ev_job2", "ev_job_rerun.png", 6.5, "Job run 995256526456964: the rerun after the fix; all tasks succeeded (screenshot, 2 December 2026).",
       "Databricks job rerun with all tasks succeeded")
reading("After the fix, the rerun of notebooks 07 to 09, 11 and 13 to 15 passed on every task.",
        "The failure was found, fixed and proved fixed through the same tool. We have not shown one clean run of notebooks 00 to 15 from an empty workspace, so full reproducibility is not yet demonstrated.",
        "A next step before any real use is a clean-state rerun by someone outside the team, which also tests the README.")
head("9.2 What broke and what we learned", 2)
para("The most useful lesson was that a rule scored on the years that built it can mislead: Indiana corn showed an 11% miss rate in-sample and 45% held out. Reflecting on what broke turns practice into skill {kolb}. "
     "Four episodes stand out. On 3 November, casting yields failed on values such as “(D)” because serverless Databricks runs in ANSI mode; try_cast and dropping nulls fixed it. "
     "On 5 November we found seven weather years too few to score triggers and added 2000 to 2018. On 16 November, some county triggers paid in almost every year because many county-years had tied zero heat-day counts, so we dropped triggers paying in more than 40% of years; "
     "the same day the first job run exposed two wrong summaries, which we fixed before adding the validation notebook. On 30 November we saw that our headline miss rates were optimistic and re-tested with held-out and later-year scoring. Appendix F has the full log.")
head("9.3 Skills: what we can and cannot claim", 2)
para("The largest provisional gaps before the build were big data and MPP systems (6.0), AWS data services (6.0) and test automation (5.6). After the project each member re-rated all ten skills, giving overall scores from 2.6 to 3.0 out of 3 (mean 2.8). "
     "On those self-ratings the top three gaps narrowed to 0.8 (big data, team average 2.6), 0.8 (AWS, 2.6) and 0.4 (test automation, 2.8), and five skills reached 3.0. By the work done, big data had the most practice, because every layer ran in PySpark. "
     "AWS use stopped at reading a public S3 bucket and testing stopped at assertions, so two of the top three gaps were only partly worked on, and the self-ratings for AWS and for ETL tools (2.6 each) run ahead of the evidence. No ETL tool, Glue, Redshift or EMR was used, and the posting's team ingests real-time streams, which this batch project does not. "
     "Appendix B has the gap matrix and every member's ratings.")

# =============================================================== 10 governance and conclusion
chapter("10. Governance, limitations and conclusion")
head("10.1 Governance", 2)
para("The data is public, holds no personal records and fits a study of trigger design, not commercial pricing. GHCN-Daily is released under CC0 1.0 with NOAA attribution requested; NASS and Census are US government works, credited in the references. "
     "No personal data is used. NASS withholds some county yields as “(D)” to protect individual operations, and we drop them and never infer them. India's Digital Personal Data Protection Act 2023 governs digital personal data, which this project does not process {dpdp}. "
     "Bias is the sharper issue: counties without a usable station drop out (87 of 470 in every year), so selling only near stations could leave remote farmers with no cover {mehrabi}. "
     "Free Edition use is within its terms for a course project, and premiums are study results, not quotes. The job posting was copied by hand at Checkpoint 1, with no scraping, application or contact.")
head("10.2 Limitations and threats to validity", 2)
para("The limit that most weakens the recommendation is the thin later-year test: 17 loss county-years in Iowa and 25 in Nebraska, bunched in a few seasons {shadish}. "
     "The trigger type was chosen on all years, and the yield trend that defines a loss was also fitted on all years, so a rerun on past years only could differ. "
     "One drought can drive a large share of the hits, as 2012 did. County yields mix irrigated and rain-fed farms, one station stands for a whole county, and a yield below 85% of trend is only a proxy for farm loss. "
     "Prices are illustrative.")
para("The prototype has its own limits. The revised PARIS page was read by an AI model playing a Class 10 student, given only screenshots and visible text. It scored the earlier page 6 out of 10: price, cost and the fact that a loss can go unpaid were clear, but how often was not, and it was unsure which pay frequency to believe, because 1 in 4, 27% and 25% come from different analyses. "
     "The page also does not show the exact trigger level, and no real students, phones, screen readers or farmers have tested it. Appendix H lists what the revision changed.")
para("External validity is not shown. In the exploratory India pilot, the best trigger in each state still missed 57% of district losses (73% for a random trigger), set against a scheme that caps the farmer's Kharif premium at 2% {pib}. "
     "Reproducibility is partly shown: the held-out script reproduced all ten in-sample rows of best_trigger_region, and the corn 2016 to 2025 counts and the fixed-trigger leave-one-year-out rates were recomputed in Databricks SQL and matched, "
     "but no classmate has rerun the notebooks from a clean workspace, and NASS refreshes its bulk file, so a new download can differ. With more time we would choose triggers and fit trends on past years only and weight several stations.")
head("10.3 Conclusion", 2)
para("An insurer can sell weather-triggered corn cover without knowing how often it fails, and a farmer can buy it without knowing the same. Our pipeline measured that for 470 counties over 26 years. "
     "The measurement supports a limited one-season pilot of heat-day cover in Iowa and rainfall cover near stations in Nebraska, and it argues against a wider launch: Illinois and Indiana have too few later losses to support a sale, and Minnesota's trigger is close to chance. "
     "For the team, it was a practical, working answer to a Data Engineer I brief, with honest gaps in AWS depth and automated testing, where self-ratings run ahead of the evidence.")

# =============================================================== references
chapter("References")
for i, k in enumerate(cited, 1):
    p = doc.add_paragraph()
    runs(p, f"[{i}] " + REFS[k], size=10)
    fmt(p, after=3, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, indent=0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)

# =============================================================== appendices
chapter("Appendices")
table([["Appendix", "Contents"],
       ["A", "The client brief: job posting"], ["B", "Skill-gap matrix, individual ratings and overall scores"], ["C", "Data quality results"],
       ["D", "Pipeline layers and data dictionary"], ["E", "Held-out and later-year results, all ten state-crops"], ["F", "Learning log"],
       ["G", "Contributions and AI-assistance declaration"], ["H", "Dashboards, job runs and how to rerun"],
       ["I", "Model methodology, fit statistics and machine-learning comparison"]], [1.0, 6.0], caption="Appendix index")

head("Appendix A. The client brief: job posting", 2)
para("Data Engineer I, Amazon, Data Insights, Metrics and Reporting team, Bengaluru; Job ID 10582732. Source: " + POSTING + " , accessed 27 October 2026. "
     "The full text, as copied by hand, is the appendix of the team's Checkpoint 1 report (Amazon_DataEngineerI_CP1_Gap_Report.docx): [[add the team-folder link]]. The posting is entry level and mixes technical and business skills, as job-ad studies find {debortoli,gardiner}. "
     "It asks for at least one year of data engineering experience, which no member has held.")
table([["Item", "Entry"],
       ["Must-have skills", "SQL or another query language; Python or another scripting language; data modelling, warehousing and ETL pipelines; big data and MPP systems; AWS data services; unit and integration test automation. Gate: 1+ years of data engineering experience."],
       ["Nice-to-have skills", "Hadoop, Hive, Spark or EMR; an ETL tool such as Informatica, ODI, SSIS, BODI or DataStage"],
       ["Business-facing skills", "Gathering data requirements with business stakeholders; explaining complex ideas to non-technical customers"]], [1.6, 5.4], caption="Skills named in the posting")

head("Appendix B. Skill-gap matrix", 2)
para("Each member rated their skill from 0 (never heard of it) to 3 (can do it alone) before the build; importance is 2 for a must-have and 1 for a nice-to-have. **Gap score = importance × (3 − team average rating).** "
     "An after-rating of 3 required a notebook cell, table or dashboard page the member could open and explain. The before-ratings were drawn from each member's resume evidence at Checkpoint 1 (27 October) and are provisional. "
     "After the project each member re-rated every skill on the same scale; Table 6 shows the after-ratings, and the After column of Table 4 is their team average.")
table([["Skill in the ad", "Must / Nice", "Avg before", "Gap before", "After", "Work available as evidence"],
       ["Big data and MPP systems", "Must", "0.0", "6.0", "2.6", "PySpark over 476 M rows; distance joins, rolling windows (nb 05–09; Figure " + str(FN["ev_spark"]) + ")"],
       ["AWS data services", "Must", "0.0", "6.0", "2.6", "Public S3 reads only (nb 01, 03; Figure " + str(FN["ev_s3"]) + "); no Redshift or Glue"],
       ["Test automation", "Must", "0.2", "5.6", "2.8", "Assertions; 46 checks in nb 15 (Figure " + str(FN["ev_valid"]) + "); no unit-test framework"],
       ["Building ETL pipelines", "Must", "0.6", "4.8", "3.0", "Bronze to gold build; nb 06–15 run as a job"],
       ["Data modelling and warehousing", "Must", "0.8", "4.4", "3.0", "Delta tables, gold tables, eight views (nb 14; Figure " + str(FN["ev_catalog"]) + ")"],
       ["Python (scripting)", "Must", "1.4", "3.2", "3.0", "PySpark notebooks; dashboard builder script"],
       ["Hadoop, Hive, Spark or EMR", "Nice", "0.0", "3.0", "2.4", "Spark through PySpark; no Hadoop, Hive or EMR"],
       ["An ETL tool", "Nice", "0.0", "3.0", "2.6", "Not covered"],
       ["SQL", "Must", "1.8", "2.4", "3.0", "View definitions (nb 14); SQL warehouse re-checks"],
       ["Requirements, explaining to users", "Must", "2.4", "1.2", "3.0", "Dashboards and this report; no external stakeholder interviewed"]],
      [1.7, 0.6, 0.6, 0.6, 0.45, 3.05], caption="Gap matrix before and after (before: five members; provisional)", size=8)
table([["Skill", "A", "P", "S", "I", "R"],
       ["Big data and MPP", "0", "0", "0", "0", "0"], ["AWS data services", "0", "0", "0", "0", "0"], ["Test automation", "0", "1", "0", "0", "0"],
       ["ETL pipelines", "1", "0", "1", "1", "0"], ["Modelling and warehousing", "1", "1", "1", "1", "0"], ["Python", "2", "2", "0", "2", "1"],
       ["Hadoop, Hive, Spark, EMR", "0", "0", "0", "0", "0"], ["ETL tool", "0", "0", "0", "0", "0"], ["SQL", "2", "1", "2", "2", "2"], ["Stakeholders and explaining", "2", "2", "2", "3", "3"]],
      [3.0, 0.8, 0.8, 0.8, 0.8, 0.8], caption="Individual before-ratings (A = Ashish, P = Prashanth, S = Shwetha, I = Ishwarya, R = Reva)", size=8.5)
table([["Skill", "A", "P", "S", "I", "R", "Avg"],
       ["Big data and MPP", "2", "3", "3", "2", "3", "2.6"], ["AWS data services", "3", "3", "3", "2", "2", "2.6"], ["Test automation", "3", "3", "3", "3", "2", "2.8"],
       ["ETL pipelines", "3", "3", "3", "3", "3", "3.0"], ["Modelling and warehousing", "3", "3", "3", "3", "3", "3.0"], ["Python", "3", "3", "3", "3", "3", "3.0"],
       ["Hadoop, Hive, Spark, EMR", "2", "3", "3", "2", "2", "2.4"], ["ETL tool", "3", "3", "3", "2", "2", "2.6"], ["SQL", "3", "3", "3", "3", "3", "3.0"], ["Stakeholders and explaining", "3", "3", "3", "3", "3", "3.0"],
       ["**Overall after-score**", "**2.8**", "**3.0**", "**3.0**", "**2.6**", "**2.6**", "**2.8**"]],
      [2.8, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7], caption="Individual after-project ratings, reported by the team (all ten skills have equal weight)", size=8.5)
table([["Member", "Ashish", "Prashanth", "Shwetha", "Ishwarya", "Reva", "Team mean"],
       ["Overall after-score (0–3)", "2.8", "3.0", "3.0", "2.6", "2.6", "2.8"]], [1.9, 0.85, 0.9, 0.85, 0.85, 0.75, 0.9],
      caption="Overall after-project scores, one per member (mean of the ten ratings in Table 6)", size=8.5)
para("Each overall score is the mean of that member's ten after-ratings, and the team mean is 2.8. Gap after = importance × (3 − after average): big data 0.8, AWS 0.8, test automation 0.4, Hadoop/Hive/Spark/EMR 0.6, ETL tool 0.4, and 0 for the other five skills. These are self-ratings, not tests. Two run ahead of the evidence in Table 4: AWS data services (2.6), where use stopped at reading a public S3 bucket, and ETL tool (2.6), where no tool was used.", size=10)

head("Appendix C. Data quality results", 2)
table([["Check", "Rule", "Rows in", "Rows out or failing", "Action"],
       ["Completeness", "Weather value present; station-year has ≥ 90% of season days", "476,111,232 weather rows; 592,992 station-years", "0 null; 444,770 station-years below 90%", "Only 148,222 station-years used"],
       ["Validity", "NOAA q_flag blank; yield is numeric", "476,111,232 weather rows; 2,219,444 yield rows", "1,242,172 flagged; 105 non-numeric", "Filtered out, not set to zero"],
       ["Uniqueness", "One station per county-year", "55,388 county-years", "0 duplicates", "None"],
       ["Consistency", "Hit, miss and false-alarm counts add up; yield county has a map centre", "13,159 trigger scores; 2019–2025 yield counties", "0 mismatches; 99.73% matched", "Unmatched counties not scored"],
       ["Timeliness", "Weather covers 2000–2025", "476,111,232 weather rows", "Years 2000–2025 present", "Extended back from 2019"]],
      [0.95, 1.75, 1.55, 1.5, 1.25], caption="Data quality results (dimensions after {wang})", size=8)

head("Appendix D. Pipeline layers and data dictionary", 2)
table([["Layer", "Tables", "What happens", "Notebook"],
       ["Bronze", "ghcn_daily, ghcn_stations, nass_crops_raw", "Files loaded as published, raw units, NOAA flags kept; weather partitioned by year", "01–03"],
       ["Silver", "nass_county_yields, us_counties, station_year_quality, county_station_links, county_year_station", "Yields cast to numbers; station-year used if ≥ 90% of 183 April–September days; nearest usable station within 30 km", "02, 05–07"],
       ["Quality log", "dq_report, pipeline_validation", "Null rates, flag shares, coverage; table and content checks across modules 01–14", "04, 15"],
       ["Gold", "county_year_weather_features, county_year_dry_spell, county_yield_trend, trigger_eval_county, trigger_eval_dist_band, best_trigger_region, premium_county, portfolio_summary", "Features and loss label; 5 indices × 5 pay rates scored; burn-cost premium with 25% loading", "08–13"],
       ["Dashboard, job", "Eight v_* views; AI/BI dashboard", "Four pages built from code; notebooks run as Databricks jobs", "14"]],
      [0.9, 2.3, 3.2, 0.6], caption="Pipeline layers", size=8)
table([["Table.column", "Meaning", "Cleaning rule"],
       ["ghcn_daily.station_id, date, element, value, q_flag", "Station code, day, PRCP/TMAX/TMIN, tenths of mm or °C, NOAA quality flag", "US stations; April–September; only blank flags kept; value divided by 10 in gold"],
       ["nass_county_yields.county_fips, yield_value", "State plus county code; annual survey yield", "try_cast; non-numeric dropped; rows without county code dropped"],
       ["us_counties.latitude, longitude", "County centre point", "Used for station distance"],
       ["county_year_station.distance_km", "Distance to the usable station used", "At most 30 km"],
       ["county_year_weather_features", "April–September rain; driest 30-day rain; July–August days above 30 and 35 °C", "One station per county-year; 30-day window needs ≥ 27 days"],
       ["county_year_dry_spell.longest_dry_spell_days", "Longest run of days under 1 mm", "At most 183"],
       ["county_yield_trend.trend_yield, is_loss", "Linear trend; loss if yield < 85% of it", "At least 15 yield years"],
       ["trigger_county_year.trig", "Trigger paid in that county-year", "At least 12 matched years; pay rate ≤ 40%"],
       ["premium_county.premium_rate", "Average payout share × 1.25", "Payout is 25% of the sum insured"]],
      [2.4, 2.5, 2.1], caption="Columns used", size=8)

head("Appendix E. Held-out and later-year results", 2)
table([["State, crop", "Trigger (pay rate)", "In-sample miss (loss n)", "Held out: miss / false alarm (n)", "Random miss", "Without 2012 (n)", "2016–25 missed", "Random"],
       ["Illinois, corn", "days > 30 °C (25%)", "16% (140)", "18% / 22% (117)", "73%", "24% (88)", "6 of 7 (86%)", "92%"],
       ["Indiana, corn", "days > 35 °C (25%)", "11% (46)", "45% / 20% (53)", "77%", "18% (28)", "3 of 3 (100%)", "95%"],
       ["Iowa, corn", "days > 35 °C (20%)", "32% (145)", "30% / 20% (119)", "76%", "51% (90)", "10 of 17 (59%)", "90%"],
       ["Minnesota, corn", "driest 30 days (25%)", "55% (73)", "72% / 19% (29)", "81%", "55% (73)", "10 of 17 (59%)", "77%"],
       ["Nebraska, corn", "season rain (25%)", "28% (98)", "26% / 24% (92)", "70%", "35% (78)", "6 of 25 (24%)", "72%"],
       ["Illinois, soybeans", "days > 35 °C (25%)", "24% (141)", "30% / 24% (118)", "71%", "32% (107)", "9 of 9 (100%)", "92%"],
       ["Indiana, soybeans", "days > 35 °C (25%)", "17% (53)", "23% / 18% (31)", "78%", "23% (39)", "2 of 2 (100%)", "96%"],
       ["Iowa, soybeans", "days > 35 °C (25%)", "23% (150)", "33% / 23% (150)", "73%", "28% (124)", "7 of 14 (50%)", "87%"],
       ["Minnesota, soybeans", "driest 30 days (25%)", "50% (115)", "48% / 24% (109)", "73%", "51% (114)", "3 of 15 (20%)", "74%"],
       ["Nebraska, soybeans", "season rain (25%)", "35% (92)", "30% / 23% (84)", "72%", "44% (73)", "8 of 28 (29%)", "70%"]],
      [1.05, 1.1, 0.85, 1.0, 0.55, 0.8, 0.95, 0.7], caption="Held-out and later-year results, all ten state-crops", size=7.5)
para("Held out means that for each year, the trigger and the county thresholds are chosen without it. The 2016–25 columns use the full-data trigger with thresholds from 2000–2015. Both drop county triggers that paid in more than 40% of the years used to set them, "
     "so they score fewer losses than the in-sample columns. In both, the yield trend uses all years. Miss means a loss county-year with no payout. Source: county_year_weather_features, county_year_dry_spell, county_yield_trend; script and JSON output in docs/final/.", size=9.5)

head("Appendix F. Learning log", 2)
table([["Date", "What broke", "Root cause", "How we fixed it", "Skill built"],
       ["3 Nov", "Casting yields failed on values such as “(D)”", "Serverless runs ANSI mode, so a plain cast errors", "try_cast, then drop nulls (nb 02)", "ETL, data types"],
       ["5 Nov", "Seven weather years were too few to score triggers", "First load covered 2019–2025 only", "Added 2000–2018, deleting each raw file after load (nb 03)", "Big data loading"],
       ["16 Nov", "Some county triggers paid in almost every year", "Many tied zero heat-day counts", "Dropped county triggers paying in more than 40% of years (nb 11)", "Analytical checking"],
       ["16 Nov", "First job run showed two wrong summaries", "Re-aggregation in nb 11; defunct counties counted in nb 07", "Fixed both; added validation nb 15 (46 checks)", "Testing"],
       ["30 Nov", "Headline miss rates were optimistic", "In-sample scoring; 40% limit first left out", "Re-tested (Iowa later years 50% → 59%); narrowed", "Validation design"]],
      [0.55, 1.65, 1.6, 2.0, 1.2], caption="Learning log", size=8)
para("Two further constraints shaped the work: notebooks 06 to 08 stayed uncommitted for several days before the first job run, and the Free Edition daily quota made us filter early and partition by year. "
     "Next steps: rerun notebooks 10 and 11 on past years only, add unit tests, practise Glue and Redshift, and run the benchmark.", size=10)

head("Appendix G. Contributions and AI-assistance declaration", 2)
table([["Member", "Role", "Main contributions (notebooks, tables, sections)", "Ran full pipeline on own account"],
       ["Ashish Kumar Shrivastava, BA05010", "Governance Guardian and developer", "Stories 6.1, 6.2, 7.1, 7.2: pricing (nb 13), dashboard, report, deck", "Yes, 25 Nov"],
       ["C. Prashanth, BA05015", "Project Captain, Scrum Master", "Stories 1.1–1.4, 7.3 (benchmark open): nb 01–04", "Yes, 25 Nov"],
       ["Ishwarya Lakshmi V, BA05023", "Data Wrangler", "Stories 5.1–5.4: triggers, basis risk, distance (nb 11–12)", "Yes, 25 Nov"],
       ["Reva Pradeep, BA05047", "Analyst", "Stories 3.1–3.3: weather features (nb 08–09)", "Yes, 25 Nov"],
       ["Shwetha Shyam Mathew, BA05054", "Storyteller, Product Owner", "Stories 2.1–2.3, 4.1–4.2: nb 05–07, 10", "Yes, 25 Nov"]],
      [1.7, 1.4, 2.8, 1.1], caption="Individual contributions (tracker story ownership; all commits come from one GitHub account)", size=8)
para("**AI-assistance declaration.** Claude (Anthropic) helped with notebook code and checks, built the PARIS dashboard, re-queried the gold tables, ran the held-out tests, ran the machine-learning comparison (notebook 23) as a Databricks job, wrote the methodology note, captured the evidence screenshots, revised the recommendation, "
     "and drafted this report, the slides and the Figma work. Firecrawl checked sources and found open-licence photos. The team confirms that every member can explain every line.", size=10)

head("Appendix H. Dashboards, job runs and how to rerun", 2)
para("**Published Databricks dashboard** (sign-in needed): " + DASH_URL + " . It reads only the notebook 14 views. Its miss rates are in-sample, so the held-out findings in Chapters 6 and 8 replace them for decisions. Pages 1 and 2 are in " + Fg("dbx12") + " and pages 3 and 4 in " + Fg("dbx34") + ".", size=10)
para("**PARIS page.** docs/dashboard/insights_dashboard.html in the repository is a single offline page with insurer and farmer views for the US Corn Belt and the India pilot. Its export script, export_paris_data.py, checks itself against the published figures. "
     "Photos on the page are AI-generated illustrations, not project data.", size=10)
para("**Prototype revision, 5 December 2026.** The page was rewritten to explain itself: a Start here block with four steps, fifteen picture cards per view, tap-to-define words, a USA map and an India map, and new panels for three real seasons, one season in money and who pays the premium. "
     "Specialist panels were deleted rather than hidden: the state rings, the three-test slope chart, the county hexagon map, the station-distance chart and the reserve runway. The embedded county data block is byte-identical before and after (checked by SHA-256), "
     "and the loss ratios, the 2012 multiples and the count of over-premium seasons were recomputed from the yearly rows and matched. Two consequences for this report: the station-distance finding (Figure " + str(FN["distance"]) + ") now rests on the project figure and the Databricks dashboard, not on the PARIS page, and the weather-against-yield table in Figure " + str(FN["farm_compare"]) + " is general description, not a project result. "
     "Source: docs/dashboard/PARIS_Dashboard_Change_Specification.docx.", size=10)
para("**Job runs.** 39815730124059 (16 November, notebooks 06–15; notebook 14 failed), 995256526456964 (16 November, notebooks 07–09, 11 and 13–15; succeeded) and 629608201030392 (India pilot, notebooks 19–22; succeeded). "
     "Notebooks: " + REPO + "/tree/main/databricks and " + REPO + "/tree/main/notebooks_ipynb . Team board: " + BOARD + " .", size=10)
para("**To rerun.** Clone " + REPO + " into a Databricks Git folder. On serverless compute, run notebooks 00 to 15 in databricks/ in numeric order (01 to 03 download the public files), then run python databricks/dashboard/build_dashboard.py --deploy. "
     "Notebook 15 must report 46 of 46 checks. Then run python docs/final/sensitivity_holdout.py for the held-out results. A classmate rerun from the README has not yet been tested.", size=10)


head("Appendix I. Model methodology, fit statistics and machine-learning comparison", 2)
para("This appendix answers five questions about the model: which model was used and why, how features were selected, how data flows, what the fit statistics say, and how the settings were set. "
     "It also states plainly what is and is not machine learning. The original notebooks 01 to 22 contain no machine-learning model, no R-squared and no tuning log, so statistics marked 'derived' are our own calculations from the data embedded in the PARIS page and are in-sample.")
head("I.1 Model used and why", 3)
table([["Layer", "What it does", "Notebooks"],
       ["A. Loss label", "Ordinary least squares trend of yield on year per county and crop; a loss is a yield below 85% of trend.", "10, 20"],
       ["B. Trigger", "Pays when a weather index is among the worst 20% of that county's own years; scored as hit, miss or false alarm.", "11, 21"],
       ["C. Pricing", "Premium rate = payout frequency x 25% payout x (1 + 25% loading). Corn check: about 27% x 0.25 x 1.25 = 8.5%, the dashboard's median rate.", "13, 22"]],
      [1.2, 4.9, 0.9], caption="The three layers of the model")
para("**Why this model.** A policy needs an exact, contractible rule, and a percentile trigger is one sentence. Each county has only 20 to 26 yearly yields, which rules out complex per-county models. The rule can be audited by farmers, insurers and regulators, "
     "and it runs on 476 million weather rows with joins and aggregates alone.")
para("**What was tried and rejected.** (1) Other weather indexes: only the best index per state is kept, heat days in Illinois, Indiana and Iowa and rain in Minnesota and Nebraska; in India season rain was best and late onset barely beat random. "
     "(2) One trigger mixing all indexes: corn miss rates of 46.6% to 51.1%, worse than the best single index (Illinois 15.7%, Indiana 10.9%). (3) A random trigger, used only as a control. "
     "(4) Yield cover (PMFBY style) as the product: the trigger is cheaper only for soybean and pays 25% to 42% of the shortfall, so it is a top-up, not a replacement. "
     "(5) Stations beyond 30 km, because rain accuracy decays; this drops 87 of 470 Corn Belt counties.")
head("I.2 Feature selection", 3)
para("The features are season rain (April to September), the driest 30 days, July and August days above 30 degrees C and above 35 degrees C, and the longest dry spell. The India pilot adds June to July and August to September rain, late onset, the heaviest three-day rain and days above 38 degrees C.")
table([["Step", "Filter", "Logic"],
       ["1", "Quality: no NOAA flag; a station-year needs at least 90% of days", "Only 25.0% of station-years pass"],
       ["2", "Distance: usable station within 30 km", "Rain correlation falls beyond this"],
       ["3", "History: at least 15 yield years for the trend, 12 matched years for a trigger", "Avoid fitting noise"],
       ["4", "Tie cap: drop triggers that pay in more than 40% of years", "Heat counts are often 0, which causes ties"],
       ["5", "Best per state and crop: lowest miss rate, false alarms at most 25%, at least 10 loss years", "Minimise basis risk, avoid thin samples"]],
      [0.5, 3.9, 2.6], caption="Feature and trigger selection filters")
head("I.3 Data flow", 3)
para("Raw files move from bronze to silver to gold and then to the dashboard. Notebooks 01 and 03 ingest weather (476,111,232 rows) and 02 ingests NASS yields. Notebooks 04 to 07 check quality and link each county to a usable station (55,388 county-years, no duplicates). "
     "Notebooks 08 to 10 and 12 build weather features, the yield trend and loss flag, and the distance-decay curve. Notebook 11 scores 13,159 triggers and notebook 13 prices them. Notebooks 14 and 15 create the SQL views and run 46 checks, all passed. "
     "Notebooks 16 to 22 repeat the method for India, and notebook 23 is the machine-learning comparison. The PARIS page is exported by export_paris_data.py from seven gold tables.")
head("I.4 Fit statistics (derived)", 3)
table([["Measure", "Result", "Inference"],
       ["Yield trend R-squared (median)", "Corn 0.42; soybeans 0.50", "Time explains about half of yield variation; weather must explain the rest"],
       ["Trigger against loss, squared correlation", "All corn 0.115; soybeans 0.10; Illinois and Indiana 0.17; Minnesota 0.02", "One index explains about 10% of loss years; Minnesota's rain rule is nearly useless"],
       ["Rain correlation squared, by station distance", "0.83 at 0 to 10 km; 0.64 at 30 to 40 km; 0.27 at 185 km", "Rain triggers degrade with distance (miss 53% to 64%); heat holds up (0.81 to 0.67, miss about 32%)"],
       ["Trigger pay rate against loss rate", "Pays in 26% to 31% of years; losses occur in 9% to 13%", "Most payouts are false alarms: the price of catching most losses"]],
      [1.9, 2.4, 2.7], caption="Fit statistics (our calculation from the PARIS page data; in-sample)")
para("Because thresholds are in-sample, these figures flatter the triggers. The held-out figures are less kind: Indiana corn misses 45.3% (11% in-sample) and Minnesota 72.4%.")
head("I.5 Settings and how they were set", 3)
table([["Setting", "Value", "Role", "Effect"],
       ["Loss line", "85% of trend", "Defines a loss year (9% to 10% US, 17% to 29% India)", "High"],
       ["Coverage", "85%", "Sum insured = 0.85 x trend yield x price", "High (dollars)"],
       ["Pay rates tried", "30, 25, 20, 15, 10%", "How often a trigger pays; 20% for headlines", "High"],
       ["Payout share", "25%", "Share paid when triggered", "High (price)"],
       ["Loading", "25%", "Costs, profit, short history; loss ratio about 1 / 1.25 (observed 0.785)", "High (price)"],
       ["Station limits", "30 km; 90% days", "Station eligibility", "Medium"],
       ["Minimum years", "15 (trend); 12 (trigger)", "Avoid fitting noise", "Low to medium"],
       ["Tie cap; false-alarm cap; minimum losses", "0.40; 0.25; 10", "Tie guard; limit on wasted payouts; thin-sample guard", "Medium"],
       ["Prices", "Corn 4.50; soybeans 11.00 USD per bushel", "Illustrative", "Dollars only"]],
      [1.6, 1.5, 3.1, 0.8], caption="Design settings (fixed, not weights)", size=8)
para("These are fixed design settings, not weights, and nothing in the repository shows a tuning search: they were set when each notebook was written and reused in the India pilot so results are comparable. "
     "The recorded corrections are that notebooks 07 and 11 were fixed after the validation run, that the 2016 to 2025 test was corrected on 30 November when the 40% rule was found missing (Iowa corn changed from 10 of 20 to 10 of 17 losses missed), "
     "and that India was refocused on six rain-fed states. As an illustration of sensitivity, loading of 15%, 25% and 40% gives premiums of 7.8%, 8.5% and 9.5%. Loading and payout share move price; only the pay rate, the index and the loss line move the miss rate.")
head("I.6 AI and machine learning in the project", 3)
para("The trend, the percentile trigger and the burn-cost pricing are classical statistics and rules, not machine learning. The only machine learning is a challenger comparison in notebook 23 using six scikit-learn models: ridge, random forest and gradient boosting regressors, which predict yield as a share of trend, "
     "and logistic regression, random forest and gradient boosting classifiers, which predict the chance of a loss year. They span simple to flexible models, so a reviewer's question 'would machine learning do better?' has evidence behind the answer. "
     "The Databricks AI/BI dashboard is a chart tool and contains no model of ours. AI assistance in producing the work is declared in Appendix G.")
para("**Test design.** Models learn from 2000 to 2015 and are tested on 2016 to 2025. Settings are chosen only on the learning years with cross-validation that holds out whole years, because counties share a year's weather. "
     "No yield, trend or year is given to a model. Each is compared at the same payout volume as the percentile trigger, with a random trigger as the control.")
table([['Model', 'Corn R2', 'Corn AUC', 'Corn missed', 'Soy R2', 'Soy AUC', 'Soy missed'], ['Percentile trigger', '-', '-', '57.6%', '-', '-', '56.3%'], ['Random trigger', '-', '-', '85.9%', '-', '-', '77.0%'], ['Ridge regression', '0.06', '0.71', '49.4%', '0.09', '0.76', '56.3%'], ['Random forest regressor', '0.08', '0.72', '50.6%', '0.09', '0.77', '47.1%'], ['Gradient boosting regressor', '0.10', '0.71', '51.8%', '0.07', '0.76', '48.3%'], ['Logistic regression', '-', '0.69', '56.5%', '-', '0.74', '50.6%'], ['Random forest classifier', '-', '0.81', '47.1%', '-', '0.81', '40.2%'], ['Gradient boosting classifier', '-', '0.75', '54.1%', '-', '0.75', '50.6%']], [2.1, 0.7, 0.8, 0.9, 0.7, 0.8, 0.9], caption="Machine-learning comparison, Databricks job run 1076091764521253, 7 December 2026 (missed = loss years missed at the percentile trigger's payout volume, about 18%; random and trigger rows show their own miss rate)", size=8)
para("**What it shows.** Test R-squared is 0.06 to 0.10, the same ceiling as the trigger's 0.10, and AUC is 0.69 to 0.81. The random forest classifier is best for both crops. **Inference.** At equal payout volume it misses 47.1% of corn losses against 57.6% for the trigger, and 40.2% of soybean losses against 56.3%. "
     "The test years hold only 85 corn and 87 soybean loss years, so a miss rate carries about five points of error, and the forest models moved by up to six points between two runs; the gain is suggestive, not proven. "
     "The most important inputs are heat days and season rain compared with the county's own history, which supports the percentile design. Ridge alpha 1000 and logistic C 0.01, both at the edge of their search grids, show heavy shrinkage was preferred because the signal is weak. "
     "**Business impact.** Keep the percentile trigger: it is nearly as good, can be written into a contract and can be explained to a farmer. A random forest score is future work once more years are available.")
head("I.7 Limits", 3)
para("Thresholds and the best-trigger choice are in-sample, so the held-out results are the honest ones (Iowa corn 59% missed against 90% for a random trigger). The fit statistics are our derivation and should be re-run on the live tables before being cited as notebook output. "
     "Dollar figures use illustrative prices and one insured acre per county. The 2012 drought gives the worst payout, USD 29,779 for corn, which is 2.70 times that year's premium, and one such year erases about nine seasons of margin. "
     "The choose_best rule in notebook 23 is still a placeholder.")

cp = doc.core_properties
cp.title = "T04 Final Report: weather-triggered crop cover"
cp.author = cp.last_modified_by = "Team T04"
doc.save(OUT)
print("saved", OUT, "figures", len(_fig_seen), "tables", _tab[0], "cited", len(cited))
assert _fig_seen == FIG_ORDER
