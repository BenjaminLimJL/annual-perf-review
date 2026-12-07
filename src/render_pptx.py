"""Render a review JSON document into a standard PPTX deck."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

NAVY = RGBColor(0x1B, 0x2A, 0x4A)
TEAL = RGBColor(0x0F, 0x6E, 0x6E)
SLATE = RGBColor(0x3D, 0x4A, 0x5C)
LIGHT = RGBColor(0xF4, 0xF6, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x6B, 0x78, 0x8A)
LINE = RGBColor(0xD0, 0xD7, 0xDE)
HEADER_BG = "1B2A4A"
ROW_ALT = "EEF2F6"
ROW_WHITE = "FFFFFF"
TOTAL = 6


def _set_run(run, size=14, bold=False, color=SLATE) -> None:
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Calibri"


def _add_bg(slide, prs, color=LIGHT) -> None:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    sp_tree = slide.shapes._spTree
    sp = shape._element
    sp_tree.remove(sp)
    sp_tree.insert(2, sp)


def _add_top_bar(slide, prs, title: str, subtitle: str | None = None) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(0.95), prs.slide_width, Inches(0.06)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()
    box = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), Inches(12.3), Inches(0.7))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    _set_run(run, 26, True, WHITE)
    if subtitle:
        p2 = tf.add_paragraph()
        run2 = p2.add_run()
        run2.text = subtitle
        _set_run(run2, 12, False, RGBColor(0xB8, 0xC4, 0xD4))


def _add_footer(slide, page: int, identity: dict[str, Any]) -> None:
    name = identity.get("name", "Engineer")
    period = identity.get("period", "")
    box = slide.shapes.add_textbox(Inches(0.5), Inches(7.15), Inches(10), Inches(0.25))
    tf = box.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = f"Annual Performance Rating Review  |  {name}  |  {period}"
    _set_run(run, 10, False, MUTED)
    box2 = slide.shapes.add_textbox(Inches(11.5), Inches(7.15), Inches(1.3), Inches(0.25))
    tf2 = box2.text_frame
    p2 = tf2.paragraphs[0]
    p2.alignment = PP_ALIGN.RIGHT
    run2 = p2.add_run()
    run2.text = f"{page} / {TOTAL}"
    _set_run(run2, 10, False, MUTED)


def _paint_cell(cell, hex_color: str) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    for child in list(tc_pr):
        if child.tag == qn("a:solidFill"):
            tc_pr.remove(child)
    tc_pr.append(
        parse_xml(
            f'<a:solidFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            f'<a:srgbClr val="{hex_color}"/>'
            f"</a:solidFill>"
        )
    )


def _add_table(slide, left, top, width, height, data, col_widths=None):
    rows = len(data)
    cols = len(data[0]) if data else 0
    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = w
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = str(data[r][c]) if c < len(data[r]) else ""
            for para in cell.text_frame.paragraphs:
                for run in para.runs:
                    if r == 0:
                        _set_run(run, 11, True, WHITE)
                    else:
                        _set_run(run, 10, False, SLATE)
            _paint_cell(cell, HEADER_BG if r == 0 else (ROW_ALT if r % 2 == 0 else ROW_WHITE))
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return table_shape


def _field_box(slide, left, top, width, height, label: str, text: str = "") -> None:
    lab = slide.shapes.add_textbox(left, top, width, Inches(0.28))
    tf = lab.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = label
    _set_run(run, 11, True, TEAL)
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top + Inches(0.28), width, height - Inches(0.28)
    )
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = LINE
    box.line.width = Pt(1)
    tb = slide.shapes.add_textbox(
        left + Inches(0.12),
        top + Inches(0.36),
        width - Inches(0.24),
        height - Inches(0.45),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text or ""
    _set_run(run, 11, False, SLATE if text else MUTED)


def _join_bullets(items: list[str] | None) -> str:
    if not items:
        return ""
    return "\n".join(f"• {item}" for item in items)


def render_review_pptx(review: dict[str, Any], output_path: Path) -> Path:
    """Build the standard 6-slide review deck from a review dict."""
    identity = review.get("identity", {})
    kpis = review.get("kpis", [])
    narrative = review.get("narrative", {})
    rating = review.get("rating", {})
    forward = review.get("forward_plan", {})
    signoff = review.get("signoff") or [
        {"role": "Manager", "name": identity.get("manager", ""), "date": "", "acknowledgment": ""},
        {"role": "Employee", "name": identity.get("name", ""), "date": "", "acknowledgment": ""},
        {"role": "Skip-level / HR (optional)", "name": "", "date": "", "acknowledgment": ""},
    ]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Cover
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_bg(slide, prs, NAVY)
    stripe = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(5.6), prs.slide_width, Inches(1.9)
    )
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = TEAL
    stripe.line.fill.background()
    title = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.5), Inches(1))
    tf = title.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = "Annual Performance Rating Review"
    _set_run(run, 40, True, WHITE)
    sub = slide.shapes.add_textbox(Inches(0.8), Inches(3.0), Inches(11.5), Inches(1.2))
    tf = sub.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = identity.get("name", "[Engineer name]")
    _set_run(run, 24, True, RGBColor(0xB8, 0xC4, 0xD4))
    p = tf.add_paragraph()
    run = p.add_run()
    role = identity.get("role", "")
    dept = identity.get("department", "")
    level = identity.get("level", "")
    run.text = " · ".join(x for x in [role, level, dept] if x)
    _set_run(run, 16, False, RGBColor(0xB8, 0xC4, 0xD4))
    meta = slide.shapes.add_textbox(Inches(0.8), Inches(5.9), Inches(11.5), Inches(1.2))
    tf = meta.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = f"Period: {identity.get('period', '')}   |   Type: {identity.get('review_type', 'Annual')}"
    _set_run(run, 14, False, WHITE)
    p = tf.add_paragraph()
    run = p.add_run()
    run.text = f"Manager: {identity.get('manager', '')}"
    _set_run(run, 14, False, WHITE)

    # Identity
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_bg(slide, prs)
    _add_top_bar(slide, prs, "1. Employee identity", "Required for calibration")
    _add_footer(slide, 2, identity)
    fields = [
        (0.5, 1.3, 3.0, 0.95, "Employee name", identity.get("name", "")),
        (3.7, 1.3, 3.0, 0.95, "Employee ID / email", identity.get("employee_id") or identity.get("email", "")),
        (6.9, 1.3, 3.0, 0.95, "Role / job title", identity.get("role", "")),
        (10.1, 1.3, 2.7, 0.95, "Level / grade", identity.get("level", "")),
        (0.5, 2.45, 3.0, 0.95, "Department / team", identity.get("department", "")),
        (3.7, 2.45, 3.0, 0.95, "Manager", identity.get("manager", "")),
        (6.9, 2.45, 3.0, 0.95, "Review period", identity.get("period", "")),
        (10.1, 2.45, 2.7, 0.95, "Review type", identity.get("review_type", "Annual")),
    ]
    for f in fields:
        _field_box(slide, Inches(f[0]), Inches(f[1]), Inches(f[2]), Inches(f[3]), f[4], f[5])

    # KPIs
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_bg(slide, prs)
    _add_top_bar(slide, prs, "2. Goals & delivery (KPI)", "Same columns for every department")
    _add_footer(slide, 3, identity)
    header = ["KPI / Objective", "Measure", "Target", "Actual", "Status", "Weight", "Evidence"]
    rows = [header]
    for kpi in kpis:
        rows.append(
            [
                kpi.get("objective", ""),
                kpi.get("measure", ""),
                kpi.get("target", ""),
                kpi.get("actual", ""),
                kpi.get("status", ""),
                kpi.get("weight", ""),
                kpi.get("evidence", ""),
            ]
        )
    while len(rows) < 6:
        rows.append(["", "", "", "", "", "", ""])
    widths = [
        Inches(2.8),
        Inches(1.8),
        Inches(1.5),
        Inches(1.5),
        Inches(1.9),
        Inches(1.0),
        Inches(1.8),
    ]
    _add_table(slide, Inches(0.5), Inches(1.25), Inches(12.3), Inches(3.6), rows, widths)

    # Narrative
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_bg(slide, prs)
    _add_top_bar(slide, prs, "3. Performance narrative", "Strengths, gaps, impact, and how work was done")
    _add_footer(slide, 4, identity)
    narr = [
        (0.5, 1.25, 6.0, 1.55, "What went well", narrative.get("went_well", "")),
        (6.7, 1.25, 6.1, 1.55, "Opportunity / challenge", narrative.get("opportunity_challenge", "")),
        (0.5, 2.95, 6.0, 1.55, "What “good” looks like next", narrative.get("what_good_looks_like_next", "")),
        (
            6.7,
            2.95,
            6.1,
            1.55,
            "Key accomplishments (3–5)",
            _join_bullets(narrative.get("key_accomplishments")),
        ),
        (0.5, 4.65, 4.0, 1.9, "Impact", narrative.get("impact", "")),
        (4.7, 4.65, 4.0, 1.9, "Collaboration & influence", narrative.get("collaboration", "")),
        (8.9, 4.65, 3.9, 1.9, "Ownership / craft / values", narrative.get("ownership_craft_values", "")),
    ]
    for n in narr:
        _field_box(slide, Inches(n[0]), Inches(n[1]), Inches(n[2]), Inches(n[3]), n[4], n[5])

    # Rating
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_bg(slide, prs)
    _add_top_bar(slide, prs, "4. Rating & calibration", "Humans own the final rating")
    _add_footer(slide, 5, identity)
    scale_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.25), Inches(12.3), Inches(1.3)
    )
    scale_box.fill.solid()
    scale_box.fill.fore_color.rgb = WHITE
    scale_box.line.color.rgb = LINE
    tb = slide.shapes.add_textbox(Inches(0.7), Inches(1.35), Inches(12), Inches(1.1))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = "Rating scale"
    _set_run(run, 13, True, NAVY)
    p = tf.add_paragraph()
    run = p.add_run()
    run.text = rating.get(
        "scale_note",
        "1 Does Not Meet · 2 Partially Meets · 3 Meets Expectations · 4 Exceeds · 5 Outstanding",
    )
    _set_run(run, 13, True, TEAL)
    rate_fields = [
        (0.5, 2.8, 4.0, 1.0, "Overall rating", rating.get("overall", "")),
        (4.7, 2.8, 4.0, 1.0, "Goal delivery rating", rating.get("goal_delivery", "")),
        (8.9, 2.8, 3.9, 1.0, "Behavior / how rating", rating.get("behavior", "")),
        (0.5, 4.0, 6.0, 1.4, "Peer / stakeholder input summary", rating.get("peer_summary", "")),
        (6.7, 4.0, 6.1, 1.4, "Manager recommendation", rating.get("manager_recommendation", "")),
    ]
    for f in rate_fields:
        _field_box(slide, Inches(f[0]), Inches(f[1]), Inches(f[2]), Inches(f[3]), f[4], f[5])
    cal = slide.shapes.add_textbox(Inches(0.5), Inches(5.6), Inches(12.3), Inches(1.2))
    tf = cal.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = "Calibration notes"
    _set_run(run, 11, True, TEAL)
    p = tf.add_paragraph()
    run = p.add_run()
    run.text = rating.get("calibration_notes", "")
    _set_run(run, 12, False, SLATE)

    # Forward plan
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_bg(slide, prs)
    _add_top_bar(slide, prs, "5. Forward plan & sign-off", "Next goals, development, acknowledgment")
    _add_footer(slide, 6, identity)
    fwd = [
        (0.5, 1.25, 6.0, 1.7, "Goals for next period", forward.get("next_goals", "")),
        (6.7, 1.25, 6.1, 1.7, "Development actions", forward.get("development_actions", "")),
        (0.5, 3.15, 6.0, 1.5, "Support needed", forward.get("support_needed", "")),
        (6.7, 3.15, 6.1, 1.5, "Employee comments", forward.get("employee_comments", "")),
    ]
    for f in fwd:
        _field_box(slide, Inches(f[0]), Inches(f[1]), Inches(f[2]), Inches(f[3]), f[4], f[5])
    sig_data = [["Role", "Name", "Date", "Signature / acknowledgment"]]
    for row in signoff:
        sig_data.append(
            [
                row.get("role", ""),
                row.get("name", ""),
                row.get("date", ""),
                row.get("acknowledgment", ""),
            ]
        )
    while len(sig_data) < 4:
        sig_data.append(["", "", "", ""])
    _add_table(
        slide,
        Inches(0.5),
        Inches(4.9),
        Inches(12.3),
        Inches(1.9),
        sig_data,
        [Inches(3.2), Inches(3.0), Inches(2.5), Inches(3.6)],
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    return output_path
