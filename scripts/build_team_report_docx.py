from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


OUT_DIR = ROOT / "artifacts" / "team_report"
FIG_DIR = OUT_DIR / "figures"
DOCX_PATH = OUT_DIR / "KoBridge_Harness_실험_진행_보고서.docx"

FONT_REGULAR = "C:/Windows/Fonts/malgun.ttf"
FONT_BOLD = "C:/Windows/Fonts/malgunbd.ttf"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
NAVY = RGBColor(11, 37, 69)
GRAY = RGBColor(90, 90, 90)
LIGHT_GRAY = "F2F4F7"
LIGHT_BLUE = "E8EEF5"
WHITE = "FFFFFF"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    metrics = {
        "prompt_section_rate": "100.0%",
        "prompt_ratio": "27.89x",
        "compaction_reduction": "58.7%",
        "compaction_preservation": "100.0%",
        "rag_recall_1": "68.6%",
        "rag_recall_3": "78.2%",
    }

    draw_harness_flow(FIG_DIR / "figure_1_harness_flow.png")
    draw_experiment_pipeline(FIG_DIR / "figure_2_experiment_pipeline.png")
    draw_metrics_chart(FIG_DIR / "figure_3_metrics_summary.png", metrics)

    doc = Document()
    setup_document(doc)
    build_cover(doc)
    build_summary(doc)
    build_architecture(doc)
    build_dataset_section(doc)
    build_experiment_section(doc, metrics)
    build_interpretation(doc)
    build_next_steps(doc)
    build_appendix(doc)
    scrub_core_properties(doc)

    doc.save(DOCX_PATH)
    print(DOCX_PATH)
    return 0


def setup_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Malgun Gothic"
    set_style_east_asia(normal, "Malgun Gothic")
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    for style_name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[style_name]
        style.font.name = "Malgun Gothic"
        set_style_east_asia(style, "Malgun Gothic")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.10

    set_section_header_footer(section)


def set_section_header_footer(section) -> None:
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("KoBridge Harness | Public Dataset Experiment Brief")
    set_run_font(run, size=8.5, color=GRAY)

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("Internal team report")
    set_run_font(run, size=8.5, color=GRAY)


def build_cover(doc: Document) -> None:
    add_spacer(doc, 10)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("KoBridge Harness")
    set_run_font(run, size=25, color=NAVY, bold=True)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(14)
    run = p.add_run("공개 데이터셋 기반 실험 진행 보고서")
    set_run_font(run, size=15, color=GRAY, bold=True)

    add_metadata_rows(
        doc,
        [
            ("대상", "KoBridge Harness 팀 공유"),
            ("작성일", "2026년 5월 22일"),
            ("상태", "실제 공개 데이터셋 1차 실험 완료"),
            ("범위", "Local deterministic evaluator + 공개 데이터셋; 유료 LLM 호출 제외"),
            ("산출물", "실험 러너, JSONL 결과, Markdown 리포트, Word 보고서"),
        ],
    )
    add_rule(doc)


def build_summary(doc: Document) -> None:
    doc.add_heading("1. 핵심 요약", level=1)
    add_callout(
        doc,
        "결론",
        "KoBridge Harness는 공개 한국어 데이터셋으로 MVP 검증이 가능하다. 특히 Context Compaction은 실제 한국어 대화 noise가 섞인 입력에서 평균 58.7% token 감소와 핵심 요구사항 보존 100.0%를 보였다.",
    )
    add_bullets(
        doc,
        [
            "Prompt Compiler는 짧고 모호한 한국어 입력을 Agent-ready 구조로 확장하는 기능으로 확인됐다.",
            "Context Compaction은 token 절감 효과가 가장 명확했고, 팀 프로젝트의 회의록/채팅/에러 로그 처리 근거로 쓰기 좋다.",
            "KorQuAD 기반 RAG baseline은 keyword retrieval만으로 Recall@3 78.2%를 기록했다.",
            "Kaggle 데이터셋은 실제 파일 크기와 품질 편차가 있어 사전 audit이 필요하다.",
        ],
    )


def build_architecture(doc: Document) -> None:
    doc.add_heading("2. 현재 구현된 Harness 구조", level=1)
    doc.add_paragraph(
        "이번 작업은 완전한 자율 Agent를 만드는 것이 아니라, 한국어 입력과 문서를 Agent가 다루기 쉬운 context로 정제하는 Harness layer를 구축하고 검증하는 데 초점을 맞췄다."
    )
    add_figure(doc, FIG_DIR / "figure_1_harness_flow.png", "Figure 1. KoBridge Harness 전체 흐름")

    add_table(
        doc,
        ["구성 요소", "역할", "현재 상태"],
        [
            ["Prompt Compiler", "한국어 요청을 Goal/Requirements/Constraints/Acceptance Criteria/Test Plan 구조로 변환", "구현 및 공개 데이터 500건 구조 평가 완료"],
            ["Context Compaction", "긴 한국어 context에서 핵심 요구사항만 보존하고 noise 제거", "구현 및 200건 noise-mix 실험 완료"],
            ["Document Wiki/RAG", "문서를 chunk화하고 질문에 맞는 근거 chunk 검색", "KorQuAD 500건 retrieval 평가 완료"],
            ["Evaluation Report", "token 추정량, 압축률, recall, 품질 체크리스트 기록", "Markdown/JSONL 결과 생성 완료"],
        ],
        widths=[1.45, 3.45, 1.60],
    )


def build_dataset_section(doc: Document) -> None:
    doc.add_heading("3. 사용/검토한 공개 데이터셋", level=1)
    add_table(
        doc,
        ["데이터셋", "실제 처리", "판단"],
        [
            ["Korean Chatbot Data", "11,823 rows 로드", "Prompt/Compaction 실험에 사용"],
            ["KorQuAD v1.0 dev", "5,774 QA examples 로드", "RAG retrieval 실험에 사용"],
            ["KcBERT Korean News Comments", "Kaggle 파일 크기 확인: 12.47GB", "MVP에는 과해 제외"],
            ["Korean Profanity Classification", "Kaggle 다운로드 후 내부 구조 확인", "확장자는 JSONL이나 실제 내용이 Word 구조라 제외"],
            ["Naver Dictionary Conversation", "Kaggle 다운로드 및 CSV 필드 확인", "한영 병렬 확장 실험 후보"],
            ["Korean Cuisine Chatbot", "Kaggle 다운로드 및 JSON 확인", "입력이 영어 중심이라 보조 후보"],
        ],
        widths=[2.05, 2.35, 2.10],
    )
    add_note(
        doc,
        "Kaggle audit 메모",
        "Kaggle 설명과 실제 API 파일 상태가 다를 수 있었다. 따라서 최종 실험 데이터로 쓰기 전에는 파일 크기, 라이선스, 실제 스키마를 먼저 확인해야 한다.",
    )


def build_experiment_section(doc: Document, metrics: dict[str, str]) -> None:
    doc.add_heading("4. 실험 설계와 결과", level=1)
    add_figure(doc, FIG_DIR / "figure_2_experiment_pipeline.png", "Figure 2. 공개 데이터셋 기반 실험 파이프라인")

    add_table(
        doc,
        ["실험", "데이터", "핵심 지표", "결과"],
        [
            ["Prompt Compiler", "Korean Chatbot Data 500 samples", "Required section pass rate", metrics["prompt_section_rate"]],
            ["Prompt Compiler", "Korean Chatbot Data 500 samples", "Avg output/input token ratio", metrics["prompt_ratio"]],
            ["Context Compaction", "Known requirements + chat noise 200 samples", "Avg token reduction", metrics["compaction_reduction"]],
            ["Context Compaction", "Known requirements + chat noise 200 samples", "Requirement preservation pass rate", metrics["compaction_preservation"]],
            ["RAG Retrieval", "KorQuAD 500 QA samples", "Recall@1", metrics["rag_recall_1"]],
            ["RAG Retrieval", "KorQuAD 500 QA samples", "Recall@3", metrics["rag_recall_3"]],
        ],
        widths=[1.45, 2.40, 1.90, 0.75],
    )
    add_figure(doc, FIG_DIR / "figure_3_metrics_summary.png", "Figure 3. 핵심 실험 지표 요약")


def build_interpretation(doc: Document) -> None:
    doc.add_heading("5. 해석", level=1)
    doc.add_heading("Prompt Compiler", level=2)
    doc.add_paragraph(
        "Prompt Compiler는 token을 줄이는 기능이 아니다. 짧은 한국어 요청을 더 길지만 Agent가 실행하기 쉬운 작업 명세로 바꾼다. 따라서 평가 기준은 압축률보다 구조화 성공률과 요구사항 명확성이다."
    )
    doc.add_heading("Context Compaction", level=2)
    doc.add_paragraph(
        "Context Compaction은 token 절감 효과가 가장 선명하다. 실제 한국어 대화 noise를 섞은 입력에서 핵심 목표, Solar API 요구사항, 테스트 기준을 보존하면서 평균 58.7%의 token 감소를 보였다."
    )
    doc.add_heading("Document Wiki/RAG", level=2)
    doc.add_paragraph(
        "KorQuAD 기반 keyword retrieval만으로 Recall@3 78.2%를 기록했다. Vector DB 없이도 MVP는 가능하지만, 질문 오타나 어휘 차이에는 취약하므로 BM25, character n-gram, embedding, reranking이 다음 개선 포인트다."
    )


def build_next_steps(doc: Document) -> None:
    doc.add_heading("6. 리스크와 다음 액션", level=1)
    add_table(
        doc,
        ["항목", "리스크/한계", "다음 액션"],
        [
            ["Solar API 평가", "이번 실험은 비용 없는 local evaluator 기준", "고정 샘플 20-30개만 Solar로 재실행"],
            ["RAG 품질", "Keyword retrieval baseline이라 recall 한계 존재", "BM25 또는 embedding retrieval 추가"],
            ["Kaggle 데이터", "파일 크기/스키마/라이선스 편차 존재", "다운로드 전 files/list audit 절차 유지"],
            ["문서 처리", "KorQuAD는 JSON 문서라 실제 PDF parse와 다름", "프로젝트 PDF + 공개 PDF를 Document Parse로 별도 평가"],
            ["발표 자료", "수치와 흐름을 한 장으로 요약 필요", "Figure 1-3과 결과표를 발표 장표로 재사용"],
        ],
        widths=[1.35, 2.65, 2.50],
    )
    add_callout(
        doc,
        "발표용 한 문장",
        "KoBridge Harness는 공개 데이터셋으로 검증 가능했고, Context Compaction은 실제 한국어 대화 noise가 섞인 입력을 평균 58.7% 줄이면서 핵심 요구사항을 100.0% 보존했다.",
    )


def build_appendix(doc: Document) -> None:
    doc.add_heading("부록. 실행 명령과 산출물", level=1)
    add_code_block(
        doc,
        "python scripts/run_public_dataset_experiments.py --skip-download --prompt-samples 500 --compaction-samples 200 --rag-samples 500 --rag-corpus-contexts 1000 --report-dir reports\\experiments_full",
    )
    add_table(
        doc,
        ["파일", "내용"],
        [
            ["reports/experiments_full/public_dataset_experiment_report.md", "전체 실험 결과 Markdown 리포트"],
            ["reports/experiments_full/prompt_eval.jsonl", "Prompt Compiler 샘플별 평가 결과"],
            ["reports/experiments_full/compaction_eval.jsonl", "Context Compaction 샘플별 평가 결과"],
            ["reports/experiments_full/rag_eval.jsonl", "KorQuAD retrieval 샘플별 평가 결과"],
            ["docs/PUBLIC_DATASET_EXPERIMENT_RESULTS.md", "팀 공유용 해석 문서"],
            ["scripts/run_public_dataset_experiments.py", "실험 재실행 스크립트"],
        ],
        widths=[3.75, 2.75],
    )
    doc.add_heading("참고 링크", level=2)
    add_bullets(
        doc,
        [
            "KorQuAD: https://korquad.github.io/",
            "Korean Chatbot Data: https://github.com/songys/Chatbot_data",
            "Kaggle KcBERT dataset: https://www.kaggle.com/datasets/junbumlee/kcbert-pretraining-corpus-korean-news-comments",
            "Kaggle Naver Conversation dataset: https://www.kaggle.com/datasets/rareloto/naver-dictionary-conversation-of-the-day",
        ],
    )


def add_metadata_rows(doc: Document, rows: list[tuple[str, str]]) -> None:
    for label, value in rows:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(f"{label}: ")
        set_run_font(r, size=10.5, color=NAVY, bold=True)
        r = p.add_run(value)
        set_run_font(r, size=10.5, color=RGBColor(0, 0, 0))


def add_rule(doc: Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(10)
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "2E74B5")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def add_spacer(doc: Document, points: int) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(points)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        p.add_run(item)


def add_callout(doc: Document, label: str, text: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    set_table_width(table, [6.5])
    cell = table.cell(0, 0)
    shade_cell(cell, "F4F6F9")
    set_cell_margins(cell, 160, 160, 180, 180)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(label)
    set_run_font(r, size=10.5, color=NAVY, bold=True)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    set_run_font(r, size=10.5, color=RGBColor(0, 0, 0))
    add_spacer(doc, 3)


def add_note(doc: Document, label: str, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(f"{label}: ")
    set_run_font(r, size=10.5, color=DARK_BLUE, bold=True)
    r = p.add_run(text)
    set_run_font(r, size=10.5, color=RGBColor(0, 0, 0))


def add_code_block(doc: Document, code: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    set_table_width(table, [6.5])
    cell = table.cell(0, 0)
    shade_cell(cell, "F8FAFC")
    set_cell_margins(cell, 120, 120, 120, 120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code)
    r.font.name = "Consolas"
    r._element.rPr.rFonts.set(qn("w:ascii"), "Consolas")
    r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
    r.font.size = Pt(8.5)
    add_spacer(doc, 4)


def add_figure(doc: Document, image_path: Path, caption: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(6.25))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(caption)
    set_run_font(r, size=9, color=GRAY, italic=True)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    for idx, header in enumerate(headers):
        cell = table.cell(0, idx)
        shade_cell(cell, LIGHT_GRAY)
        set_cell_text(cell, header, bold=True, color=NAVY, center=idx == len(headers) - 1)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], value, center=idx == len(row) - 1 and len(value) < 12)
    set_table_width(table, widths)
    add_spacer(doc, 5)


def set_table_width(table, widths: list[float]) -> None:
    total_dxa = int(sum(widths) * 1440)
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total_dxa))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_ind)

    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = Inches(width)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width * 1440)))
            tc_w.set(qn("w:type"), "dxa")
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, 80, 80, 120, 120)


def set_cell_text(cell, text: str, bold: bool = False, color=RGBColor(0, 0, 0), center: bool = False) -> None:
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    set_run_font(r, size=9.3, color=color, bold=bold)


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top: int, bottom: int, start: int, end: int) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in [("top", top), ("bottom", bottom), ("start", start), ("end", end)]:
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_run_font(run, size=None, color=None, bold=None, italic=None) -> None:
    run.font.name = "Malgun Gothic"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Malgun Gothic")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Malgun Gothic")
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_style_east_asia(style, font_name: str) -> None:
    style._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def scrub_core_properties(doc: Document) -> None:
    props = doc.core_properties
    props.author = "KoBridge Harness Team"
    props.last_modified_by = "KoBridge Harness Team"
    props.title = "KoBridge Harness 공개 데이터셋 기반 실험 진행 보고서"
    props.subject = "Public dataset experiment summary"
    props.keywords = "KoBridge Harness, RAG, Context Compaction, Korean NLP"
    props.comments = ""


def draw_harness_flow(path: Path) -> None:
    img = new_canvas()
    d = ImageDraw.Draw(img)
    title(d, "KoBridge Harness 전체 흐름")
    boxes = [
        (90, 190, 380, 330, "한국어 입력\n회의록 / 에러 로그"),
        (90, 430, 380, 570, "한국어 문서\nPDF / 가이드 / 기획서"),
        (520, 300, 830, 460, "KoBridge Harness\nCompiler / Compaction / KB"),
        (970, 180, 1280, 320, "Agent-ready\nEnglish Prompt"),
        (970, 390, 1280, 530, "Markdown KB\nRAG Chunks"),
        (1420, 300, 1700, 460, "External Agent\nCodex / OpenCode"),
        (1420, 600, 1700, 740, "한국어 요약\n평가 리포트"),
    ]
    for box in boxes:
        rounded_box(d, box)
    arrows = [
        ((380, 260), (520, 350)),
        ((380, 500), (520, 410)),
        ((830, 350), (970, 250)),
        ((830, 410), (970, 460)),
        ((1280, 250), (1420, 350)),
        ((1280, 460), (1420, 410)),
        ((1560, 460), (1560, 600)),
    ]
    for start, end in arrows:
        arrow(d, start, end)
    save(img, path)


def draw_experiment_pipeline(path: Path) -> None:
    img = new_canvas()
    d = ImageDraw.Draw(img)
    title(d, "공개 데이터셋 기반 실험 파이프라인")
    lanes = [
        ("Prompt Compiler", "Korean Chatbot Data\n500 samples", "Schema check\nsection pass rate", "100.0%"),
        ("Context Compaction", "Project requirements\n+ chat noise 200", "Token reduction\npreservation check", "58.7%↓"),
        ("RAG Retrieval", "KorQuAD dev\n500 QA samples", "Answer-in-chunk\nRecall@1 / Recall@3", "68.6 / 78.2%"),
    ]
    y = 180
    for lane in lanes:
        x_positions = [90, 500, 920, 1340]
        labels = [lane[0], lane[1], lane[2], lane[3]]
        widths = [310, 320, 320, 300]
        for x, label, w in zip(x_positions, labels, widths):
            rounded_box(d, (x, y, x + w, y + 130, label))
        for i in range(3):
            arrow(d, (x_positions[i] + widths[i], y + 65), (x_positions[i + 1], y + 65))
        y += 210
    save(img, path)


def draw_metrics_chart(path: Path, metrics: dict[str, str]) -> None:
    img = new_canvas()
    d = ImageDraw.Draw(img)
    title(d, "핵심 실험 지표")
    items = [
        ("Prompt schema pass", 100.0, "#2E74B5"),
        ("Compaction reduction", 58.7, "#4C78A8"),
        ("Requirement preserved", 100.0, "#1F3A5F"),
        ("RAG Recall@1", 68.6, "#72A0C1"),
        ("RAG Recall@3", 78.2, "#2CA58D"),
    ]
    x0, y0 = 430, 180
    bar_w_max = 900
    for i, (label, value, color) in enumerate(items):
        y = y0 + i * 110
        d.text((120, y + 12), label, font=font(34, True), fill="#0B2545")
        d.rounded_rectangle((x0, y, x0 + bar_w_max, y + 56), radius=18, fill="#EEF2F6")
        d.rounded_rectangle((x0, y, x0 + int(bar_w_max * value / 100), y + 56), radius=18, fill=color)
        d.text((x0 + bar_w_max + 35, y + 9), f"{value:.1f}%", font=font(34, True), fill="#0B2545")
    d.text((120, 780), "Prompt output/input token ratio: 27.89x (구조화 목적, 압축 목적 아님)", font=font(28), fill="#5A5A5A")
    save(img, path)


def new_canvas() -> Image.Image:
    return Image.new("RGB", (1800, 950), "white")


def title(d: ImageDraw.ImageDraw, text: str) -> None:
    d.text((80, 55), text, font=font(48, True), fill="#0B2545")
    d.line((80, 125, 1720, 125), fill="#2E74B5", width=5)


def rounded_box(d: ImageDraw.ImageDraw, spec: tuple[int, int, int, int, str]) -> None:
    x1, y1, x2, y2, text = spec
    d.rounded_rectangle((x1, y1, x2, y2), radius=26, fill="#F4F6F9", outline="#2E74B5", width=4)
    wrapped = wrap_text(text, 15)
    lines = wrapped.split("\n")
    total_h = len(lines) * 38
    y = y1 + ((y2 - y1) - total_h) / 2
    for line in lines:
        bbox = d.textbbox((0, 0), line, font=font(30, True))
        d.text((x1 + ((x2 - x1) - (bbox[2] - bbox[0])) / 2, y), line, font=font(30, True), fill="#0B2545")
        y += 40


def arrow(d: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int]) -> None:
    d.line((start[0], start[1], end[0], end[1]), fill="#52677A", width=5)
    # Simple arrowhead.
    ex, ey = end
    sx, sy = start
    dx = ex - sx
    dy = ey - sy
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    head = [
        (ex, ey),
        (ex - ux * 28 + px * 12, ey - uy * 28 + py * 12),
        (ex - ux * 28 - px * 12, ey - uy * 28 - py * 12),
    ]
    d.polygon(head, fill="#52677A")


def wrap_text(text: str, width: int) -> str:
    out = []
    for part in text.split("\n"):
        if len(part) <= width:
            out.append(part)
        else:
            chunks = [part[i : i + width] for i in range(0, len(part), width)]
            out.extend(chunks)
    return "\n".join(out)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size=size)


def save(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, dpi=(180, 180))


if __name__ == "__main__":
    raise SystemExit(main())
