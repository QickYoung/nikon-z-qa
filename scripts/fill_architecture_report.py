"""Fill the local software-architecture report template.

The script works on a temporary output copy so the source template remains
unchanged until visual QA passes.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(
    r"C:\Users\Qick Young\Desktop\大三上课程\软件体系架构"
    r"\软件体系架构-1902253-考核报告模板.docx"
)
OUTPUT = ROOT / ".reasonix" / "report-working.docx"
ASSETS = ROOT / ".reasonix" / "docx-assets"

NAVY = RGBColor(31, 78, 121)
DARK = RGBColor(25, 31, 38)
MUTED = RGBColor(90, 98, 108)
HEADER_FILL = "D9EAF7"
LIGHT_FILL = "F4F7FA"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(table, top=90, start=100, bottom=90, end=100) -> None:
    tbl_pr = table._tbl.tblPr
    mar = tbl_pr.first_child_found_in("w:tblCellMar")
    if mar is None:
        mar = OxmlElement("w:tblCellMar")
        tbl_pr.append(mar)
    for tag, value in (("w:top", top), ("w:start", start), ("w:bottom", bottom), ("w:end", end)):
        node = mar.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="B8C4CE", size="4") -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_run_font(run, *, size=10.5, bold=False, color=DARK) -> None:
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def remove_cell_content_except_heading(cell) -> None:
    paragraphs = cell.paragraphs
    for paragraph in paragraphs[1:]:
        paragraph._element.getparent().remove(paragraph._element)


def format_section_heading(cell) -> None:
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(9)
    p.paragraph_format.keep_with_next = True
    for run in p.runs:
        set_run_font(run, size=13, bold=True, color=NAVY)
    if not p.runs:
        run = p.add_run(p.text)
        set_run_font(run, size=13, bold=True, color=NAVY)


def add_body(cell, text: str, *, page_break=False, indent=True):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.first_line_indent = Cm(0.74) if indent else None
    p.paragraph_format.page_break_before = page_break
    run = p.add_run(text)
    set_run_font(run, size=10.5)
    return p


def add_lead(cell, text: str, *, page_break=False):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.45
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.page_break_before = page_break
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "EDF5FB")
    p_pr.append(shd)
    run = p.add_run(text)
    set_run_font(run, size=10.5, color=NAVY)
    return p


def add_subheading(cell, text: str, *, page_break=False):
    p = cell.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page_break
    run = p.add_run(text)
    set_run_font(run, size=11.5, bold=True, color=NAVY)
    return p


def add_caption(cell, text: str, *, above=False):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4 if not above else 3)
    p.paragraph_format.space_after = Pt(5 if above else 8)
    p.paragraph_format.keep_with_next = above
    run = p.add_run(text)
    set_run_font(run, size=9, color=MUTED)
    return p


def add_picture(cell, file_name: str, caption: str, width_cm=15.2):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    shape = p.add_run().add_picture(str(ASSETS / file_name), width=Cm(width_cm))
    shape._inline.docPr.set("descr", caption)
    shape._inline.docPr.set("title", caption)
    add_caption(cell, caption)


def add_page_break(cell) -> None:
    p = cell.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.add_break(WD_BREAK.PAGE)
    set_run_font(run, size=1)


def add_data_table(
    cell,
    headers: list[str],
    rows: list[list[str]],
    widths_cm: list[float],
    caption: str,
):
    add_caption(cell, caption, above=True)
    table = cell.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    set_cell_margins(table)
    for idx, width in enumerate(widths_cm):
        table.columns[idx].width = Cm(width)
        for row in table.rows:
            row.cells[idx].width = Cm(width)

    for idx, text in enumerate(headers):
        c = table.rows[0].cells[idx]
        set_cell_shading(c, HEADER_FILL)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(text)
        set_run_font(run, size=9, bold=True, color=NAVY)
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    tr_pr.append(th)

    for ridx, values in enumerate(rows):
        row = table.add_row()
        row.allow_break_across_pages = False
        for idx, text in enumerate(values):
            c = row.cells[idx]
            c.width = Cm(widths_cm[idx])
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ridx % 2 == 1:
                set_cell_shading(c, LIGHT_FILL)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if idx != 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(text)
            set_run_font(run, size=8.7)
    for row in table.rows[:-1]:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
    spacer = cell.add_paragraph()
    spacer.paragraph_format.space_after = Pt(1)
    return table


def add_page_number_footer(doc) -> None:
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if p.runs:
        for run in p.runs:
            run.text = ""
    run = p.add_run("第 ")
    set_run_font(run, size=8.5, color=MUTED)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    tail = p.add_run(" 页")
    set_run_font(tail, size=8.5, color=MUTED)


def add_header(doc) -> None:
    header = doc.sections[0].header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("软件体系架构课程实验报告  |  尼康 Z 系列智能问答系统")
    set_run_font(run, size=8.5, color=MUTED)


def fill_report(doc: Document) -> None:
    body_table = doc.tables[0]
    for row in body_table.rows[4:]:
        try:
            row.allow_break_across_pages = True
        except Exception:
            pass

    # Experiment title on the cover.
    name_cell = body_table.cell(3, 1)
    name_cell.text = ""
    p = name_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run("尼康 Z 系列智能问答系统架构设计与原型实现")
    set_run_font(run, size=10.5, bold=True, color=DARK)

    section1 = body_table.cell(4, 0)
    format_section_heading(section1)
    add_subheading(section1, "1.1 项目目标")
    add_body(
        section1,
        "本项目自拟“尼康 Z 系列智能问答系统”作为课程原型。系统面向尼康 Z 系列机身、镜头及摄影实践问题，目标是在有限数据规模下实现可运行、可解释、可追溯和可演化的问答闭环，并重点验证参数事实性、回答可追溯性、失败降级和保守拒答等质量属性。",
    )
    add_body(
        section1,
        "实验不只关注功能是否可用，还要求从业务需求提炼架构驱动因素，通过双通道、规则路由、引用门禁、LLM 网关和审计追踪等架构战术，将质量目标落实到代码、数据结构与测试中。",
    )

    section2 = body_table.cell(5, 0)
    remove_cell_content_except_heading(section2)
    format_section_heading(section2)
    section2.paragraphs[0].paragraph_format.page_break_before = True
    add_lead(
        section2,
        "选题：尼康 Z 系列智能问答系统。原型通过结构化规格库与专题知识库两条数据通道，回答参数查询、使用建议、兼容性和混合决策问题。",
    )
    add_subheading(section2, "2.1 支持范围")
    add_data_table(
        section2,
        ["类别", "设备", "主要回答内容"],
        [
            ["机身", "尼康 Z50II", "规格、选购、视频、对焦与使用建议"],
            ["机身", "尼康 Z5II", "规格、选购、视频、对焦与使用建议"],
            ["机身", "尼康 Z6III", "规格、视频、对焦、防抖与兼容性"],
            ["机身", "尼康 Z8", "规格、8K/4K 视频、兼容性、拍摄设置"],
            ["机身", "尼康 Z9", "规格、旗舰性能、传输与专业工作流"],
            ["镜头", "Z 24-70mm f/2.8 S", "焦段、光圈、适用场景与兼容性"],
            ["镜头", "Z 24-120mm f/4 S", "焦段、近摄、旅行与视频组合"],
            ["镜头", "Z 50mm f/1.8 S", "人像、光圈、规格与使用建议"],
            ["镜头", "Z 85mm f/1.8 S", "人像、焦段与选购建议"],
            ["镜头", "Z 70-200mm f/2.8 VR S", "长焦、运动、防抖与增距镜"],
        ],
        [1.6, 5.0, 8.9],
        "表 2-1  当前支持的设备范围",
    )
    add_subheading(section2, "2.2 实验任务")
    add_body(
        section2,
        "系统需要区分四类问题：可直接映射到参数的规格问题、需要综合专题资料的文档问题、同时涉及设备组合与使用经验的混合问题，以及非尼康品牌和无资料覆盖的超范围问题。不同问题不能全部交给生成模型，否则难以保证数值准确和引用可信。",
    )
    add_body(
        section2,
        "原型据此设计了“规则驱动的双通道模块化单体”架构，并完成 FastAPI 接口、SQLite 数据层、BM25 检索、DeepSeek 生成、引用校验、拒答、缓存、审计、评测和浏览器问答界面。",
    )
    add_body(
        section2,
        "原型系统已经实现并用于实验验证；代码仓库信息暂留空，待后续补充。",
    )

    section3 = body_table.cell(6, 0)
    remove_cell_content_except_heading(section3)
    format_section_heading(section3)
    section3.paragraphs[0].paragraph_format.page_break_before = True
    add_lead(
        section3,
        "实验采用 Windows 桌面环境、Python 3.12.10、FastAPI、SQLite 和本地浏览器完成开发、运行与验证。",
    )
    add_data_table(
        section3,
        ["类别", "工具或组件", "版本 / 用途"],
        [
            ["运行环境", "Windows + Chrome / Edge", "本地 Web 界面与接口调试"],
            ["语言", "Python", "3.12.10"],
            ["Web 框架", "FastAPI / Uvicorn", "0.166.0 / 0.56.0"],
            ["数据模型", "Pydantic", "2.14.4，定义 Answer、Citation 等契约"],
            ["数据库", "SQLite", "3.49.1，单文件本地数据库"],
            ["检索", "rank-bm25 + jieba", "BM25 排序；jieba 0.42.1 中文分词"],
            ["模型接入", "OpenAI 兼容 SDK", "3.66.0；DeepSeek 模型 deepseek-v4-flash"],
            ["开发工具", "VS Code", "启动、调试、测试与项目维护"],
        ],
        [2.7, 5.2, 7.6],
        "表 3-1  实验环境与技术栈",
    )
    add_body(
        section3,
        "数据规模为 5 台机身、5 支镜头、191 条参数值、26 篇专题资料和 55 个检索块。外部模型通过 .env 配置，启动入口脚本显式加载当前配置，减少调试器旧环境导致的配置漂移。",
    )

    section4 = body_table.cell(7, 0)
    remove_cell_content_except_heading(section4)
    format_section_heading(section4)
    section4.paragraphs[0].paragraph_format.page_break_before = True
    add_lead(
        section4,
        "架构设计的核心问题是：如何在不牺牲参数准确性的前提下，用有限语料回答开放式摄影问题，并在资料不足或模型不可用时保持可解释和可恢复。",
    )
    add_subheading(section4, "4.1 架构驱动因素与质量属性场景")
    add_body(
        section4,
        "主要架构驱动因素包括参数零编造、回答可追溯、外部模型故障降级、封闭域拒答、单机低运维成本和后续检索能力演化。当前原型的规模较小，因此优先选择简单部署与清晰数据责任，而不直接引入分布式检索或独立模型服务。",
    )
    add_data_table(
        section4,
        ["编号", "场景", "架构响应", "验证证据"],
        [
            ["QA-1", "用户询问已收录参数", "规则解析后直接查询 SQLite，模板作答，不调用 LLM", "17/17 参数样本；值与数据库一致"],
            ["QA-2", "用户提出资料可答问题", "BM25 检索、Prompt、生成、引用编号校验", "18/18 引用编号可解析且指向期望文档"],
            ["QA-3", "超范围、无命中或证据不足", "路由层或 RAG 门禁拒答并记录原因", "40/40 拒答判断正确"],
            ["QA-4", "DeepSeek 不可用", "跨片段抽取式摘要并标记 gen_fallback", "49 项测试包含降级契约"],
            ["QA-5", "重复问句", "进程内精确问句缓存", "命中后跳过通道调用并记录 cache"],
            ["QA-6", "新增产品或文档", "更新数据后运行 seed / build_index", "数据驱动结构；脚本可复现"],
            ["QA-7", "请求完成后的审计", "生成 trace_id 并写入 audit", "路由与追踪测试"],
        ],
        [1.35, 3.9, 6.2, 4.0],
        "表 4-1  量化质量属性场景与验证证据",
    )
    add_body(
        section4,
        "上述指标限定在 40 题封闭域自建回归集内。引用指标验证编号可解析和文档归属，不验证段落对结论的语义支持；参数样本也不能替代 191 条参数的全量穷举。",
    )
    add_subheading(section4, "4.2 总体风格与模块划分")
    add_body(
        section4,
        "系统采用模块化单体。API 层负责接入，pipeline 是唯一编排入口，router 负责四分类，spec 负责机型与参数解析及精确查询，retrieval 负责文档块与 BM25，rag 负责 Prompt、生成、引用与拒答，cache 与 obs 提供缓存和审计，llm 仅适配外部模型。模块化边界使未来可在不改变 Answer 契约的情况下替换检索器或模型网关。",
    )
    add_picture(section4, "system-context.png", "图 4-1  系统上下文图", 12.0)
    add_picture(section4, "component-view.png", "图 4-2  组件视图", 12.3)
    add_subheading(section4, "4.3 四分类路由与双通道流程")
    add_data_table(
        section4,
        ["输入特征", "路由", "调用通道", "典型问题"],
        [
            ["非尼康品牌且未识别尼康机型", "out_of_scope", "无", "索尼 A7M4 怎么样"],
            ["尼康机型 + 参数同义词", "spec", "参数", "Z8 多少像素"],
            ["尼康机型 + 组合/兼容信号", "mixed", "参数 + 文档", "Z8 配 24-120 拍 4K60 会裁切吗"],
            ["其他经验或设置问题", "doc", "文档", "Z8 拍星空怎么设置"],
        ],
        [5.1, 2.5, 2.8, 5.1],
        "表 4-2  四分类路由矩阵",
    )
    add_body(
        section4,
        "参数通道先做机型与参数键最长匹配，再从 product_params 精确取值。文档通道执行 BM25、Prompt、DeepSeek 生成、引用校验和拒答；模型调用异常时，从多个检索片段中筛选最多两条相关句子并逐句保留引用。mixed 路由合并两个通道，但文档证据不足时整体 refused 仍可能为真，这表示回答未完全完成。",
    )
    add_picture(section4, "request-sequence.png", "图 4-3  问答请求时序图", 12.5)
    add_subheading(section4, "4.4 数据设计")
    add_data_table(
        section4,
        ["数据表", "主键 / 关系", "职责"],
        [
            ["products", "PK model_id", "产品身份、类别、别名和官方来源"],
            ["product_params", "PK/FK model_id + key", "可精确查询的参数值"],
            ["documents", "PK doc_id", "文档元数据、机型和主题"],
            ["chunks", "PK chunk_id；FK doc_id", "检索、引用与上下文构建单元"],
            ["audit", "PK trace_id", "请求路由、通道、拒答和降级审计"],
        ],
        [3.2, 5.0, 7.3],
        "表 4-3  SQLite 运行库结构",
    )
    add_picture(section4, "data-model.png", "图 4-4  数据模型与数据流", 12.8)
    add_subheading(section4, "4.5 架构决策与权衡")
    add_data_table(
        section4,
        ["决策", "候选方案", "当前选择"],
        [
            ["部署形态", "模块化单体 / 微服务", "模块化单体：降低课程原型的部署与观测成本"],
            ["问答职责", "统一 RAG / 双通道", "双通道：参数数值绕过 LLM，保证事实来源单一"],
            ["检索方案", "SQL / BM25 / 向量库", "BM25 + SQLite：符合当前 55 块规模，简单可解释"],
            ["引用控制", "Prompt / 编号门禁 / 语义判定", "编号门禁：拦截越界引用，语义支持留作演化"],
            ["模型接入", "业务直连 / 统一网关", "统一网关：集中配置、异常和抽取式降级"],
            ["缓存", "无 / 精确 / 语义", "精确问句缓存：实现简单，但同义问法不复用"],
        ],
        [2.7, 5.2, 7.6],
        "表 4-4  候选方案比较与接受的代价",
    )
    add_body(
        section4,
        "这些选择只在当前课程原型约束下成立。模块化单体牺牲了独立扩容，双通道牺牲了开放域覆盖，BM25 牺牲语义召回，精确缓存牺牲同义复用；相应代价均已进入演化提案和风险清单。",
    )
    add_subheading(section4, "4.6 部署与安全边界")
    add_body(
        section4,
        "当前部署为单主机、单 Uvicorn 进程和单 SQLite 文件。BM25 与精确缓存位于进程内存，进程重启后重建；SQLite 持久化产品和文档数据。外部 DeepSeek 通过 HTTPS 调用，参数和超范围路径不依赖模型。",
    )
    add_picture(section4, "deployment-view.png", "图 4-5  当前原型部署视图", 12.8)
    add_body(
        section4,
        "管理接口 /admin/ingest 尚无鉴权，默认只适合本地教学原型。生产化前必须增加访问控制、限流、跨进程索引失效、数据库迁移和日志脱敏。",
    )

    section5 = body_table.cell(8, 0)
    remove_cell_content_except_heading(section5)
    format_section_heading(section5)
    section5.paragraphs[0].paragraph_format.page_break_before = True
    add_lead(
        section5,
        "原型实现了浏览器问答、FastAPI 接口、本地数据导入、检索、在线生成和离线降级。当前自动化测试 49 项全部通过。",
    )
    add_subheading(section5, "5.1 原型运行界面")
    add_picture(section5, "welcome-screen.png", "图 5-1  欢迎页动态展示当前支持的机身与镜头", 11.5)
    add_data_table(
        section5,
        ["接口", "方法", "用途"],
        [
            ["/health", "GET", "本地服务探活"],
            ["/catalog", "GET", "动态返回支持设备，驱动欢迎语"],
            ["/spec", "GET", "按设备与参数键精确查询"],
            ["/chat", "POST", "四分类问答、引用、拒答和追踪"],
            ["/admin/ingest", "POST", "重建文档索引（教学原型未鉴权）"],
        ],
        [3.6, 1.8, 10.1],
        "表 5-1  主要接口",
    )
    add_subheading(section5, "5.2 自动化测试")
    add_body(
        section5,
        "测试覆盖四分类路由、20 条参数解析、参数值与数据库一致性、缺字段拒答、文档块存在性、机型过滤、关键检索排序、引用校验、无引用拒答、Prompt 规则、API 设备范围、启动入口和编排结果。执行命令为 .venv\\Scripts\\python.exe -m pytest -q，结果为 49 passed。",
    )
    add_data_table(
        section5,
        ["测试类别", "验证重点", "结果"],
        [
            ["参数与解析", "机型、参数键、数据库原值、缺字段拒答", "通过"],
            ["检索", "文档块、机型过滤、关键问题排序、零相关拒答", "通过"],
            ["RAG 契约", "引用编号、无引用拒答、Prompt 编号", "通过"],
            ["编排与 API", "route、refused、trace_id、catalog、启动入口", "通过"],
        ],
        [3.6, 9.0, 2.9],
        "表 5-2  自动化测试覆盖",
    )
    add_subheading(section5, "5.3 封闭域回归评测")
    add_data_table(
        section5,
        ["指标", "当前结果", "说明"],
        [
            ["样本数", "40", "spec 17、doc 13、mixed 5、out_of_scope 5"],
            ["Recall@5", "18/18", "文档与混合问题命中期望文档"],
            ["引用编号命中", "18/18", "编号可解析且指向期望文档；未判定语义支持"],
            ["拒答准确率", "40/40", "当前封闭域题集内判断正确"],
            ["参数准确率", "17/17", "回答含与 SQLite 一致的参数值"],
            ["延迟", "P50 0.01s / P95 0.02s", "离线抽取式路径；在线生成延迟取决于 DeepSeek"],
        ],
        [3.7, 4.2, 7.6],
        "表 5-3  40 题封闭域自建回归评测",
    )
    add_body(
        section5,
        "这些结果说明当前题集上的回归功能有效，不代表开放域真实用户分布下的通用准确率。尤其引用指标不验证段落语义是否充分支持句子；在线生成的回答质量仍需人工抽检和故障注入。",
    )

    section6 = body_table.cell(9, 0)
    remove_cell_content_except_heading(section6)
    format_section_heading(section6)
    section6.paragraphs[0].paragraph_format.page_break_before = True
    add_lead(
        section6,
        "本项目最重要的架构认识是：LLM 不应成为所有事实的唯一来源，生成能力必须与数据责任、证据门禁和失败策略一起设计。",
    )
    add_body(
        section6,
        "参数与文档双通道把“可枚举事实”和“需要综合的经验”分开。前者用规则、SQL 和模板保证数值来源单一，后者用检索、Prompt 和引用提升可追溯性。代价是系统复杂度增加、路由可能误判，但相比让模型统一处理全部问题，这种分工更容易测试和解释。",
    )
    add_body(
        section6,
        "外部模型不可用时的抽取式降级同样体现了可用性与事实性的权衡。降级回答不如在线生成自然，却仍能提供有来源的有限信息，并通过 degraded 字段明确质量状态。拒答不是功能失败，而是证据不足时保护系统可信度的主动策略。",
    )
    add_body(
        section6,
        "当前原型仍存在引用语义支持未验证、规则泛化有限、内存索引不跨进程、管理接口无鉴权、评测集范围较窄等风险。后续应优先补容器与异常视图、故障注入、引用支持度评估和跨进程索引一致性，再讨论向量召回和生产部署。",
    )
    p = add_body(section6, "实验日期：2026 年 12 月 10 日", indent=False)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    # Emphasize the six required section titles without changing the template layout.
    for row_idx in range(4, 10):
        format_section_heading(body_table.cell(row_idx, 0))


def main() -> None:
    doc = Document(SOURCE)
    doc.core_properties.title = "尼康 Z 系列智能问答系统架构设计与原型实现"
    doc.core_properties.subject = "软件体系架构课程实验报告"
    doc.core_properties.author = "课程实验报告"
    add_header(doc)
    add_page_number_footer(doc)
    fill_report(doc)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
