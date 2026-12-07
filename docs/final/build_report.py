"""Fill the course's final-report DOCX template for Team 4.

Usage: python build_report.py <ABDA_Final_Report_Template.docx> <figures_dir>
Writes T04_Final_Report.docx next to this file. figs/c_*.png are PNG exports of the
Figma file "T04 Capstone - report and deck figures"; figs/paris_dashboard.png is a
screenshot of docs/dashboard/insights_dashboard.html. Yellow highlight marks facts
only the team can supply.
"""
import copy, json, os, re, sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK, WD_COLOR_INDEX
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE, FIGS = sys.argv[1], sys.argv[2]
DASH = os.path.join(HERE, "..", "report")
OUT = os.environ.get("REPORT_OUT") or os.path.join(HERE, "T04_Final_Report.docx")

REPO = "https://github.com/cprashanth666666-sys/bigdata-noaa-ghcn"
DASH_URL = "https://dbc-d4bd1829-d2ae.cloud.databricks.com/dashboardsv3/01f1e7efb8d312aa9a04c3e417b618b0/published"
FIGMA_URL = "https://www.figma.com/design/n8t7BrK8ihj89RXLLVHCpg"
SLIDES_URL = "https://www.figma.com/slides/xGmg5rFxEGHALHzX3d5SFM"
BOARD = "https://github.com/users/cprashanth666666-sys/projects/1"
POSTING = "https://amazon.jobs/en/jobs/10582732/data-engineer-i"

# ---------------------------------------------------------------- references
REFS = {
    "debortoli": "Debortoli, S., Müller, O., & vom Brocke, J. (2014). Comparing business intelligence and big data skills: A text mining study using job advertisements. *Business & Information Systems Engineering, 6*(5), 289–300. https://doi.org/10.1007/s12599-014-0344-2",
    "gardiner": "Gardiner, A., Aasheim, C., Rutner, P., & Williams, S. (2018). Skill requirements in big data: A content analysis of job advertisements. *Journal of Computer Information Systems, 58*(4), 374–384. https://doi.org/10.1080/08874417.2017.1289354",
    "barnett": "Barnett, B. J., & Mahul, O. (2007). Weather index insurance for agriculture and rural areas in lower-income countries. *American Journal of Agricultural Economics, 89*(5), 1241–1247. https://doi.org/10.1111/j.1467-8276.2007.01091.x",
    "clarke": "Clarke, D. J. (2016). A theory of rational demand for index insurance. *American Economic Journal: Microeconomics, 8*(1), 283–306. https://doi.org/10.1257/mic.20140103",
    "jensen": "Jensen, N. D., Barrett, C. B., & Mude, A. G. (2016). Index insurance quality and basis risk: Evidence from northern Kenya. *American Journal of Agricultural Economics, 98*(5), 1450–1469. https://doi.org/10.1093/ajae/aaw046",
    "hevner": "Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. *MIS Quarterly, 28*(1), 75–105. https://doi.org/10.2307/25148625",
    "peffers": "Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. *Journal of Management Information Systems, 24*(3), 45–77. https://doi.org/10.2753/MIS0742-1222240302",
    "wirth": "Wirth, R., & Hipp, J. (2000). CRISP-DM: Towards a standard process model for data mining. In *Proceedings of the 4th International Conference on the Practical Applications of Knowledge Discovery and Data Mining* (pp. 29–39).",
    "gebru": "Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H., & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92. https://doi.org/10.1145/3458723",
    "menne": "Menne, M. J., Durre, I., Vose, R. S., Gleason, B. E., & Houston, T. G. (2012). An overview of the Global Historical Climatology Network-Daily database. *Journal of Atmospheric and Oceanic Technology, 29*(7), 897–910. https://doi.org/10.1175/JTECH-D-11-00103.1",
    "ghcn": "Menne, M. J., Durre, I., Korzeniewski, B., McNeill, S., Thomas, K., Yin, X., Anthony, S., Ray, R., Vose, R. S., Gleason, B. E., & Houston, T. G. (2012). *Global Historical Climatology Network – Daily (GHCN-Daily), Version 3* [Data set]. NOAA National Centers for Environmental Information. https://doi.org/10.7289/V5D21VHZ",
    "registry": "Amazon Web Services. (n.d.). *NOAA Global Historical Climatology Network Daily (GHCN-D)* [Registry of Open Data on AWS]. Retrieved November 30, 2026, from https://registry.opendata.aws/noaa-ghcn/",
    "nass": "USDA National Agricultural Statistics Service. (2026). *Quick Stats bulk data: Crops file* [Data set; downloaded 3 November 2026]. https://quickstats.nass.usda.gov/",
    "census": "US Census Bureau. (2024). *2024 Gazetteer files: Counties* [Data set]. https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html",
    "armbrust": "Armbrust, M., Ghodsi, A., Xin, R., & Zaharia, M. (2021). Lakehouse: A new generation of open platforms that unify data warehousing and advanced analytics. *Conference on Innovative Data Systems Research (CIDR)*. https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf",
    "wang": "Wang, R. Y., & Strong, D. M. (1996). Beyond accuracy: What data quality means to data consumers. *Journal of Management Information Systems, 12*(4), 5–33. https://doi.org/10.1080/07421222.1996.11518099",
    "kelleher": "Kelleher, C., & Wagener, T. (2011). Ten guidelines for effective data visualization in scientific publications. *Environmental Modelling & Software, 26*(6), 822–827. https://doi.org/10.1016/j.envsoft.2010.12.006",
    "wilkinson": "Wilkinson, M. D., et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data, 3*, 160018. https://doi.org/10.1038/sdata.2016.18",
    "dpdp": "Government of India. (2023). *The Digital Personal Data Protection Act, 2023* (Act No. 22 of 2023). Ministry of Electronics and Information Technology. https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf",
    "databricks": "Databricks. (2026). *Databricks Free Edition limitations*. https://docs.databricks.com/aws/en/getting-started/free-edition-limitations",
    "mehrabi": "Mehrabi, N., Morstatter, F., Saxena, N., Lerman, K., & Galstyan, A. (2021). A survey on bias and fairness in machine learning. *ACM Computing Surveys, 54*(6), 1–35. https://doi.org/10.1145/3457607",
    "shadish": "Shadish, W. R., Cook, T. D., & Campbell, D. T. (2002). *Experimental and quasi-experimental designs for generalized causal inference*. Houghton Mifflin.",
    "kolb": "Kolb, A. Y., & Kolb, D. A. (2005). Learning styles and learning spaces: Enhancing experiential learning in higher education. *Academy of Management Learning & Education, 4*(2), 193–212. https://doi.org/10.5465/amle.2005.17268566",
    "pib": "Press Information Bureau. (2026, August 29). *Pradhan Mantri Fasal Bima Yojana and Restructured Weather Based Crop Insurance Scheme* [Press release 2304549]. Government of India. https://www.pib.gov.in/PressReleasePage.aspx?PRID=2304549",
}
cited = []


def cite(text):
    """Turn {key} or {key,key} into [n] numbered by first appearance."""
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


# ---------------------------------------------------------------- helpers
doc = Document(TEMPLATE)
body = doc.element.body
E = list(body.iterchildren())          # indices refer to the untouched template
T = lambda i: Table(E[i], doc)
P = lambda i: Paragraph(E[i], doc._body)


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


TABLE_SCALE = 7.0 / 6.5
FONT = "Times New Roman"          # the face the template sets on its own text
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\[\[.+?\]\]|https?://[^\s;|]+[^\s;|.,)])")


def runs(par, text, size=None, bold=False):
    """**bold**, *italic*, [[highlighted blank]] and bare URLs (linked)."""
    for piece in TOKEN.split(cite(text)):
        if not piece:
            continue
        if piece.startswith("http"):
            hyperlink(par, piece, piece, size)
            continue
        b, i, hl = bold, False, False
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
        if size:
            r.font.size = Pt(size)
        if hl:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return par


def clear(par):
    for ch in list(par._p):
        if ch.tag != qn("w:pPr"):
            par._p.remove(ch)


def set_p(i, text, size=None):
    p = P(i); clear(p); runs(p, text, size=size)
    if not p.style.name.startswith("Heading"):
        spacing(p, 0, 4)
    return p


def spacing(par, before=0, after=3, line=1.0):
    f = par.paragraph_format
    f.space_before, f.space_after, f.line_spacing = Pt(before), Pt(after), line


def new_p(after_el, text="", style=None, size=None):
    el = OxmlElement("w:p"); after_el.addnext(el)
    p = Paragraph(el, doc._body)
    if style:
        p.style = doc.styles[style]
    if text:
        runs(p, text, size=size)
    spacing(p)
    return p


def cell_text(cell, text, size, bold=False):
    for extra in cell.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    p = cell.paragraphs[0]; clear(p)
    runs(p, text, size=size, bold=bold)
    spacing(p, 0, 0, 1.0)


def widths(tbl, inches):
    inches = [w * TABLE_SCALE for w in inches]
    tw = [int(w * 1440) for w in inches]
    grid = tbl._tbl.tblGrid
    for gc in list(grid):
        grid.remove(gc)
    for w in tw:
        gc = OxmlElement("w:gridCol"); gc.set(qn("w:w"), str(w)); grid.append(gc)
    for row in tbl.rows:
        for c, w in zip(row.cells, inches):
            c.width = Inches(w)


def tight(tbl, twips=55):
    pr = tbl._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        e = OxmlElement("w:" + side); e.set(qn("w:w"), str(twips)); e.set(qn("w:type"), "dxa"); mar.append(e)
    look = pr.find(qn("w:tblLook"))
    look.addprevious(mar) if look is not None else pr.append(mar)


def repeat_header(row):
    trpr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader"); trpr.append(h)


def no_split(row):
    trpr = row._tr.get_or_add_trPr()
    c = OxmlElement("w:cantSplit"); trpr.append(c)


def fill(tbl, rows, size=8, w=None, header=None, first_bold=False):
    """rows replace everything under the header row; rows are added or removed to fit."""
    need = len(rows) + 1
    while len(tbl.rows) < need:
        tbl._tbl.append(copy.deepcopy(tbl.rows[-1]._tr))
    while len(tbl.rows) > need:
        tbl._tbl.remove(tbl.rows[-1]._tr)
    if header:
        for c, h in zip(tbl.rows[0].cells, header):
            cell_text(c, h, size, bold=True)
    else:
        for c in tbl.rows[0].cells:
            cell_text(c, c.text, size, bold=True)
    for r, vals in zip(tbl.rows[1:], rows):
        assert len(vals) == len(r.cells), (vals, len(r.cells))
        for j, (c, v) in enumerate(zip(r.cells, vals)):
            cell_text(c, v, size, bold=first_bold and j == 0)
    tight(tbl)
    repeat_header(tbl.rows[0])
    for r in tbl.rows:
        no_split(r)
    if w:
        widths(tbl, w)


def table_after(anchor_el, rows, w, size=8.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = T(40).style
    anchor_el.addnext(t._tbl)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (r, vals) in enumerate(zip(t.rows, rows)):
        no_split(r)
        for c, v in zip(r.cells, vals):
            cell_text(c, v, size, bold=i == 0)
            if i == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "E7E7E7")
                c._tc.get_or_add_tcPr().append(shd)
    tight(t)
    repeat_header(t.rows[0])
    widths(t, w)
    return t


def picture_after(anchor_el, path, width, alt):
    p = new_p(anchor_el)
    p.paragraph_format.keep_with_next = True
    p.alignment = 1
    shape = p.add_run().add_picture(path, width=Inches(width))
    shape._inline.docPr.set("descr", alt)
    return p


def caption(anchor_el, text):
    p = new_p(anchor_el, text, size=8.5)
    spacing(p, 0, 5)
    return p


def drop(*idx):
    for i in idx:
        body.remove(E[i])


def heading(i, text):
    set_p(i, text)


# 0.75" side and top margins (template: 1") keep the body within the 4-6 page limit at 11 pt.
for sec in doc.sections:
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(0.75)

for name, before, after in (("Heading 2", 8, 3), ("Heading 3", 5, 2)):
    fmt = doc.styles[name].paragraph_format
    fmt.space_before, fmt.space_after = Pt(before), Pt(after)

# ---------------------------------------------------------------- title and abstract
set_p(14, "**Where weather-triggered crop cover can safely be piloted: basis risk and pricing for US Corn Belt corn**")
fill(T(15), [
    ["Team number and name", "Team 4 (T04)"],
    ["Members, roll numbers and current role",
     "Ashish Kumar Shrivastava (BA05010): Governance Guardian and developer; C. Prashanth (BA05015): Project Captain, Scrum Master; "
     "Ishwarya Lakshmi V (BA05023): Data Wrangler; Reva Pradeep (BA05047): Analyst; Shwetha Shyam Mathew (BA05054): Storyteller, Product Owner"],
    ["Target posting", f"Data Engineer I, Amazon, Bengaluru (Job ID 10582732): {POSTING} , accessed 27 October 2026"],
    ["Dataset and licence", "NOAA GHCN-Daily (CC0 1.0); USDA NASS Quick Stats crops file and US Census 2024 county Gazetteer (US government works, credited)"],
    ["Databricks workspace / Git folder", f"{REPO} (folders databricks/ and notebooks_ipynb/); catalog workspace.default"],
    ["AI-assistance declaration", "Claude (Anthropic) for code, tests, dashboards, drafts and Figma work; Firecrawl for sources and photos. Details in Section 8."],
], w=[1.55, 4.95])

set_p(16, "Structured abstract")
drop(17)
ABSTRACT = [
    ("Context", "Amazon’s Data Engineer I role in Bengaluru asks for SQL, data modelling, ETL, big data and AWS skills; it was our client brief."),
    ("Gap", "Our largest provisional gaps were big data and MPP systems (6.0), AWS data services (6.0) and test automation (5.6)."),
    ("Approach", "A Databricks Free Edition medallion pipeline turned 476 million NOAA weather rows and USDA county yields for 470 Corn Belt counties (2000–2025) into weather triggers, scored on yield losses."),
    ("Findings", "With each year held out, corn triggers miss 18–45% of losses in Illinois, Indiana, Iowa and Nebraska, against 72% in Minnesota. On 2016–2025, Iowa (59% missed) and Nebraska (24%) still beat random triggers (90%, 72%); Illinois and Indiana have too few losses to support a sale."),
    ("Recommendation", "Pilot heat-day corn cover in Iowa and rainfall cover in Nebraska for one season. The main limit: only 17 and 25 later loss county-years."),
    ("Skill outcome", "Team-agreed overall after-scores: 2.6–3.0 of 3. Skills were not re-rated one by one; AWS and test automation were only partly practised."),
]
for i, (label, text) in zip(range(18, 24), ABSTRACT):
    p = set_p(i, f"**{label}:** {text}")
    spacing(p, 0, 2)
words = sum(len(f"{a}: {b}".split()) for a, b in ABSTRACT)
assert 150 <= words <= 200, f"abstract is {words} words"

# ---------------------------------------------------------------- 1
heading(24, "1. Introduction and project scope")
set_p(26, "The client brief is Amazon’s Data Engineer I posting (Data Insights, Metrics and Reporting team, Bengaluru). "
          "It is entry level, from the employer’s careers site, and mixes technical and business skills, as job-ad studies find {debortoli,gardiner}. "
          "The posting asks for at least one year of data engineering experience; no member has held such a role, so that eligibility line is not met.")
fill(T(27), [
    ["Must-have skills (from the ad)", "SQL or another query language; Python or another scripting language; data modelling, warehousing and ETL pipelines; big data and MPP systems, distributed storage and query; AWS data services; unit and integration test automation. Gate: 1+ years of data engineering experience."],
    ["Nice-to-have skills (from the ad)", "Hadoop, Hive, Spark or EMR; an ETL tool such as Informatica, ODI, SSIS, BODI or DataStage"],
    ["Business-facing skills named in the ad", "Gathering data requirements with business stakeholders; explaining complex ideas to non-technical customers"],
], w=[1.55, 4.95])

set_p(29, "Before each growing season, an insurer’s product head must decide which weather trigger to sell in each Corn Belt state, at what premium, and where not to sell. "
          "Parametric (index) cover pays when a measured weather value crosses an agreed threshold, with no loss inspection {barnett}. "
          "Its weakness is basis risk: a real loss with no payout (a miss) or a payout with no loss (a false alarm), a central obstacle to demand for index insurance {clarke,jensen}.")

drop(31)
set_p(32, "**RQ1 (skill gap):** Which skills required by the Amazon Data Engineer I posting show the largest gap for our team, and why?")
set_p(33, "**RQ2 (business):** What do NOAA daily weather and USDA county yields show about the basis risk of weather triggers, and what should the insurer’s product head do?")
set_p(34, "**RQ3 (evaluation):** Did building the pipeline reduce our gap scores on the top three skills, and by how much?")
fill(T(36), [
    ["Batch bronze → silver → gold PySpark pipeline; trigger scoring and burn-cost pricing; four-page AI/BI dashboard",
     "Streaming, machine-learning models, paid AWS services (Glue, Redshift, EMR) and the ETL tools the ad names: no budget, and Free Edition is the course platform"],
    ["Iowa, Illinois, Indiana, Minnesota and Nebraska (470 counties); corn and soybeans; 2000–2025",
     "Other states and crops; real commercial pricing; the India pilot (notebooks 16–22) is exploratory and does not support the recommendation"],
], w=[3.0, 3.5])

# ---------------------------------------------------------------- 2
heading(37, "2. Research design and method")
set_p(39, "This project uses **design science research**: it builds an artifact (the pipeline) for a real problem and evaluates it against stated criteria {hevner}. "
          "Its activities map onto the checkpoints {peffers}; the analysis follows the CRISP-DM cycle {wirth}.")
fill(T(40), [
    ["1. Identify problem", "Chose the posting, rated skills, found the top three gaps", "CP1", "1, 3"],
    ["2. Define objectives", "Set the insurer’s decision, research questions and checks", "CP2", "1.2, 2.5"],
    ["3. Design and build", "Bronze and silver layers, quality checks", "CP3", "2.4"],
    ["4. Demonstrate", "Gold tables, dashboard, Databricks job runs", "CP4", "4"],
    ["5. Evaluate", "Quality results, held-out tests; overall after-scores only", "Final", "3, 4, 7"],
    ["6. Communicate", "Report, presentation, mock interview", "Final", "All"],
], w=[1.35, 3.3, 0.85, 1.0])
set_p(41, "The artifact is one a decision-maker can query. Since Checkpoint 2 we added 2000–2018 weather, soybeans and held-out tests.")

set_p(43, "Each member’s skill is rated from 0 to 3 before and after the build (0 = never heard of it, 1 = know the idea, 2 = used it with help, 3 = can do it alone). Importance is 2 for a must-have and 1 for a nice-to-have.")
p = set_p(44, "Gap score = Importance × (3 − team average rating)")
set_p(45, "Honesty rule: an after-rating of 3 needs a notebook cell, table or dashboard page the member can open and explain. The before ratings were drawn from each member’s resume evidence and are provisional until each member confirms their own.")

set_p(47, "Table 1 is a short datasheet {gebru}.")
fill(T(48), [
    ["Name and source", "GHCN-Daily, NOAA, read from the AWS Open Data bucket noaa-ghcn-pds {menne,ghcn,registry}; Quick Stats crops file, USDA NASS {nass}; county Gazetteer, US Census Bureau {census}"],
    ["Licence and credit required", "GHCN-Daily: CC0 1.0, with NOAA attribution requested. NASS and Census: US government works; both publishers credited"],
    ["Size", "ghcn_daily 476,111,232 rows, 2000–2025 (79,944 station IDs); NASS crops file 23,948,579 rows; Gazetteer 3,222 counties"],
    ["Unit of observation", "Weather: one station, day and element. Yield: one county, crop series and year"],
    ["Key variables", "station_id, date, element (PRCP, TMAX, TMIN), value, q_flag; state and county codes, commodity, year, yield value; county centre latitude and longitude"],
    ["How collected, and by whom", "NOAA merges daily station reports from many networks and applies quality checks {menne}; NASS publishes county yield estimates from its crop surveys"],
    ["Known issues before cleaning", "1,242,172 weather rows carry a NOAA quality flag; withheld yields appear as text such as “(D)”; stations open and close, and only 25.0% of US station-years meet the completeness rule"],
    ["How it reached Databricks", "Notebooks 01–03 download the files into Unity Catalog Volumes /Volumes/workspace/default/bigdata and agri_yield, then load Delta tables"],
], w=[1.55, 4.95])

set_p(50, "The pipeline follows the lakehouse medallion pattern {armbrust}: Figure 1 shows each layer and the gap it works on; Appendix B gives processing, features and notebooks.")
clear(P(51))
P(51).paragraph_format.keep_with_next = True
P(51).alignment = 1
shape = P(51).add_run().add_picture(os.path.join(FIGS, "c_pipeline.png"), width=Inches(6.4))
shape._inline.docPr.set("descr", "Medallion pipeline from public NOAA, USDA and Census files through bronze, silver and gold Delta tables to a dashboard, with a quality log")
set_p(52, "Figure 1. Business decision, data and medallion pipeline (drawn in Figma from notebooks 00–15)", size=8.5)
drop(53)
LAYERS = [
    ["Bronze", "ghcn_daily, ghcn_stations, nass_crops_raw", "Files loaded as published, in raw units (tenths of mm and °C), NOAA flags kept; weather partitioned by year", "AWS data (partly: public S3 only); big data", "01–03"],
    ["Silver", "nass_county_yields, us_counties, station_year_quality, county_station_links, county_year_station", "Annual survey county yields cast to numbers; a station-year is used if ≥ 90% of 183 April–September days have rain and maximum temperature; nearest usable station within 30 km per county-year", "ETL; big data and MPP", "02, 05–07"],
    ["Quality log", "dq_report, pipeline_validation", "Null rates, quality-flag shares, coverage; table and content checks across modules 01–14", "Test automation (partly)", "04, 15"],
    ["Gold", "county_year_weather_features, county_year_dry_spell, county_yield_trend, trigger_eval_county, trigger_eval_dist_band, best_trigger_region, premium_county, portfolio_summary", "Features: April–September rain, driest 30-day rain, July–August days above 30 and 35 °C, longest dry spell (< 1 mm). Label: loss if yield < 85% of the county’s linear trend. Five indices × five pay rates scored; burn-cost premium with 25% loading", "Big data; data modelling", "08–13"],
    ["Dashboard / Job", "Eight v_* views; AI/BI dashboard", "Four pages built from code; notebooks run as Databricks jobs", "Explaining to non-technical users", "14"],
]
drop(54)
c1 = new_p(E[47], "Table 1. Datasheet for the data", size=8.5); c1.paragraph_format.keep_with_next = True

set_p(56, "Criteria follow the team’s 3 November Definition of Done and data-quality dimensions {wang}. No numeric skill-gap target was set in advance.")
fill(T(57), [
    ["Pipeline reliability", "Notebooks rerun without error", "From a clean state", "**Partly met.** Run 39815730124059 (nb 06–15): nb 14 failed. After a fix, run 995256526456964 (nb 07–09, 11, 13–15) passed. No clean 00–15 run shown"],
    ["Data quality", "Checks passed in pipeline_validation", "All passed or explained", "**Met.** 46 of 46 on 16 November"],
    ["Business usefulness", "Dashboard answers: which trigger, what price, where not to sell", "3 of 3", "**Met, with a limit:** its miss rates are in-sample"],
    ["Reproducibility", "A classmate reruns from the README", "One sitting", "**Not tested**"],
    ["Skill gap closed", "Fall in gap score, top three skills", "No preset target", "**Not measured:** overall scores only (Section 3)"],
], w=[1.15, 1.75, 0.95, 2.65])

# ---------------------------------------------------------------- 3
heading(58, "3. Skill-gap assessment: before and after")
set_p(59, "**RQ1:** the largest gaps were big data and MPP systems and AWS data services (6.0 each) and test automation (5.6), an average of 5.87, because almost no member had used any of them. **RQ3 stays open:** the team agreed one overall after-score per member (mean 2.8 of 3), not per-skill ratings.")
set_p(60, "Appendix C has individual and overall scores; n/r = not rated per skill (Table 2).")
BLANK = "[[ ]]"
GAPS = [
    ["Big data and MPP systems; distributed storage and query", "Must", "0.0", "6.0", "PySpark over 476 M rows; distance joins, rolling windows (nb 05–09; Fig. E4)"],
    ["AWS data services (team label: S3, Redshift, Glue)", "Must", "0.0", "6.0", "Public S3 reads only (nb 01, 03; Fig. E5); no Redshift or Glue"],
    ["Test automation (unit and integration tests)", "Must", "0.2", "5.6", "Assertions; 46 checks in nb 15 (Fig. E3); no unit-test framework"],
    ["Building ETL pipelines", "Must", "0.6", "4.8", "Bronze to gold build; nb 06–15 run as a job (Figs. E1, E2)"],
    ["Data modelling and warehousing", "Must", "0.8", "4.4", "Delta tables, gold tables, eight views (nb 14; Fig. E6)"],
    ["Python (scripting)", "Must", "1.4", "3.2", "PySpark notebooks; dashboard builder script"],
    ["Hadoop, Hive, Spark or EMR", "Nice", "0.0", "3.0", "Spark through PySpark; no Hadoop, Hive or EMR"],
    ["An ETL tool (Informatica, SSIS, ODI, DataStage)", "Nice", "0.0", "3.0", "Not covered"],
    ["SQL (query language)", "Must", "1.8", "2.4", "View definitions (nb 14); SQL warehouse re-checks"],
    ["Requirements with stakeholders; explaining to non-technical users", "Must", "2.4", "1.2", "Dashboard and this report; no external stakeholder was interviewed"],
]
fill(T(61), [[g[0], g[1], g[2], g[3], "n/r", "n/r", "n/r", g[4]] for g in GAPS], size=8,
     header=["Skill in the ad", "Must / Nice", "Avg before", "Gap before", "Avg after", "Gap after", "Change", "Work available as evidence for the after-rating"],
     w=[1.55, 0.42, 0.42, 0.42, 0.42, 0.42, 0.45, 2.4])
cc = new_p(E[60], "Table 2. Gap matrix before and after (before: five members; provisional)", size=8.5)
cc.paragraph_format.keep_with_next = True
drop(62)
set_p(63, "**Closed most:** not measured per skill; by work done, big data had the most practice (every layer ran in PySpark).")
set_p(64, "**Closed least, by work done:** no ETL tool; AWS stops at public S3 reads and testing at assertions, so two top-three gaps are only partly worked on.")
set_p(65, "**New gap:** the posting’s team ingests real-time event streams; this batch project does not.")

# ---------------------------------------------------------------- 4
heading(66, "4. Analysis and findings")
set_p(68, "**99.74% of weather rows passed NOAA’s quality checks, and all 46 pipeline checks passed on 16 November 2026** (Table 3; quality dimensions after {wang}).")
fill(T(69), [
    ["Completeness", "Weather value present; station-year has ≥ 90% of season days", "476,111,232 weather rows; 592,992 station-years", "0 null; 444,770 station-years below 90%", "Rule applied", "Only 148,222 station-years used"],
    ["Validity", "NOAA q_flag blank; yield is numeric", "476,111,232 weather rows; 2,219,444 annual county yield rows", "1,242,172 flagged; 105 non-numeric", "Failures removed", "Filtered out, not set to zero"],
    ["Uniqueness", "One station per county-year", "55,388 county-years", "0 duplicates", "Yes", "None"],
    ["Consistency", "Hit, miss and false-alarm counts add up; yield county has a map centre", "13,159 trigger scores; 2019–2025 yield counties", "0 mismatches; 99.73% matched", "Yes", "Unmatched counties not scored"],
    ["Timeliness", "Weather covers 2000–2025", "476,111,232 weather rows", "Years 2000–2025 present", "Yes", "Extended back from 2019"],
], size=8, w=[0.95, 1.6, 1.35, 1.15, 0.55, 0.9], header=["Check", "Rule", "Rows in", "Rows out / failing", "Pass?", "Action taken"])
cq = new_p(E[68], "Table 3. Data quality results", size=8.5); cq.paragraph_format.keep_with_next = True

set_p(71, "Notebook 11 picks each state’s trigger (fewest misses with at most 25% false alarms) and scores it on the years that set its thresholds. We re-scored with each year held out, and with 2000–2015 thresholds on 2016–2025 (Appendix G). Both keep notebook 11’s 40% pay-rate limit (Appendix G). A random trigger misses 1 minus its pay rate.")


def finding(title_idx, ids, title, q, ev, interp, cav):
    p = set_p(title_idx, f"**{title}**"); p.paragraph_format.keep_with_next = True
    for i, (label, text) in zip(ids, [("Question it answers", q), ("Evidence", ev), ("Interpretation", interp), ("Caveat", cav)]):
        spacing(set_p(i, f"*{label}:* {text}"), 0, 1)


finding(72, [73, 74, 75, 76],
        "F1. With each year held out, four corn triggers miss 18–45% of losses; Minnesota’s misses 72%, near a random trigger’s 81%.",
        "Which trigger should be sold in each state?",
        "trigger_county_year, county_yield_trend; Figure 2. Held out (in-sample): Illinois 18% (16%), Indiana 45% (11%), Iowa 30% (32%), Nebraska 26% (28%), Minnesota 72% (55%). Soybeans: 23–48%.",
        "Judge triggers on held-out rates: Indiana’s lead and part of Minnesota’s skill came from same-year scoring.",
        "Not a forecast: later years inform earlier ones. The 40% limit leaves fewer losses to score (Minnesota 29 of 73).")
finding(77, [78, 79, 80, 81],
        "F2. On later years, Iowa and Nebraska corn triggers clearly beat chance; Illinois and Indiana show no support yet.",
        "Would a threshold set on the past have worked afterwards?",
        "Loss county-years missed in 2016–2025 (random): Iowa 10 of 17, 59% (90%); Nebraska 6 of 25, 24% (72%); Illinois 6 of 7, 86% (92%); Indiana 3 of 3, 100% (95%); Minnesota 10 of 17, 59% (77%). In-sample without 2012: Iowa 51%, Nebraska 35%, Illinois 24%, Indiana 18%.",
        "Iowa and Nebraska keep an edge without 2012, but Iowa misses most losses. Minnesota, near chance in F1, is not a sale.",
        "Only 3–25 loss county-years each, clustered by season; the trigger type was still chosen on all years.")
last = P(82); clear(last); runs(last, "**F3. Rain triggers weaken with station distance, and 87 of 470 counties have no usable station within 30 km.**")
last.paragraph_format.keep_with_next = True
anchor = E[82]
tmpl_bullet = E[73]
for label, text in [
    ("Question it answers", "Where should the insurer not sell?"),
    ("Evidence", "trigger_eval_dist_band, county_coverage_gaps; Figure 3. At 0–10, 10–20 and 20–30 km, corn heat-day misses are 33%, 32%, 32% and season-rain misses 53%, 51%, 64%. Rain correlation between stations falls from 0.91 to 0.80 by 30–40 km; heat stays near 0.89. In all, 155 counties (the 87 included) had one in under half the years."),
    ("Interpretation", "Rain cover needs a nearby station; counties with none cannot be priced from this data."),
    ("Caveat", "In-sample; the 20–30 km band has only 34 (heat) and 36 (rain) loss county-years."),
]:
    el = copy.deepcopy(tmpl_bullet); anchor.addnext(el); anchor = el
    q = Paragraph(el, doc._body); clear(q); runs(q, f"*{label}:* {text}"); spacing(q, 0, 1)
drop(83)

# charts sit after the finding that uses them
f2 = picture_after(E[76], os.path.join(FIGS, "c_corn.png"), 4.9, "Dot plot of corn miss rates by state: fitted on the same years, with each year held out, and for a random trigger")
caption(f2._p, "Figure 2. Corn: miss rate (share of loss county-years with no payout), 2000–2025. Soybeans are in Appendix G {kelleher}")
f3 = picture_after(anchor, os.path.join(FIGS, "c_distance.png"), 4.5, "Corn miss rate by distance to the weather station for heat-day and season-rain triggers")
c3 = caption(f3._p, "Figure 3. Corn: miss rate by distance to the station, trigger paying in 20% of years (in-sample)")

# ---------------------------------------------------------------- 5
heading(84, "5. Business recommendation")
drop(85, 87)
set_p(86, "**Because the data shows** that Iowa’s heat-day and Nebraska’s rainfall triggers, set on 2000–2015, miss 59% and 24% of 2016–2025 corn losses against 90% and 72% for random triggers, **we recommend** a limited one-season pilot of those two corn covers **for** the insurer’s product head, **with the limit that** the test rests on only 17 and 25 loss county-years.")
fill(T(88), [
    ["Action", "Before the 2027 season, the product head offers limited corn cover: in Iowa, days above 35 °C paying in the worst 20% of years; in Nebraska, April–September rain paying in the worst 25%, only where a usable station is within 20 km; both only where past pay rate is at most 40%. No new weather-only corn sales in Illinois, Indiana or Minnesota yet"],
    ["Supporting findings", "F1 (held-out misses of 30% and 26% in Iowa and Nebraska), F2 (later-years test), F3 (distance limit)"],
    ["Expected effect", "Direction only: more loss years paid than a random payout at the same cost. A miss rate of 24–59% still leaves many farmers unpaid, which buyers must be told. Indicative median corn premiums: 7.8% of sum insured (USD 59.30 per acre) in Iowa and 8.5% (USD 59.24) in Nebraska"],
    ["How to measure success", "After each harvest, add the season to trigger_eval_county: miss rate below that of a random trigger with the same pay rate, and false alarms at most 25%. One season will not settle it; judge on accumulated loss county-years"],
    ["Main limit", "Small, clustered later-year sample; trigger type and yield trend used all years; county average yields, no irrigation split; illustrative prices"],
    ["What would change our mind", "A rerun that fits trigger and trend on past years only in which Iowa or Nebraska does no better than random: drop that cover. Illinois or Indiana beating random on a much larger loss sample: reconsider them"],
], w=[1.55, 4.95])
drop(89)

# ---------------------------------------------------------------- 6
heading(90, "6. Governance note")
set_p(91, "**The data is public, holds no personal records, and fits a study of trigger design, not commercial pricing**; sources and steps are documented for reuse {wilkinson}.")
fill(T(92), [
    ["Licence", "What covers the data, and how is it credited?", "GHCN-Daily: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/); NOAA asks for attribution {registry}. NASS and Census are US government works, credited in the references"],
    ["Privacy", "Is there personal data?", "None used: station weather and county totals. NASS withholds some county values as “(D)” to protect individual operations; they are dropped, never inferred. The DPDP Act 2023 governs digital personal data, which this project does not process {dpdp}"],
    ["Bias", "Who is missing or over-represented?", "Counties without a usable station within 30 km drop out (87 of 470 in every year); county yields mix irrigated and rain-fed farms. Selling only near stations could leave remote farmers with no cover {mehrabi}"],
    ["Data quality", "Which limits affect the findings?", "Only 25.0% of station-years are complete enough, so some counties rely on a farther station or none; 0.26% of weather rows were flagged and removed; the loss label depends on a fitted trend {wang}"],
    ["Platform use", "Within Free Edition terms?", "Yes for a course project: serverless only, one 2X-Small SQL warehouse, daily quota, non-commercial use {databricks}. Premiums are study results, not quotes"],
    ["Posting ethics", "Copied by hand, no contact?", "The team’s Checkpoint 1 record states the text was copied from one amazon.jobs page by hand, with no scraping, application or contact. It was not re-fetched for this report"],
], size=8, w=[0.85, 1.15, 4.5], first_bold=True)

# ---------------------------------------------------------------- 7
heading(93, "7. Discussion: limitations and threats to validity")
set_p(94, "**The limit that most weakens the recommendation is the thin later-year test:** 17 loss county-years in Iowa and 25 in Nebraska, bunched in a few seasons {shadish}.")
fill(T(95), [
    ["Internal validity", "Could something else explain the result?", "One drought can drive a large share of hits (2012: 52 of Illinois’s 140 and 55 of Iowa’s 145 corn loss county-years). A linear trend fitted on all years may mislabel losses"],
    ["External validity", "Would it hold elsewhere?", "Not shown. It covers five states and two crops. In an exploratory India pilot, the best trigger per state still missed 57% of district losses (73% at random), against a scheme that caps the farmer’s Kharif premium at 2% {pib}"],
    ["Construct validity", "Do the measures capture the concept?", "A county yield below 85% of trend is a proxy for farm loss; one station stands for a county. Self-rated skills are not tested skills"],
    ["Reliability", "Would a rerun give the same numbers?", "The held-out script reproduced all ten in-sample rows of best_trigger_region. No classmate has rerun the notebooks; NASS refreshes its bulk file, so a new download can differ"],
    ["Platform limits", "Did Free Edition force shortcuts?", "No sampling. Daily quota and one small warehouse led us to filter early and partition weather by year {databricks}"],
], w=[1.2, 1.55, 3.75])
set_p(96, "With more time: choose triggers and fit trends on past years only, and weight several stations.")

# ---------------------------------------------------------------- 8
heading(97, "8. Learning log summary and contributions")
set_p(98, "**The most useful lesson: a rule scored on the years that built it can mislead** (Indiana corn: 11% missed in-sample, 45% held out). Reflecting on what broke turns practice into skill {kolb}.")
fill(T(99), [
    ["3 Nov", "Casting yields failed on values such as “(D)”", "Serverless runs ANSI mode, so a plain cast errors", "try_cast, then drop nulls (nb 02)", "ETL, data types", "Story 1.2"],
    ["5 Nov", "Seven weather years were too few to score triggers", "First load covered 2019–2025 only", "Added 2000–2018, deleting each raw file after load (nb 03)", "Big data loading", "Story 1.3"],
    ["16 Nov", "Some county triggers paid in almost every year", "Many tied zero heat-day counts", "Dropped county triggers paying in more than 40% of years (nb 11)", "Analytical checking", "Story 5.1"],
    ["16 Nov", "First job run showed two wrong summaries", "Re-aggregation in nb 11; defunct counties counted in nb 07", "Fixed both; added validation nb 15 (46 checks)", "Testing", "Stories 5.3, 2.3"],
    ["30 Nov", "Headline miss rates were optimistic", "In-sample scoring; 40% limit first left out", "Re-tested (Iowa later years 50% → 59%); narrowed", "Validation design", "Report"],
], size=8, w=[0.5, 1.35, 1.3, 1.65, 0.9, 0.8], header=["Date", "What broke", "Root cause", "How we fixed it", "Skill it built", "Who (story)"])
set_p(100, "**Next:** rerun nb 10–11 on past years only; add unit tests; practise Glue, Redshift; run the benchmark.")
p = P(101); clear(p); runs(p, "**Individual contributions** (tracker story ownership; all commits come from one GitHub account).")
p.paragraph_format.keep_with_next = True
ROLE = "[[role]]"
RAN = "[[Y/N, date]]"
fill(T(102), [
    ["Ashish Kumar Shrivastava, BA05010", ROLE, ROLE, "Governance Guardian and developer. Stories 6.1, 6.2, 7.1, 7.2: pricing (nb 13), dashboard, report, deck", RAN],
    ["C. Prashanth, BA05015", ROLE, ROLE, "Project Captain, Scrum Master. Stories 1.1–1.4, 7.3 (benchmark open): nb 01–04", RAN],
    ["Ishwarya Lakshmi V, BA05023", ROLE, ROLE, "Data Wrangler. Stories 5.1–5.4: triggers, basis risk, distance (nb 11–12)", RAN],
    ["Reva Pradeep, BA05047", ROLE, ROLE, "Analyst. Stories 3.1–3.3: weather features (nb 08–09)", RAN],
    ["Shwetha Shyam Mathew, BA05054", ROLE, ROLE, "Storyteller, Product Owner. Stories 2.1–2.3, 4.1–4.2: nb 05–07, 10", RAN],
], size=8, w=[1.6, 0.5, 0.5, 3.15, 0.75])
set_p(103, "**AI-assistance declaration:** Claude (Anthropic) helped with notebook code and checks, built the PARIS dashboard, re-queried Gold tables, ran the held-out tests, captured the evidence screenshots, revised the recommendation, and drafted this report, the slides and Figma work. Firecrawl checked sources and found open-licence photos. The team confirms that every member can explain every line.")

# ---------------------------------------------------------------- 9
heading(104, "9. Conclusion")
drop(105)
set_p(106, "**RQ1:** the largest gaps were big data and MPP systems and AWS data services (6.0 each) and test automation (5.6), because almost no member had practised them.")
set_p(107, "**RQ2:** held-out and later-year tests support a limited one-season pilot of heat-day corn cover in Iowa and rainfall cover near stations in Nebraska, not a wider launch.")
set_p(108, "**RQ3:** not answered per skill: overall after-scores (mean 2.8 of 3) give no after value for the 5.87 top-three gap.")

# ---------------------------------------------------------------- appendices
set_p(127, "Appendices")
app = T(128)
fill(app, [
    ["A", "Saved job posting: source, access date and where the full text is kept", f"{POSTING} (accessed 27 October 2026)"],
    ["B", "Pipeline layers and data dictionary", "Below"],
    ["C", "Gap matrix with each member’s ratings", "Below"],
    ["D", "Learning log", f"Below; team progress board: {BOARD}"],
    ["E", "README: how to rerun", f"{REPO}#readme"],
    ["F", "Notebooks, job runs and evidence screenshots", f"Below; {REPO}/tree/main/notebooks_ipynb"],
    ["G", "Held-out and later-years results, all ten state-crops", "Below"],
    ["H", "Dashboards and slide deck, with screenshots", "Below"],
], w=[0.7, 2.9, 2.9], size=8.5)
E[127].find(qn("w:pPr")).insert(1, OxmlElement("w:pageBreakBefore"))

cur = E[128]


def app_head(text):
    global cur
    p = new_p(cur, text, style="Heading 3"); spacing(p, 8, 3); cur = p._p


def app_text(text, size=9.5):
    global cur
    p = new_p(cur, text, size=size); cur = p._p
    return p


def app_table(rows, w, size=8):
    global cur
    t = table_after(cur, rows, w, size); cur = t._tbl


app_head("Appendix A. Saved job posting")
app_text(f"Data Engineer I, Amazon, Data Insights, Metrics and Reporting team, Bengaluru; Job ID 10582732. Source: {POSTING} ; also listed at https://www.linkedin.com/jobs/view/4481247187/ . Accessed 27 October 2026. The full text, as copied by hand, is the appendix of the team’s Checkpoint 1 report (Amazon_DataEngineerI_CP1_Gap_Report.docx): [[add the team-folder link]]. The requirements are summarised in Section 1.1.")

app_head("Appendix B. Pipeline layers and data dictionary")
app_table([["Layer", "Table name(s)", "What happens", "Gap worked on", "Notebook"]] + LAYERS, [0.7, 1.5, 2.65, 0.95, 0.7])
app_text("Columns used:")
app_table([
    ["Table.column", "Type", "Meaning", "Cleaning rule"],
    ["ghcn_daily.station_id", "text", "Station code; first two letters give the country", "US stations used"],
    ["ghcn_daily.date, year", "date, int", "Observation day", "April–September used"],
    ["ghcn_daily.element", "text", "PRCP, TMAX, TMIN and others", "PRCP and TMAX drive the triggers"],
    ["ghcn_daily.value", "int", "Tenths of mm or tenths of °C", "Divided by 10 in gold; nulls excluded"],
    ["ghcn_daily.q_flag", "text", "NOAA quality-check result", "Only blank flags kept"],
    ["nass_county_yields.county_fips", "text", "State plus county code", "Rows without a county code dropped"],
    ["nass_county_yields.yield_value", "double", "Annual survey yield", "try_cast; non-numeric dropped"],
    ["us_counties.latitude, longitude", "double", "County centre point", "Used for station distance"],
    ["county_year_station.distance_km", "double", "Distance to the usable station used", "At most 30 km"],
    ["county_year_weather_features.season_prcp_mm", "double", "April–September rain", "One station per county-year"],
    ["county_year_weather_features.min_30d_prcp_mm", "double", "Driest 30-day rain total", "Window needs at least 27 days"],
    ["county_year_weather_features.days_tmax_gt30, gt35", "int", "July–August days above 30 or 35 °C", "At most 62"],
    ["county_year_dry_spell.longest_dry_spell_days", "int", "Longest run of days under 1 mm", "At most 183"],
    ["county_yield_trend.trend_yield, is_loss", "double, bool", "Linear trend; loss if yield < 85% of it", "At least 15 yield years"],
    ["trigger_county_year.trig", "bool", "Trigger paid in that county-year", "At least 12 matched years; pay rate ≤ 40%"],
    ["premium_county.premium_rate", "double", "Average payout share × 1.25", "Payout is 25% of sum insured"],
], [2.35, 0.7, 1.85, 1.6])

app_head("Appendix C. Gap matrix: individual ratings")
app_text("Before: Checkpoint 1, 27 October, from resume evidence (provisional). After: not rated per skill (n/r); see the overall scores below. Columns: A = Ashish, P = Prashanth, S = Shwetha, I = Ishwarya, R = Reva.")
BEFORE = [("Big data and MPP", "0 0 0 0 0"), ("AWS data services", "0 0 0 0 0"), ("Test automation", "0 1 0 0 0"), ("ETL pipelines", "1 0 1 1 0"),
          ("Modelling and warehousing", "1 1 1 1 0"), ("Python", "2 2 0 2 1"), ("Hadoop, Hive, Spark, EMR", "0 0 0 0 0"), ("ETL tool", "0 0 0 0 0"),
          ("SQL", "2 1 2 2 2"), ("Stakeholders and explaining", "2 2 2 3 3")]
for (name, s), g in zip(BEFORE, GAPS):
    vals = list(map(int, s.split()))
    assert f"{sum(vals)/5:.1f}" == g[2], name
    assert f"{(2 if g[1]=='Must' else 1)*(3-sum(vals)/5):.1f}" == g[3], name
app_table([["Skill", "A", "P", "S", "I", "R", "A after", "P after", "S after", "I after", "R after"]] +
          [[n] + s.split() + ["n/r"] * 5 for n, s in BEFORE],
          [1.85] + [0.28] * 5 + [0.65] * 5)

app_text("Overall after-project scores, one per member, reported as agreed unanimously by the team (2 December 2026):")
app_table([["Member", "Ashish", "Prashanth", "Shwetha", "Ishwarya", "Reva", "Team mean"],
           ["Overall after-score (0–3)", "2.8", "3.0", "3.0", "2.6", "2.6", "2.8"]], [1.8, 0.65, 0.75, 0.65, 0.7, 0.55, 0.8])
app_text("These are the team’s overall judgements, not per-skill ratings, and no per-skill evidence under the Section 2.2 rule was recorded. They are not used to compute gap scores. The project did not use an ETL tool, Redshift, Glue or a unit-test framework.")

app_head("Appendix D. Learning log")
app_text("The five entries in Section 8 are the ones recorded in the repository history and this final review. Two further constraints shaped the work: notebooks 06–08 stayed uncommitted for several days before the first job run, and the Free Edition daily quota made us filter early and partition by year.")

app_head("Appendix E. README: rerun from a clean workspace")
app_text(f"Clone {REPO} into a Databricks Git folder. On serverless compute, run notebooks 00 to 15 in databricks/ in numeric order (01–03 download the public files), then python databricks/dashboard/build_dashboard.py --deploy. Notebook 15 must report 46 of 46 checks. Then run python docs/final/sensitivity_holdout.py for the held-out results.")

app_head("Appendix F. Notebooks and job runs")
app_text(f"Executable sources: {REPO}/tree/main/databricks ; .ipynb exports: {REPO}/tree/main/notebooks_ipynb . Job runs: 39815730124059 (16 November, nb 06–15; nb 14 failed), 995256526456964 (16 November, nb 07–09, 11 and 13–15, succeeded), 629608201030392 (India pilot 19–22, success). Figures: {FIGMA_URL} .")
app_text("Screenshots from the Databricks workspace, taken 2 December 2026; user email addresses are cropped or blanked.")
for name, width, label in [
    ("ev_job_rerun.png", 6.2, "Figure E1. Job run 995256526456964: the rerun after the fix, all tasks succeeded"),
    ("ev_job_first.png", 6.2, "Figure E2. Job run 39815730124059: first run of notebooks 06–15, notebook 14 failed"),
    ("ev_validation.png", 5.6, "Figure E3. Notebook 15 output: 46 of 46 checks passed (test automation, partly)"),
    ("ev_pyspark.png", 5.6, "Figure E4. Notebook 08: broadcast join and rolling window over ghcn_daily (big data)"),
    ("ev_s3_ingest.png", 5.2, "Figure E5. Notebook 01: reading the public AWS S3 bucket into a Unity Catalog Volume (AWS, partly)"),
    ("ev_catalog.png", 2.8, "Figure E6. Unity Catalog schema workspace.default and its tables (data modelling)"),
]:
    pic = picture_after(cur, os.path.join(FIGS, name), width, label)
    cap = caption(pic._p, label); cur = cap._p

app_head("Appendix G. Held-out and later-years results")
S = json.load(open(os.path.join(HERE, "sensitivity_holdout.json")))
NAMES = {"17": "Illinois", "18": "Indiana", "19": "Iowa", "27": "Minnesota", "31": "Nebraska"}
IDX = {"season_prcp_low": "season rain", "min30_prcp_low": "driest 30 days", "heat_gt30_high": "days > 30 °C", "heat_gt35_high": "days > 35 °C"}
pc = lambda v: f"{100*v:.0f}%"
rows = [["State, crop", "Trigger (pay rate)", "In-sample miss (loss n)", "Held out: miss / false alarm (loss n)", "Random miss (held out)", "Without 2012 (n)", "2016–25 missed of losses", "2016–25 random miss"]]
for crop in ("corn", "soybeans"):
    for code in NAMES:
        r = S[f"{code}_{crop}"]
        rows.append([f"{NAMES[code]}, {crop}", f"{IDX[r['index']]} ({pc(r['freq'])})", f"{pc(r['insample'])} ({r['loss']})",
                     f"{pc(r['nested'])} / {pc(r['nested_fa'])} ({r['nested_loss']})", pc(1 - r["nested_pay"]), f"{pc(r['ex2012_miss'])} ({r['ex2012_loss']})",
                     f"{r['fwd_missed']} of {r['fwd_loss']} ({pc(r['fwd_miss'])})", pc(1 - r["fwd_pay"])])
app_table(rows, [1.1, 1.15, 0.7, 0.8, 0.6, 0.7, 0.85, 0.6], size=7.5)
app_text("Held out = for each year, trigger and county thresholds are chosen without it. 2016–25 = the full-data trigger with thresholds from 2000–2015. Both drop county triggers that paid in over 40% of the years used to set them, so they score fewer losses than in-sample. In both, the yield trend uses all years. Miss = loss county-years with no payout. Source: county_year_weather_features, county_year_dry_spell, county_yield_trend; script and JSON output in docs/final/.", 8.5)

app_head("Appendix H. Dashboards: what each page shows and why it matters")
app_text(f"Published dashboard (Databricks sign-in needed): {DASH_URL} . It reads only the notebook 14 views. Its miss rates are in-sample; findings F1 and F2 replace them for decisions.")
for text in [
    "1. **Where the trigger fails farmers:** county miss-rate and station-coverage maps with a worst-county table. Impact: shows where a farmer is most likely to go unpaid and where data is too thin to sell.",
    "2. **Which trigger works:** miss rate by index and pay rate, misses against false alarms, and distance effects. Impact: narrows the trigger to offer in each state.",
    "3. **What cover costs:** premium map, rate distribution and county table. Impact: the median premium is 8.5% of the sum insured for corn (USD 62.04 per acre) and 9.1% for soybeans (USD 48.95), at illustrative prices of USD 4.50 and 11.00 a bushel.",
    "4. **How bad a year can get:** payout against premium by year. Impact: in 2012, corn payouts reached 2.70 times that year’s premium (soybeans 2.51), or 2.92 times an average year’s premium (soybeans 2.81), which sizes the reserve. The 0.79 long-run loss ratio follows from pricing at burn cost plus 25%, so it is not evidence of profit.",
]:
    app_text(text)
app_text("Screenshots were taken on 24 November 2026 with the corn filter.")
for name, label in [("fig_dash_p12.png", "Figure H1. Pages 1 and 2: where triggers fail; which trigger works"), ("fig_dash_p34.png", "Figure H2. Pages 3 and 4: cost of cover; how bad a year can get")]:
    pic = picture_after(cur, os.path.join(DASH, name), 6.4, label)
    cap = caption(pic._p, label); cur = cap._p
app_text("**PARIS dashboard (added 2 December).** docs/dashboard/insights_dashboard.html in the repository is a single offline page with insurer and farmer views, for the US Corn Belt and the India pilot. It shows premium and season term, held-out miss rates, payouts year by year, a county map and picker, worst-year exposure and a premium calculator. Its Gold-table export (export_paris_data.py) checks itself against the published figures. Impact: a decision-maker can read in-sample and held-out basis risk side by side without a Databricks sign-in.")
pic = picture_after(cur, os.path.join(FIGS, "paris_dashboard.png"), 5.2, "PARIS dashboard, insurer view: corn premium, season timeline and held-out miss rates by state")
cap = caption(pic._p, "Figure H3. PARIS insurer view, US corn: premium terms and held-out basis risk by state (screenshot, 2 December 2026)"); cur = cap._p
app_text(f"**Slide deck.** The 10-slide presentation is also in Figma Slides: {SLIDES_URL} (access as set by the file owner). Photo credits and licences are on each slide and in docs/final/photos/credits.json.")

# ---------------------------------------------------------------- references (numbered by first citation)
set_p(109, "References")
drop(110)
ref_slots = list(range(111, 127))
proto = copy.deepcopy(E[111])
anchor = E[109]
for i in ref_slots:
    body.remove(E[i])
for key in cited:
    el = copy.deepcopy(proto); anchor.addnext(el); anchor = el
    p = Paragraph(el, doc._body); clear(p); runs(p, REFS[key], size=9.5); spacing(p, 0, 2)

# ---------------------------------------------------------------- remove template instructions and checklist
drop(*range(0, 13))
drop(*range(129, 139))

cp = doc.core_properties
cp.author, cp.last_modified_by = "Team T04", "Team T04"
cp.title = "T04 Final Report: weather-triggered crop cover, basis risk and pricing"
cp.subject, cp.comments, cp.keywords = "ABDA Skill-Gap Capstone", "", ""
cp.language = "en-GB"
doc.save(OUT)

unused = [k for k in REFS if k not in cited]
print("saved", OUT)
print("abstract words", words, "| refs cited", len(cited), "| unused", unused)
