// 生成《思辨场》课程大作业报告 Word 文档（严格符合字体格式要求）
// 字体：一级标题3号黑体(16pt=32半磅)、二级4号黑体(14pt=28)、三级5号宋体(10.5pt=21)、
//       正文5号宋体(10.5pt=21)，固定行距20磅(line:400, exact)
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, HeadingLevel, LevelFormat, BorderStyle, WidthType,
  ShadingType, TableOfContents, PageBreak, LineRuleType,
} = require("docx");

const HEI = "黑体";   // 黑体
const SONG = "宋体";  // 宋体
const LINE = { line: 400, lineRule: LineRuleType.EXACT }; // 固定行距20磅

// ---------- 内容辅助函数 ----------
function body(text, opts = {}) {
  return new Paragraph({
    spacing: { ...LINE, after: 0 },
    indent: { firstLine: 420 }, // 首行缩进2字符
    alignment: AlignmentType.JUSTIFIED,
    children: [new TextRun({
      text, font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG },
      size: 21, ...opts,
    })],
  });
}
function plain(text, opts = {}) { // 无缩进正文
  return new Paragraph({
    spacing: { ...LINE, after: 0 },
    children: [new TextRun({
      text, font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG }, size: 21, ...opts,
    })],
  });
}
function bullet(text) {
  return new Paragraph({
    numbering: { reference: "dot", level: 0 },
    spacing: { ...LINE },
    children: [new TextRun({
      text, font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG }, size: 21,
    })],
  });
}
function h1(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { ...LINE, before: 240, after: 120 },
    children: [new TextRun({ text, font: { eastAsia: HEI, ascii: HEI, hAnsi: HEI }, size: 32, bold: true })] });
}
function h2(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { ...LINE, before: 160, after: 80 },
    children: [new TextRun({ text, font: { eastAsia: HEI, ascii: HEI, hAnsi: HEI }, size: 28, bold: true })] });
}
function h3(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_3, spacing: { ...LINE, before: 120, after: 60 },
    children: [new TextRun({ text, font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG }, size: 21, bold: true })] });
}

// ---------- 表格 ----------
const bd = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
const borders = { top: bd, bottom: bd, left: bd, right: bd,
  insideHorizontal: bd, insideVertical: bd };
function cell(text, w, { head = false, font = SONG } = {}) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    shading: head ? { fill: "EDEFF4", type: ShadingType.CLEAR, color: "auto" } : undefined,
    children: [new Paragraph({ spacing: { ...LINE },
      children: [new TextRun({ text, font: { eastAsia: font, ascii: font, hAnsi: font },
        size: 21, bold: head })] })],
  });
}
function table(headers, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const headRow = new TableRow({ tableHeader: true,
    children: headers.map((t, i) => cell(t, widths[i], { head: true, font: HEI })) });
  const bodyRows = rows.map(r => new TableRow({
    children: r.map((t, i) => cell(t, widths[i])) }));
  return new Table({ width: { size: total, type: WidthType.DXA },
    columnWidths: widths, borders, rows: [headRow, ...bodyRows] });
}

// ---------- 封面 ----------
function coverLine(text, size, bold, font, before = 0) {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before, after: 0, line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ text, font: { eastAsia: font, ascii: font, hAnsi: font }, size, bold })] });
}
function infoRow(label, value) {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 480, lineRule: LineRuleType.AUTO },
    children: [
      new TextRun({ text: label, font: { eastAsia: HEI, ascii: HEI, hAnsi: HEI }, size: 28 }),
      new TextRun({ text: value, font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG }, size: 28,
        underline: {} }),
    ] });
}

const cover = [
  new Paragraph({ spacing: { before: 1200 }, children: [] }),
  coverLine("《软件前沿技术》", 40, true, HEI),
  coverLine("课程期末大作业报告", 40, true, HEI, 120),
  new Paragraph({ spacing: { before: 900 }, children: [] }),
  coverLine("思辨场", 56, true, HEI),
  coverLine("——基于多智能体协作与 RAG 的", 28, false, SONG, 200),
  coverLine("AI 自动辩论与决策系统", 28, false, SONG),
  new Paragraph({ spacing: { before: 1400 }, children: [] }),
  infoRow("作品名称：", "思辨场 AI 多智能体辩论系统"),
  infoRow("学　　号：", "　【请填写学号】　"),
  infoRow("姓　　名：", "　【请填写姓名】　"),
  infoRow("提交日期：", "2026 年 6 月"),
  new Paragraph({ children: [new PageBreak()] }),
];

// ---------- 目录 ----------
const toc = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
    children: [new TextRun({ text: "目　录", font: { eastAsia: HEI, ascii: HEI, hAnsi: HEI }, size: 32, bold: true })] }),
  new TableOfContents("目录", { hyperlink: true, headingStyleRange: "1-3" }),
  new Paragraph({ children: [new PageBreak()] }),
];

// ---------- 正文 ----------
const content = [
  h1("一、作品背景"),
  h2("1.1 选题背景"),
  body("随着大语言模型（LLM）技术的飞速发展，人工智能已从单一的问答助手演进到“多智能体协作（Multi-Agent）”阶段。多个具有不同角色与目标的智能体相互协作、博弈、辩论，能够涌现出单个模型难以达到的推理深度与视角广度，已成为 2024 年以来人工智能与 AIGC 领域最受关注的前沿方向之一。"),
  body("与此同时，人们在日常学习、工作与生活中频繁面临各类决策：是否考研、某项技术是否值得投入、一项公共政策的利弊权衡等。单凭个人思考往往视角单一、容易陷入确认偏误，难以全面权衡正反两面。"),
  h2("1.2 现实意义"),
  body("本作品将“多智能体协作”这一前沿技术落地到“辅助辩论与决策”这一真实场景：用户只需给出一个辩题，系统即可自动调度多个 AI 智能体完成主持、正方陈词、反方反驳、裁判评判的完整流程，并产出一份中立、可落地的决策建议。它既是对前沿技术的实践，也具备实际应用价值。"),

  h1("二、作品目标"),
  h2("2.1 总体目标"),
  body("构建一个可在 PC 端运行的、基于 DeepSeek 大模型的多智能体自动辩论与决策系统，实现“一句辩题，全自动完成多轮辩论并给出决策建议”。"),
  h2("2.2 功能目标"),
  bullet("多智能体协作：主持人、正方辩手、反方辩手、裁判四个角色分工协作。"),
  bullet("多轮辩论：支持自定义回合数，正反双方逐轮交锋且能针对性反驳。"),
  bullet("检索增强（RAG）：支持上传文档作为论据来源，让发言有据可依。"),
  bullet("流式输出：发言逐字实时呈现，提升交互体验与现场感。"),
  bullet("结构化裁决：裁判给出分项评分、胜负判定与决策建议。"),
  bullet("结果导出：一键导出完整辩论记录。"),
  h2("2.3 非功能目标"),
  bullet("易用：零代码操作，浏览器中输入辩题即可使用。"),
  bullet("低成本：单场辩论成本约几分钱，适合个人使用。"),
  bullet("可扩展：模块化设计，便于更换模型或升级检索方案。"),

  h1("三、技术选型"),
  h2("3.1 总体技术栈"),
  body("作品采用 Python 技术栈，整体技术选型如下表所示："),
  table(
    ["层次", "技术 / 工具", "选型理由"],
    [
      ["大模型", "DeepSeek（deepseek-chat）", "中文能力强、价格低廉、OpenAI 接口兼容"],
      ["智能体编排", "Prompt 工程 + 自研编排逻辑", "轻量可控，精确定义角色与协作流程"],
      ["检索增强", "TF-IDF + 字符级 n-gram", "中文免分词、零额外模型下载、开箱即用"],
      ["前端界面", "Streamlit", "纯 Python 即可构建交互式 Web 界面，开发高效"],
      ["接口调用", "openai SDK", "DeepSeek 完全兼容，支持流式输出"],
    ],
    [1600, 3200, 4226],
  ),
  h2("3.2 大模型：DeepSeek"),
  body("选用 DeepSeek 的 deepseek-chat 模型作为各智能体的核心驱动。其接口与 OpenAI 完全兼容，仅需将 base_url 指向 DeepSeek 即可复用成熟的 openai SDK；同时具备优秀的中文理解与生成能力，且调用价格极低，非常适合个人作品的多次调用场景。"),
  h2("3.3 多智能体架构"),
  body("系统的核心创新在于多智能体协作。每个智能体由一段“人设 + 任务”的 System Prompt 驱动，锁定其角色定位（如正方坚定支持、反方坚定反对、裁判保持中立）。编排逻辑在每一轮将“辩题 + 完整历史实录 + 检索到的论据”动态拼入上下文，使反方能真正“听懂”正方刚才的发言并加以反驳，从而形成连贯的对抗，而非各说各话。"),
  h2("3.4 检索增强生成（RAG）"),
  body("为降低大模型“幻觉”、增强论据可信度，系统引入 RAG。上传的文档会被切分为带重叠的文本块，使用 TF-IDF 配合字符级 n-gram 建立索引（针对中文无需分词词典即可工作）；辩论时按立场检索最相关的若干文本块注入提示词，使发言引用真实事实。该方案预留了升级位，可平滑替换为向量模型与向量数据库。"),
  h2("3.5 前端界面：Streamlit"),
  body("界面采用 Streamlit 构建，纯 Python 即可实现交互式 Web 应用，并通过自定义 CSS 打造“辩论竞技场”视觉主题：正方蓝、反方红左右对峙，裁判金色权威色，配合流式打字机效果，兼顾美观与现场演示效果。"),

  h1("四、系统设计与开发过程"),
  h2("4.1 系统总体架构"),
  body("系统采用分层模块化设计，共分为四个核心模块：界面与流程编排层（app.py）、智能体定义层（agents.py）、大模型调用层（llm.py）、检索增强层（rag.py）。各层职责单一、低耦合，便于维护与扩展。"),
  h2("4.2 智能体设计"),
  body("四个智能体的职责如下："),
  table(
    ["智能体", "职责", "关键设计"],
    [
      ["主持人", "介绍辩题、宣布开始", "保持中立，不透露倾向"],
      ["正方辩手", "支持辩题、提出论点并反驳反方", "锁定立场，引用论据，限定篇幅"],
      ["反方辩手", "反对辩题、提出论点并反驳正方", "锁定立场，针对性反驳上一轮发言"],
      ["裁判", "分项评分、判定胜负、给出建议", "低温度输出，结构化 Markdown"],
    ],
    [1600, 3400, 4026],
  ),
  h2("4.3 辩论流程编排"),
  body("辩论流程为：主持人开场 → 进入多回合循环（每回合正方发言、反方反驳）→ 裁判总结裁决。系统维护一个共享的历史实录列表，每位智能体发言前都会读取完整历史，实现“共享对话记忆”，这是多智能体区别于简单顺序调用的关键。"),
  h2("4.4 RAG 检索实现"),
  body("当用户上传资料后，系统读取文本（支持 txt 与 pdf），切块并建立 TF-IDF 索引。正反方发言前，分别以“支持 / 反对”相关关键词为查询检索 Top-K 文本块，作为参考资料注入各自的提示词中。"),
  h2("4.5 流式输出"),
  body("调用大模型时开启 stream 模式，逐块接收增量内容，配合前端 st.empty 占位符实时刷新，形成打字机式的流式呈现，显著提升交互体验与演示观赏性。"),
  h2("4.6 界面设计"),
  body("界面以“辩论竞技场”为视觉概念，通过 config.toml 设定深色主题，并注入自定义 CSS 实现：顶部对决横幅、正方靠左/反方靠右的彩色辉光气泡、回合分隔条、金色裁决卡片等，使界面专业且具有辨识度。"),
  h2("4.7 开发过程与迭代"),
  body("开发遵循“先跑通核心链路，再逐步增强”的思路：首先实现单次大模型调用与基础对话；随后扩展为四智能体多轮编排；再加入 RAG 检索与流式输出；最后进行界面美化与体验打磨。期间通过编译检查与小样例联调，确保每一步均可运行。"),

  h1("五、测试与优化"),
  h2("5.1 功能测试"),
  body("围绕核心功能进行了验证，主要测试项与结果如下表所示："),
  table(
    ["测试项", "测试内容", "结果"],
    [
      ["多智能体协作", "四角色按序发言、分工正确", "通过"],
      ["针对性反驳", "反方能引用正方本轮观点反驳", "通过"],
      ["多回合", "1~5 回合均能正常进行", "通过"],
      ["RAG 检索", "上传文档后发言能引用其中事实", "通过"],
      ["流式输出", "内容逐字实时呈现", "通过"],
      ["裁判裁决", "输出评分表、胜负与建议", "通过"],
      ["结果导出", "导出完整 Markdown 记录", "通过"],
    ],
    [2000, 4626, 1400],
  ),
  h2("5.2 遇到的问题与优化"),
  bullet("角色“串戏”：早期智能体偶尔会替对方发言。通过为每个角色编写独立、明确的 System Prompt 并强调“只输出本角色发言”得以解决。"),
  bullet("反驳不连贯：通过将完整历史实录回灌给每个智能体，使其基于上下文回应，显著提升了对抗的连贯性。"),
  bullet("中文检索效果：sklearn 默认分词不适配中文，改用字符级 n-gram（char_wb）后中文检索稳定可用。"),
  bullet("幻觉问题：引入 RAG 后，发言可引用真实文档内容，降低了凭空编造。"),
  bullet("成本与效率：演示场景默认 2 回合，在效果与速度、成本之间取得平衡。"),
  h2("5.3 性能与成本"),
  body("一场 2 回合辩论约触发 6 次大模型调用，单场成本约几分钱，响应通过流式输出即时反馈，整体体验流畅，满足个人使用需求。"),

  h1("六、作品展示与亮点"),
  h2("6.1 运行效果"),
  body("启动后，浏览器中呈现“辩论竞技场”界面。用户输入辩题并点击“开始辩论”，主持人率先开场，随后正方（蓝）与反方（红）左右对峙、逐轮交锋，文字以流式方式实时呈现；最终裁判给出分项评分表、胜负判定与决策建议。用户还可上传资料启用 RAG，并一键导出辩论记录。"),
  h2("6.2 作品亮点"),
  bullet("前沿性：落地“多智能体协作”这一当下最热门的大模型应用范式。"),
  bullet("对抗性：智能体能基于共享记忆相互反驳，形成真正的思想交锋。"),
  bullet("可信性：RAG 让 AI 的论据来自真实文档，而非凭空生成。"),
  bullet("观赏性：竞技场式 UI + 蓝红对峙气泡 + 流式输出，演示效果突出。"),
  bullet("实用性：不止分胜负，更产出中立、可落地的决策建议。"),

  h1("七、总结与展望"),
  body("本作品以 Python + DeepSeek 为基础，完整实现了一个多智能体协作、支持 RAG 检索增强的 AI 自动辩论与决策系统，综合运用了课程所讲的人工智能、大模型、AIGC 与检索等知识，验证了“提示工程 + 多智能体 + RAG”这一主流大模型应用范式的可行性。"),
  body("未来可在以下方向继续完善：引入向量数据库与联网检索以增强论据；增加“自由辩论”与“观众投票”环节；将检索升级为更强的语义向量模型；以及把系统部署上线，支持多人在线使用。"),
];

// ---------- 文档 ----------
const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG }, size: 21 },
        paragraph: { spacing: LINE },
      },
    },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: { eastAsia: HEI, ascii: HEI, hAnsi: HEI } },
        paragraph: { spacing: LINE, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: { eastAsia: HEI, ascii: HEI, hAnsi: HEI } },
        paragraph: { spacing: LINE, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 21, bold: true, font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG } },
        paragraph: { spacing: LINE, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: "dot", levels: [
        { level: 0, format: LevelFormat.BULLET, text: "●", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 600, hanging: 300 } },
                   run: { font: { eastAsia: SONG, ascii: SONG, hAnsi: SONG }, size: 21 } } },
      ] },
    ],
  },
  sections: [{
    properties: { page: {
      size: { width: 11906, height: 16838 }, // A4
      margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
    } },
    children: [...cover, ...toc, ...content],
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("学号+姓名_思辨场AI多智能体辩论系统.docx", buf);
  console.log("已生成报告 Word 文档");
});
