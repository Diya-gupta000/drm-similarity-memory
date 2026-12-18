"""Editable packet source. Run with Python and ReportLab to regenerate the PDF."""
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

OUTPUT = Path(__file__).with_name("asi_retrieval_control_review_final.pdf")
WIDTH, HEIGHT = 612, 792
LEFT, RIGHT = 50, 562
CONTENT = RIGHT - LEFT
INK = HexColor("#182330")
MUTED = HexColor("#48596A")
ACCENT = HexColor("#08655F")
TINT = HexColor("#EAF5F2")
PALE = HexColor("#F3F6F8")
RULE = HexColor("#C8D5DB")

pdf = Canvas(str(OUTPUT), pagesize=(WIDTH, HEIGHT))
pdf.setTitle("ASI retrieval-control experiment | Review packet")
pdf.setSubject("Protocol, offline evidence, and pending reviewer decisions")


def label(text, x, y, size=10, font="Helvetica", color=INK):
    pdf.setFillColor(color)
    pdf.setFont(font, size)
    pdf.drawString(x, y, text)


def paragraph(text, top, x=LEFT, width=CONTENT, size=11, leading=15, color=INK, align=0):
    style = ParagraphStyle("body", fontName="Helvetica", fontSize=size, leading=leading,
                           textColor=color, alignment=align)
    item = Paragraph(text, style)
    _, height = item.wrap(width, HEIGHT)
    item.drawOn(pdf, x, top - height)
    return top - height


def block(title, text, top):
    label(title, LEFT, top - 12, 13, "Helvetica-Bold")
    return paragraph(text, top - 21)


def line(x0, y0, x1, y1, color=RULE, stroke=0.7):
    pdf.setStrokeColor(color)
    pdf.setLineWidth(stroke)
    pdf.line(x0, y0, x1, y1)


def band(x, y, width, height, color=PALE):
    pdf.setFillColor(color)
    pdf.roundRect(x, y, width, height, 7, fill=1, stroke=0)


def page_header(tag, title, subtitle):
    label("ADVANCED SCIENCE INVESTIGATIONS", LEFT, 752, 9, "Helvetica-Bold", ACCENT)
    label(tag, LEFT, 725, 10, "Helvetica-Bold", MUTED)
    label(title, LEFT, 691, 28, "Helvetica-Bold")
    paragraph(subtitle, 675, size=10.5, leading=14, color=MUTED)


def footer(page):
    line(LEFT, 43, RIGHT, 43)
    label("ASI  /  RETRIEVAL CONTROL  /  REVIEW COPY", LEFT, 25, 8, "Helvetica-Bold", MUTED)
    label(f"{page} / 4", RIGHT - 19, 25, 8, "Helvetica-Bold", MUTED)
    pdf.showPage()


page_header("01  EXPERIMENT", "Retrieval-control review packet",
            "The Geometry of Memory  |  Research team: Phoebe Song and Diya Gupta")
label("Mentor: Dr. Tory Johnson  |  November 18, 2026", LEFT, 651, 9.5, color=MUTED)
band(LEFT, 614, CONTENT, 29, TINT)
label("CONDITIONAL GO", LEFT + 12, 624, 10, "Helvetica-Bold", ACCENT)
label("Offline checks passed. Probe and collection decisions are pending.", LEFT + 123, 624, 10)

block("What the model sees and answers",
      "We give Nemotron 3.5 Lightning 30B A3B a bounded document of seeded random digits "
      "with one tagged label and code. The question comes after the document. Each call starts fresh, "
      "and the expected answer stays outside the request.", 605)

band(LEFT, 465, CONTENT, 69)
label("ONE RECORD IN THE DOCUMENT", LEFT + 12, 515, 8.5, "Helvetica-Bold", ACCENT)
label("<record>M6H2P1 E6F6P4</record>", LEFT + 12, 497, 11, "Courier")
label("Present: ask for M6H2P1  /  E6F6P4", LEFT + 12, 479, 10)
label("Absent: ask for N2U1H7  /  NOT FOUND", LEFT + 252, 479, 10)

label("Five positions for the opening of the record", LEFT, 441, 13, "Helvetica-Bold")
start, end, mid = LEFT + 11, RIGHT - 115, 402
line(start, mid, end, mid, RULE, 4)
for depth in (10, 30, 50, 70, 90):
    x = start + (end - start) * depth / 100
    pdf.setFillColor(ACCENT)
    pdf.circle(x, mid, 4, stroke=0, fill=1)
    paragraph(f"{depth}%", 424, x=x - 18, width=36, size=9, leading=11, align=TA_CENTER)
line(end + 5, mid, end + 24, mid, ACCENT, 1)
line(end + 20, mid + 3, end + 24, mid, ACCENT, 1)
line(end + 20, mid - 3, end + 24, mid, ACCENT, 1)
label("Final query", end + 32, mid - 3, 9, "Helvetica-Bold", ACCENT)
paragraph("Each document contains one record at one marked position. Percentages refer to document tokens.",
          384, size=9.5, leading=12, color=MUTED)

block("60 experimental calls",
      "We use <b>2 document lengths × 5 positions × 3 seed blocks = 30 documents</b>. "
      "At 128K and 512K tokens, we ask one present and one absent question per document, for "
      "<b>30 present and 30 absent calls</b> before retries. We retain the seeded request order.", 359)

block("Two separate technical probes",
      "We plan one 128,000-token and one 512,000-token probe, with rendered inputs of "
      "<b>128,101</b> and <b>512,101</b> tokens. The exact model ID is "
      "<font face='Courier' size='9'>nvidia/nemotron-3.5-lightning-30b-a3b</font>. "
      "Both use temperature 0, top-p 1, seed 20261103, an eight-token limit, no streaming, and thinking disabled.",
      279)
paragraph("With authorization, we will send the 128K probe first and advance only if it passes. "
          "Both must return the exact model and token count, a successful HTTP response, a normal stop, "
          "and a well-formed answer within eight output tokens, with no truncation indication. "
          "The technical gate checks answer format. Exact-answer correctness is an experimental outcome.",
          178)
paragraph("Estimated input before retries: 19,206,060 tokens for the baseline and 640,202 for the probes. "
          "Account limits and costs remain unverified. No requests have been sent.", 105, size=9, leading=11, color=MUTED)
paragraph("Source files  ·  protocol.md  /  document_manifest.csv  /  proposed_trials.csv  /  "
          "pre_collection_2026-11-18/technical_probes.md", 75, size=8.5, leading=11, color=MUTED)
footer(1)


page_header("02  EVIDENCE AND INTERPRETATION", "Offline checks and scoring",
            "We prepared the experiment and tested its scoring on simulated replies.")
for x, number, detail in (
    (LEFT, "30", "documents validated"),
    (LEFT + 173, "60", "prompts reproduced"),
    (LEFT + 346, "18", "simulated tests passed"),
):
    band(x, 573, 166, 72, TINT)
    label(number, x + 13, 602, 27, "Helvetica-Bold", ACCENT)
    label(detail, x + 13, 584, 10, "Helvetica-Bold")
paragraph("A separate automated replay matched the document, payload, and rendered-prompt hashes. "
          "It checked exact lengths, offsets, label presence and absence, and expected answers. "
          "The scoped audit found zero collisions. All target answers fit the eight-token local limit. The hosted service remains unverified.",
          559)

label("Proposed scoring for replies that complete normally", LEFT, 489, 13, "Helvetica-Bold")
band(LEFT, 461, CONTENT, 23)
for text, x in (("Query", LEFT + 10), ("Correct answer", LEFT + 103), ("Other well-formed reply", LEFT + 266)):
    label(text, x, 469, 9.5, "Helvetica-Bold")
for y, query, right, other in ((445, "Present", "Exact inserted code", "NOT FOUND = miss. Other code = wrong."),
                               (422, "Absent", "Exactly NOT FOUND", "Any code = false alarm.")):
    for text, x in ((query, LEFT + 10), (right, LEFT + 103), (other, LEFT + 266)):
        label(text, x, y, 10)
    line(LEFT, y - 8, RIGHT, y - 8)
paragraph("We trim outer whitespace and preserve case. Codes must alternate three uppercase ASCII letters "
          "with three digits. Empty or malformed normal replies count as incorrect. Infrastructure errors, "
          "integrity failures and abnormal or output-limit stops are tracked separately. We report accuracy "
          "among technically completed calls and exact successes out of all planned calls, separately for "
          "each query type. We allow one identical retry only for eligible transient failures.",
          398)

block("What we can learn",
      "We can compare exact lookup and absent-label rejection across the tested lengths and positions. "
      "We will show all five positions and each seed, and describe any middle dip without making "
      "statistical significance claims.", 303)
block("What limits our interpretation",
      "<b>Three seed blocks and fixed label roles.</b> One reply changes a three-trial cell by 33 percentage points. "
      "Label and code identities are tied to seed.<br/>"
      "<b>One conspicuous record in digits.</b> Copying the only code could pass the present call. "
      "Absent calls help expose this behavior. Choosing among competing records requires another test.<br/>"
      "<b>Position and query distance change together.</b> A pattern cannot isolate their effects or establish "
      "why the model accepted absent related words in our earlier DRM false-memory task. Literal lookup and word recognition place "
      "different demands on the model.", 220)
paragraph("Source files  ·  final_review_2026-11-18/{scientific_review, scoring_specification, offline_validation}.md  /  "
          "pre_collection_2026-11-18/{README.md, test_results.txt}", 75, size=8.5, leading=11, color=MUTED)
footer(2)


page_header("03  REVIEWER DECISIONS", "Approval checklist",
            "Please select one option per item and record any conditions or requested changes.")
paragraph("Before the probes, we will verify account and transport limits and secure response logging. "
          "Before the full run, both probes must pass and our team must record the release decision.",
          648)

items = [
    ("protocol", "Frozen 60-call experimental protocol"),
    ("scoring", "Exact-match scoring and retry rules"),
    ("probes", "Authorization for the two technical probes"),
    ("collection", "Authorization for full collection if both probes pass"),
]

for index, (key, name) in enumerate((("diya", "Diya Gupta"), ("tory", "Dr. Tory Johnson"))):
    top = 595 - index * 247
    band(LEFT, top - 27, CONTENT, 27, TINT)
    label(name, LEFT + 10, top - 17, 12, "Helvetica-Bold", ACCENT)
    label("Date", RIGHT - 125, top - 17, 9, "Helvetica-Bold", MUTED)
    pdf.acroForm.textfield(name=f"{key}_date", tooltip=f"{name} review date", x=RIGHT - 98,
                           y=top - 22, width=87, height=17, borderColor=RULE, fillColor=white,
                           textColor=INK, fontSize=10, borderWidth=0.7, maxlen=24)
    label("YES", LEFT + 369, top - 43, 8.5, "Helvetica-Bold", MUTED)
    label("CHANGES NEEDED", LEFT + 421, top - 43, 8.5, "Helvetica-Bold", MUTED)
    for row, (item, description) in enumerate(items):
        y = top - 66 - row * 23
        line(LEFT, y - 7, RIGHT, y - 7)
        label(description, LEFT + 10, y, 10)
        for choice, x, title in (("yes", LEFT + 372, "YES"),
                                 ("changes", LEFT + 456, "CHANGES NEEDED")):
            pdf.acroForm.checkbox(name=f"{key}_{item}_{choice}", tooltip=f"{name}: {description} - {title}",
                                  x=x, y=y - 2, size=11, checked=False, fillColor=white,
                                  borderColor=MUTED, textColor=ACCENT, borderWidth=0.8, fieldFlags="")
    label("Comments, conditions, or decision", LEFT + 10, top - 155, 9, "Helvetica-Bold", MUTED)
    pdf.acroForm.textfield(name=f"{key}_comments", tooltip=f"{name} comments, conditions, or decision",
                           x=LEFT + 10, y=top - 203, width=CONTENT - 20, height=38,
                           borderColor=RULE, fillColor=white, textColor=INK, fontSize=10,
                           borderWidth=0.7, maxlen=600, fieldFlags="multiline")
    label("Signature or recorded decision", LEFT + 10, top - 224, 9, "Helvetica-Bold", MUTED)
    pdf.acroForm.textfield(name=f"{key}_decision", tooltip=f"{name} signature or recorded decision",
                           x=LEFT + 169, y=top - 229, width=CONTENT - 179, height=16,
                           borderColor=RULE, fillColor=white, textColor=INK, fontSize=9,
                           borderWidth=0.7, maxlen=100)

paragraph("We prepared this packet with AI assistance. Validation counts come from automated offline checks. "
          "Reviewer decisions are blank. <br/>Source file  ·  pre_collection_2026-11-18/approval_checklist.md",
          110, size=8.5, leading=11, color=MUTED)
footer(3)


page_header("04  RESEARCH-TEAM RECOMMENDATIONS", "Recommendation and release gates",
            "We recommend starting with the original one-record baseline after the steps below.")
band(LEFT, 580, CONTENT, 67, TINT)
label("CONDITIONAL GO", LEFT + 12, 625, 12, "Helvetica-Bold", ACCENT)
paragraph("Suitable for an exploratory 60-call baseline. All offline scientific design and stimulus checks "
          "within the scope of this pilot passed. The hosted checks and approval are pending.",
          615, x=LEFT + 12, width=CONTENT - 24, size=10.5, leading=14)

label("Before we collect any experimental data", LEFT, 549, 13, "Helvetica-Bold")
gates = [
    ("Document final team approval", "Record adoption of the frozen protocol, settings and scoring rules."),
    ("Confirm NVIDIA account limits", "Check quota, costs, request size, rate limits and timeouts."),
    ("Verify secure transport and archival", "Connect the tested scorer to the API client. Preserve raw replies, "
     "attempt records and sanitized metadata. Keep credentials out of logs."),
    ("Authorize and run the two technical probes", "Use the frozen settings. Run 128K first, then 512K if it passes."),
    ("Verify both probe responses", "Require the exact model ID, successful acceptance of each full prompt, exact "
     "server/local input-token counts, no truncation indicators, normal stops and valid output formats."),
    ("Record the final collection release", "Record the team decision after both probes pass, then collect only "
     "the authorized 60 experimental slots."),
]
top = 527
for i, (title, text) in enumerate(gates, 1):
    if i > 1:
        line(LEFT, top + 7, RIGHT, top + 7)
    label(str(i), LEFT + 2, top - 10, 11, "Helvetica-Bold", ACCENT)
    label(title, LEFT + 22, top - 10, 11, "Helvetica-Bold")
    top = paragraph(text, top - 16, x=LEFT + 22, width=CONTENT - 25, size=10.5, leading=13) - 17

band(LEFT, 105, CONTENT, 70, PALE)
label("Defer optional modules", LEFT + 12, 153, 12, "Helvetica-Bold")
paragraph("We recommend deferring the label swap, second visible record, matched query distance and fourth "
          "seed. Each would answer a separate question and requires its own review.",
          144, x=LEFT + 12, width=CONTENT - 24, size=10.5, leading=14)
paragraph("Source files  ·  final_review_2026-11-18/{final_go_no_go, amendment_decisions}.md  /  "
          "pre_collection_2026-11-18/README.md", 75, size=8.5, leading=11, color=MUTED)
footer(4)
pdf.save()
