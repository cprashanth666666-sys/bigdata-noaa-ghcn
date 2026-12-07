"""Fill the course's 10-slide final-presentation template for Team 4.

Usage: python build_deck.py <Final_Presentation_Template.pptx> <figures_dir>
Writes T04_Final_Presentation.pptx next to this file. Text is replaced run by run so
the template's fonts, colours and citation links are kept. Yellow highlight marks
facts only the team can supply.
"""
import copy, os, sys

from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Emu

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE, FIGS = sys.argv[1], sys.argv[2]
OUT = os.environ.get("DECK_OUT") or os.path.join(HERE, "T04_Final_Presentation.pptx")
REPO = "https://github.com/cprashanth666666-sys/bigdata-noaa-ghcn"
DASH = "https://dbc-d4bd1829-d2ae.cloud.databricks.com/dashboardsv3/01f1e7efb8d312aa9a04c3e417b618b0/published"
POSTING = "https://amazon.jobs/en/jobs/10582732/data-engineer-i"

prs = Presentation(TEMPLATE)
slides = list(prs.slides)


def shape(si, name):
    found = [s for s in slides[si - 1].shapes if s.name == name]
    assert len(found) == 1, (si, name, len(found))
    return found[0]


def highlight(r):
    rpr = r.find(qn("a:rPr"))
    hl = rpr.makeelement(qn("a:highlight"), {})
    clr = hl.makeelement(qn("a:srgbClr"), {"val": "FFE866"}); hl.append(clr)
    # schema order: ln, fill, effects, highlight, underline, latin ...
    after = [c for c in rpr if c.tag in (qn("a:ln"), qn("a:solidFill"), qn("a:noFill"), qn("a:effectLst"))]
    rpr.insert(len(after), hl)
    fill = rpr.find(qn("a:solidFill"))
    if fill is not None:                       # dark text stays readable on yellow
        rpr.remove(fill)
    fill = rpr.makeelement(qn("a:solidFill"), {})
    fill.append(fill.makeelement(qn("a:srgbClr"), {"val": "221B15"}))
    rpr.insert(0 if rpr.find(qn("a:ln")) is None else 1, fill)


def write_para(par, segments):
    """segments: str, or (text, template_run_index[, 'hl' | url])."""
    protos = [copy.deepcopy(r) for r in par._p.findall(qn("a:r"))]
    assert protos, "paragraph has no run to copy formatting from"
    for child in list(par._p):
        if child.tag in (qn("a:r"), qn("a:br"), qn("a:fld")):
            par._p.remove(child)
    end = par._p.find(qn("a:endParaRPr"))
    if isinstance(segments, str):
        segments = [(segments, 0)]
    for seg in segments:
        text, idx = seg[0], seg[1]
        extra = seg[2] if len(seg) > 2 else None
        r = copy.deepcopy(protos[idx])
        r.find(qn("a:t")).text = text
        if end is not None:
            end.addprevious(r)
        else:
            par._p.append(r)
        if extra == "hl":
            highlight(r)
        elif extra:
            from pptx.text.text import _Run
            _Run(r, par).hyperlink.address = extra


def put(si, name, *paras):
    tf = shape(si, name).text_frame
    assert len(paras) == len(tf.paragraphs), (si, name, len(tf.paragraphs))
    for p, segs in zip(tf.paragraphs, paras):
        write_para(p, segs)


def table(si, rows):
    t = shape(si, "Table 0").table
    assert len(rows) == len(t.rows), (si, len(t.rows))
    proto = None
    for row, vals in zip(t.rows, rows):
        for j, (cell, v) in enumerate(zip(row.cells, vals)):
            p = cell.text_frame.paragraphs[0]
            if not p._p.findall(qn("a:r")):
                if v == "":
                    continue
                r = copy.deepcopy(proto)
                end = p._p.find(qn("a:endParaRPr"))
                end.addprevious(r) if end is not None else p._p.append(r)
            if isinstance(v, tuple):
                write_para(p, [(v[0], 0, v[1])])
            else:
                write_para(p, v)
            if proto is None and row is not t.rows[0]:
                proto = copy.deepcopy(p._p.findall(qn("a:r"))[0])


def notes(si, text):
    slides[si - 1].notes_slide.notes_text_frame.text = text


def size(si, name, points):
    for p in shape(si, name).text_frame.paragraphs:
        for r in p._p.findall(qn("a:r")):
            r.find(qn("a:rPr")).set("sz", str(int(points * 100)))


# ------------------------------------------------------------------ 1 title
put(1, "Text 1", "Where weather-triggered crop cover can safely be piloted")
put(1, "Text 5", [("Team 4 (T04) · Target role: Data Engineer I, Amazon · ", 0), ("XIME Bengaluru", 1)])
members = [("Text 7", "Text 8", "Ashish Kumar Shrivastava, BA05010"), ("Text 10", "Text 11", "C. Prashanth, BA05015"),
           ("Text 13", "Text 14", "Ishwarya Lakshmi V, BA05023"), ("Text 16", "Text 17", "Reva Pradeep, BA05047"),
           ("Text 19", "Text 20", "Shwetha Shyam Mathew, BA05054")]
ROLES = ["Governance Guardian and developer", "Project Captain", "Data Wrangler", "Analyst", "Storyteller"]
for (name_box, role_box, who), role in zip(members, ROLES):
    put(1, name_box, who)
    put(1, role_box, role)
for extra in ("Shape 21", "Text 22", "Text 23", "Text 24"):  # five members, not six; no date or venue line
    el = shape(1, extra)._element
    el.getparent().remove(el)
notes(1, "Suggested speaker: C. Prashanth (team to confirm), 30 seconds. We are Team 4. Our client brief is Amazon's Data Engineer I role. "
         "The business problem: which weather trigger an insurer can safely sell to Corn Belt corn farmers. Introduce each member with their course role. "
         "These slides support the 10-minute demo; switch to the live dashboard on slide 7. Every member speaks at least once.")

# ------------------------------------------------------------------ 2 brief
put(2, "Text 1", "The client brief: Data Engineer I at Amazon")
put(2, "Text 4", [("Level and location:", 0), (" 1+ years basic · Bengaluru", 1)])
put(2, "Text 5", [("Source:", 0), (" ", 1), ("amazon.jobs, job 10582732", 2, POSTING), (", accessed 27 Oct 2026", 3)])
put(2, "Text 6", [("Must-have:", 0), (" SQL, scripting, modelling and ETL, big data, AWS, testing", 1)])
put(2, "Text 7", [("Nice-to-have:", 0), (" Spark, Hadoop, Hive or EMR; an ETL tool", 1)])
put(2, "Text 8", "Business skills: gather needs; explain simply. Copied by hand; source in Appendix A.")
put(2, "Text 11", "Before each season, a product head picks which weather trigger to sell, where, and at what price.")
tf = shape(2, "Text 13").text_frame
for p, q in zip(tf.paragraphs, ["Which posting skills show our largest gaps?", "How often do weather triggers miss crop losses?", "Did the build shrink our top-three gaps?"]):
    write_para(p, q)
notes(2, "Suggested speaker: C. Prashanth (team to confirm), about 1 minute. The posting is entry level, from Amazon's own careers site, and names SQL, scripting, data modelling, ETL, big data and AWS; Spark is preferred. "
         "It asks for 1+ years of data engineering experience, which none of us has; say so. It also asks for business skills: gathering requirements and explaining to non-technical customers. "
         "Parametric insurance pays when a weather value crosses a threshold. Its weakness is basis risk: a loss with no payout, or a payout with no loss.\n"
         "Posting: " + POSTING + "\nDebortoli et al., 2014, https://doi.org/10.1007/s12599-014-0344-2; Gardiner et al., 2018, https://doi.org/10.1080/08874417.2017.1289354")

# ------------------------------------------------------------------ 3 gaps
put(3, "Text 1", "Top gaps: big data, AWS and test automation")
table(3, [["Skill in the ad", "Type", "Team avg", "Gap score"],
          ["Big data / MPP · top 3", "Must", "0.0", "6.0"],
          ["AWS data services · top 3", "Must", "0.0", "6.0"],
          ["Test automation · top 3", "Must", "0.2", "5.6"],
          ["Building ETL pipelines", "Must", "0.6", "4.8"],
          ["Data modelling, warehousing", "Must", "0.8", "4.4"],
          ["All 10 skills are in the report", "", "", ""]])
put(3, "Text 7", "Honesty rule: a 3 needs a cell the member can explain.")
notes(3, "Suggested speaker: Shwetha Shyam Mathew (team to confirm), about 1 minute. These ratings were taken at Checkpoint 1, 27 October, before the build. They come from each member's resume evidence and are provisional until each member confirms. "
         "Check: big data and AWS, 2 x (3 - 0.0) = 6.0; test automation, 2 x (3 - 0.2) = 5.6; the average of the three is 5.87. "
         "Databricks covers a cloud platform in general, but not AWS Glue or Redshift, which we did not use. A large gap is not penalised.")

# ------------------------------------------------------------------ 4 design and data
put(4, "Text 1", "We built a pipeline, then stress-tested its answers")
put(4, "Text 9", "Decision, data, checks")
put(4, "Text 21", "Quality, held-out tests")
put(4, "Text 28", [("NOAA weather, USDA yields, ", 0), ("AWS registry", 1, "https://registry.opendata.aws/noaa-ghcn/")])
put(4, "Text 31", [("", 0), ("CC0 1.0", 1, "https://creativecommons.org/publicdomain/zero/1.0/"), ("; US government works", 2)])
put(4, "Text 34", "476 M weather rows, 2000–2025")
put(4, "Text 37", "One station, day and weather element")
for box in ("Text 28", "Text 31", "Text 34", "Text 37"):
    size(4, box, 13)
notes(4, "Suggested speaker: Shwetha Shyam Mathew (team to confirm), about 1 minute. Design science: identify, define, build, demonstrate, evaluate, communicate (Peffers et al., 2007; Hevner et al., 2004). "
         "Evaluate means data-quality checks plus two tests we added at the end: each year held out, and thresholds set on 2000-2015 scored on 2016-2025. After-project skills were not re-rated one by one. "
         "Data: NOAA GHCN-Daily, 476,111,232 station-element-day rows, CC0 1.0; USDA NASS crops file, 23,948,579 rows; US Census county gazetteer.\n"
         "https://registry.opendata.aws/noaa-ghcn/")

# ------------------------------------------------------------------ 5 pipeline
put(5, "Text 4", "Public files")
put(5, "Text 5", "NOAA (AWS S3), NASS, Census into Volumes")
put(5, "Text 6", "/Volumes/…")
put(5, "Text 10", "476 M weather rows in Delta")
put(5, "Text 11", "Gap: big data")
put(5, "Text 15", "Flags out; 90% complete; ≤ 30 km")
put(5, "Text 16", "Gap: ETL")
put(5, "Text 20", "Trigger scores and premiums by county")
put(5, "Text 21", "Gap: modelling")
put(5, "Text 25", "4 pages on 8 gold views")
put(5, "Text 26", "Gap: explaining")
put(5, "Text 29", "pipeline_validation: 46 of 46 checks passed, 16 Nov. dq_report logs null rates and quality flags.")
put(5, "Text 32", [("Notebooks 06→15 ran as a Databricks job; nb 14 failed once, then a rerun of 07–09, 11, 13–15 passed. Code and README: ", 0), ("GitHub repo", 1, REPO)])
notes(5, "Suggested speaker: Reva Pradeep (team to confirm), about 1.5 minutes. Raw: notebooks 01 and 03 read NOAA yearly files from the public S3 bucket; 02 fetches NASS and Census; all land in the Volumes bigdata and agri_yield. "
         "Bronze: ghcn_daily and nass_crops_raw as published. Silver: nass_county_yields, station_year_quality, county_year_station; a station-year needs 90% of April-September days; nearest usable station within 30 km. "
         "Gold: season rain, driest 30 days, heat days, dry spell; loss = yield below 85% of the county trend; five indices at five pay rates; premiums. Dashboard: eight views, four pages. "
         "AWS gap: only partly practised (public S3 reads). Free Edition limit: serverless only with a daily quota, so we filter early and partition by year. "
         "https://docs.databricks.com/aws/en/getting-started/free-edition-limitations\nCode: " + REPO)

# ------------------------------------------------------------------ 6 quality
put(6, "Text 1", "99.74% of weather rows pass QC; 46 of 46 checks pass")
put(6, "Text 3", "476.1 M")
put(6, "Text 6", "474.9 M")
put(6, "Text 7", "Weather rows with no NOAA flag (99.74%)")
put(6, "Text 9", "46 / 46")
put(6, "Text 10", "Pipeline checks passed, 16 Nov 2026")
table(6, [["Dimension", "Rule", "Failing rows", "What we did"],
          ["Completeness", "Station-year has ≥ 90% of season days", "444,770 of 592,992", "Station-year not used"],
          ["Validity", "No NOAA flag; yield is a number", "1,242,172 weather; 105 yields", "Filtered out"],
          ["Uniqueness", "One station per county-year", "0 of 55,388", "None needed"],
          ["Consistency", "Hit, miss, false-alarm counts add up", "0 of 13,159", "None needed"]])
notes(6, "Suggested speaker: Reva Pradeep (team to confirm), about 1 minute. 476,111,232 weather rows loaded; 1,242,172 carry a NOAA quality flag and are filtered out, leaving 474,869,060, or 99.74%. No value is null. "
         "The stricter filter is completeness: only 148,222 of 592,992 US station-years, 25.0%, meet the 90% rule, so some counties use a farther station or none. "
         "Yields: of 2,219,444 annual county survey rows, 105 were not numbers. Timeliness: weather covers 2000-2025. Quality dimensions: Wang and Strong, 1996.")

# ------------------------------------------------------------------ 7 findings
put(7, "Text 1", "Only Iowa and Nebraska clearly beat chance in both tests")
box = shape(7, "Shape 2")
title = shape(7, "Text 3")
title.left, title.top, title.width, title.height = box.left + 120000, box.top + 90000, box.width - 240000, 300000
put(7, "Text 3", "Corn: share of loss county-years with no payout, 2000–2025")
pic_w = box.width - 240000
pic_h = int(pic_w * 420 / 1000)
pic = slides[6].shapes.add_picture(os.path.join(FIGS, "c_corn.png"), box.left + 120000, box.top + 430000, pic_w, pic_h)
pic._element.nvPicPr.cNvPr.set("descr", "Corn miss rates by state. Held out: Illinois 18%, Indiana 45%, Iowa 30%, Nebraska 26%, Minnesota 72%; random triggers miss 70 to 81%.")
link = shape(7, "Text 4")
link.left, link.top, link.width, link.height = box.left + 120000, box.top + box.height - 290000, box.width - 240000, 240000
put(7, "Text 4", [("Open the live dashboard (Databricks sign-in)", 0, DASH)])
assert box.top + 430000 + pic_h <= link.top, "chart overlaps link"
put(7, "Text 6", [("F1 ·", 0), (" Held out: IA 30%, NE 26% missed", 1)])
put(7, "Text 7", "Random would miss 76% and 70%")
put(7, "Text 9", [("F2 ·", 0), (" 2016–25: IA 59%, NE 24% missed", 1)])
put(7, "Text 10", "Random 90%, 72%. IL 6 of 7, IN 3 of 3 missed")
put(7, "Text 12", [("F3 ·", 0), (" Far stations hurt rain cover", 1)])
put(7, "Text 13", "20–30 km: 64% missed (36 losses)")
notes(7, "Suggested speaker: Ishwarya Lakshmi V (team to confirm), about 3 minutes including the live demo. Open the dashboard. Say first: the dashboard shows same-year (in-sample) miss rates, and this slide's chart shows what happens when that advantage is removed.\n"
         "F1, which trigger to sell: with each year held out, corn misses are IL 18%, IN 45%, IA 30%, NE 26%, MN 72%. Indiana was 11% in-sample. Caveat: holding out one year is not a forecast, and the 40% pay-rate rule leaves fewer losses to score: Iowa 119 of 145, Minnesota only 29 of 73.\n"
         "F2, would a past threshold have worked later: thresholds from 2000-2015 on 2016-2025 miss IA 10 of 17, NE 6 of 25, IL 6 of 7, IN 3 of 3, MN 10 of 17. Random: IA 90%, NE 72%, IL 92%, IN 95%, MN 77%. County triggers that paid in over 40% of 2000-2015 are left out, as in notebook 11. If asked: without that rule Iowa looks like 50% missed, because 3 losses sit in counties where the trigger pays every year. Caveat: few losses; trigger type still chosen on all years.\n"
         "F3, where not to sell: heat misses stay near 32% to 30 km; rain misses reach 64% at 20-30 km on only 36 losses; 87 of 470 counties never have a usable station within 30 km.\n"
         "Kelleher and Wagener, 2011.")

# ------------------------------------------------------------------ 8 recommendation
put(8, "Text 1", "Because the data shows Iowa and Nebraska corn triggers set on 2000–2015 miss 59% and 24% of 2016–2025 losses (random: 90%, 72%), we recommend a one-season pilot of both, with the limit that the test has only 17 and 25 losses.")
size(8, "Text 1", 28)
for box in ("Text 0", "Text 1"):          # lift eyebrow and sentence clear of the owner row
    sh = shape(8, box)
    sh.left, sh.top, sh.width, sh.height = sh.left, sh.top - Emu(640000), sh.width, sh.height + (Emu(640000) if box == "Text 1" else 0)
put(8, "Text 4", "Product head at the insurer")
put(8, "Text 7", "Misses below random; false alarms ≤ 25%")
size(8, "Text 7", 14)
put(8, "Text 10", "Direction only: more losses paid than a random trigger at equal cost")
size(8, "Text 10", 14)
notes(8, "Suggested speaker: Ashish Kumar Shrivastava (team to confirm), about 1 minute. Read the sentence exactly. Action: before the 2027 season, offer limited corn cover: in Iowa, days above 35 °C paying in the worst 20% of years; in Nebraska, April-September rain paying in the worst 25%, only with a usable station within 20 km; in both, only in counties where the trigger paid in no more than 40% of past years. "
         "No new weather-only corn sales in Illinois, Indiana or Minnesota yet. The losses are county-years. Indicative median premium: Iowa 7.8% of sum insured (USD 59.30 per acre), Nebraska 8.5% (USD 59.24), at illustrative prices. "
         "Measure: after each harvest, miss and false-alarm rates in trigger_eval_county. One season will not settle it. "
         "What would change our mind: a rerun that fits trigger and yield trend on past years only in which Iowa or Nebraska does no better than random.")

# ------------------------------------------------------------------ 9 governance
put(9, "Text 1", "Public data, no personal records; study use only")
put(9, "Text 4", [("GHCN-Daily ", 0), ("CC0 1.0", 1, "https://creativecommons.org/publicdomain/zero/1.0/"), ("; NASS, Census credited", 2)])
put(9, "Text 7", [("No personal data; withheld yields never inferred (", 0), ("DPDP Act, 2023", 1, "https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf"), (")", 2)])
put(9, "Text 10", "87 of 470 counties lack a station within 30 km")
put(9, "Text 13", "Only 25% of station-years are complete enough")
put(9, "Text 15", [("Biggest limit:", 0), (" the later-year test has only 17 (Iowa) and 25 (Nebraska) losses", 1)])
put(9, "Text 16", [("Platform:", 0), (" serverless, daily quota, non-commercial; ", 1), ("see Databricks", 2), ("", 3)])
notes(9, "Suggested speaker: Ashish Kumar Shrivastava (team to confirm), about 1 minute. Licence: GHCN-Daily CC0 1.0 with NOAA attribution requested; NASS and Census are US government works, credited. Privacy: station and county data only. "
         "Bias: counties far from stations drop out and could be left without cover; yields mix irrigated and rain-fed farms. Quality: 25.0% of station-years usable. "
         "The Checkpoint 1 record states the posting was copied by hand, not scraped, and no one contacted the company. Free Edition: one 2X-Small SQL warehouse, non-commercial use, so premiums are study results, not quotes. "
         "Gebru et al., 2021; Mehrabi et al., 2021; DPDP Act, 2023.")

# ------------------------------------------------------------------ 10 gap and lessons
put(10, "Text 1", "Team scored itself 2.6–3.0 overall; per-skill gaps not re-rated")
table(10, [["Top-3 skill", "Gap before", "Gap after", "Work as proof"],
           ["Big data / MPP", "6.0", "not rated", "PySpark, nb 05–13"],
           ["AWS data services", "6.0", "not rated", "S3 reads only, nb 01, 03"],
           ["Test automation", "5.6", "not rated", "Checks, nb 15; no unit tests"]])
put(10, "Text 4", "Casting (D) yields failed → try_cast, then drop")
put(10, "Text 5", "Same-year scores flattered → held-out tests")
put(10, "Text 8", "Past-only rerun; add unit tests")
notes(10, "Suggested speaker: C. Prashanth (team to confirm), about 1 minute, then hand over to the panel. The team agreed one overall after-score per member; the mean is 2.8 out of 3. These are not per-skill ratings, so we do not claim a gap closed. The work column is evidence to rate against. "
          "Two things that broke: serverless ANSI mode rejected a cast of “(D)”; and scoring on the years that set the thresholds made Indiana look like 11% missed when held out it is 45%. "
          "Next: refit trigger and yield trend on past years only, season by season; add unit tests; practise Glue and Redshift. Any member may be asked about any step, so each should run the notebooks on their own account.")

# footers
for si, box in [(2, "Text 14"), (3, "Text 8"), (8, "Text 11")]:
    put(si, box, "ABDA Skill-Gap Capstone · T04")
put(10, "Text 10", "ABDA Skill-Gap Capstone · T04 · Questions welcome")

cp = prs.core_properties
cp.author = cp.last_modified_by = "Team T04"
cp.title = "T04 Final Presentation: weather-triggered crop cover"
cp.comments, cp.keywords, cp.subject = "", "", "ABDA Skill-Gap Capstone"
prs.save(OUT)

import re
left = []
for i, s in enumerate(Presentation(OUT).slides, 1):
    for sh in s.shapes:
        texts = [sh.text_frame.text] if sh.has_text_frame else ([c.text for r in sh.table.rows for c in r.cells] if sh.has_table else [])
        left += [(i, sh.name, m) for t in texts for m in re.findall(r"\[[^\]]*\]", t)]
    assert "T[NN]" not in " ".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
print("saved", OUT)
print("highlighted blanks / brackets left:", left)
