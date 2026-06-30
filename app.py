"""思辨场 · 基于多智能体协作与 RAG 的 AI 自动辩论与决策系统（主程序）。

视觉主题：辩论竞技场（Debate Arena）—— 正方电光蓝 vs 反方绯红，裁判金色。
运行：  streamlit run app.py
"""
import io
import html as html_lib
import streamlit as st
from dotenv import load_dotenv

from llm import has_api_key, stream_text
from agents import (
    build_host_messages,
    build_debater_messages,
    build_judge_messages,
)
from rag import SimpleRetriever

load_dotenv()

st.set_page_config(page_title="思辨场 · AI 辩论竞技场",
                   page_icon="⚖️", layout="centered")


# ============================ 视觉样式 ============================
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Noto+Sans+SC:wght@400;500;700;900&display=swap');

:root{
  --bg:#0E1525; --surface:#18223A;
  --pro:#3B82F6; --pro-soft:rgba(59,130,246,.16);
  --con:#F43F5E; --con-soft:rgba(244,63,94,.16);
  --gold:#F4B740; --text:#E6ECF5; --muted:#8A96AD;
}
html, body, [class*="css"]{ font-family:'Noto Sans SC',system-ui,sans-serif; }
.stApp{ background:radial-gradient(1100px 560px at 50% -8%, #16213c 0%, #0E1525 58%); }
#MainMenu, header, footer{ visibility:hidden; }
.block-container{ padding-top:1.4rem; max-width:820px; }

/* ---------- 竞技场横幅 ---------- */
.arena-hero{
  position:relative; border-radius:20px; padding:30px 22px 26px; margin:0 0 6px;
  background:linear-gradient(100deg, rgba(59,130,246,.22) 0%, rgba(14,21,37,.35) 42%,
            rgba(14,21,37,.35) 58%, rgba(244,63,94,.22) 100%);
  border:1px solid rgba(255,255,255,.08); overflow:hidden;
}
.hero-emblem{ display:flex; align-items:center; justify-content:center; gap:18px; margin-bottom:14px; }
.team{ font-family:'Oswald','Noto Sans SC'; font-weight:700; font-size:21px; padding:6px 22px;
  border-radius:10px; letter-spacing:.04em; }
.team.pro{ color:#BBD4FF; background:var(--pro-soft); border:1px solid rgba(59,130,246,.55);
  box-shadow:0 0 26px rgba(59,130,246,.28); }
.team.con{ color:#FFC2CD; background:var(--con-soft); border:1px solid rgba(244,63,94,.55);
  box-shadow:0 0 26px rgba(244,63,94,.28); }
.vs{ font-family:'Oswald'; font-weight:700; font-size:25px; color:var(--gold);
  text-shadow:0 0 18px rgba(244,183,64,.55); }
.hero-title{ font-family:'Noto Sans SC'; font-weight:900; font-size:44px; letter-spacing:.22em;
  text-align:center; line-height:1.1;
  background:linear-gradient(90deg,#9CC2FF,#ffffff 50%,#FFB8C4);
  -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero-sub{ text-align:center; color:var(--muted); letter-spacing:.34em; font-size:11px;
  font-family:'Oswald'; margin-top:7px; }
.hero-badges{ display:flex; justify-content:center; flex-wrap:wrap; gap:9px; margin-top:15px; }
.badge{ font-size:12px; padding:5px 13px; border-radius:999px; border:1px solid rgba(255,255,255,.14);
  color:var(--muted); background:rgba(255,255,255,.03); }

/* ---------- 对战气泡 ---------- */
.speech{ max-width:84%; margin:14px 0; padding:13px 16px 14px; border-radius:14px; position:relative;
  background:var(--surface); border:1px solid rgba(255,255,255,.06); animation:rise .35s ease; }
@keyframes rise{ from{opacity:0; transform:translateY(8px);} to{opacity:1; transform:none;} }
.speech .nameplate{ font-family:'Oswald','Noto Sans SC'; font-weight:600; font-size:13px;
  letter-spacing:.03em; margin-bottom:8px; display:flex; align-items:center; gap:7px; }
.speech .speech-body{ font-size:15px; line-height:1.85; color:var(--text); }
.speech.pro{ margin-right:auto; border-left:3px solid var(--pro);
  background:linear-gradient(180deg,var(--pro-soft),var(--surface)); }
.speech.pro .nameplate{ color:#9CC2FF; }
.speech.con{ margin-left:auto; border-right:3px solid var(--con);
  background:linear-gradient(180deg,var(--con-soft),var(--surface)); }
.speech.con .nameplate{ color:#FFB3C0; justify-content:flex-end; }
.speech.host{ max-width:100%; text-align:center; border:1px dashed rgba(244,183,64,.4);
  background:rgba(244,183,64,.06); }
.speech.host .nameplate{ color:var(--gold); justify-content:center; }

/* ---------- 回合分隔 ---------- */
.round-chip{ display:flex; align-items:center; color:var(--muted); margin:24px 0 4px;
  font-family:'Oswald'; letter-spacing:.22em; font-size:13px; }
.round-chip::before, .round-chip::after{ content:""; flex:1; height:1px;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.18),transparent); }
.round-chip span{ padding:0 16px; }

/* ---------- 裁决 ---------- */
.verdict-banner{ margin:28px 0 6px; text-align:center; font-family:'Noto Sans SC';
  font-weight:900; font-size:21px; letter-spacing:.12em; color:var(--gold); }
.verdict-banner small{ display:block; font-family:'Oswald'; font-weight:500; letter-spacing:.35em;
  color:var(--muted); font-size:10.5px; margin-top:4px; }
[data-testid="stVerticalBlockBorderWrapper"]:has(.vflag){
  border:1px solid rgba(244,183,64,.45)!important; border-radius:16px!important;
  background:linear-gradient(180deg,rgba(244,183,64,.07),rgba(24,34,58,.45))!important;
  box-shadow:0 0 42px rgba(244,183,64,.09); }
[data-testid="stVerticalBlockBorderWrapper"]:has(.vflag) table{ width:100%; }

/* ---------- 控件 ---------- */
.stButton>button{ font-weight:700; border-radius:10px; }
.stButton>button[kind="primary"]{ background:linear-gradient(90deg,#F4B740,#E8972A);
  color:#1a1205; border:none; box-shadow:0 6px 18px rgba(244,183,64,.25); }
.stButton>button[kind="primary"]:hover{ filter:brightness(1.06); }
.stTextInput input{ background:var(--surface)!important; border:1px solid rgba(255,255,255,.1)!important; }
.stTextInput input:focus{ border-color:var(--gold)!important; box-shadow:0 0 0 2px rgba(244,183,64,.2)!important; }
[data-testid="stSidebar"]{ background:#0B1120; border-right:1px solid rgba(255,255,255,.06); }
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)


# ============================ 工具函数 ============================
def read_uploaded(file) -> str:
    if file is None:
        return ""
    if file.name.lower().endswith(".pdf"):
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(file.getvalue()))
            return "\n".join((p.extract_text() or "") for p in reader.pages)
        except Exception as e:
            st.warning(f"PDF 解析失败：{e}")
            return ""
    return file.getvalue().decode("utf-8", errors="ignore")


def _esc(t: str) -> str:
    return html_lib.escape(t).replace("\n", "<br>")


def _bubble_html(cls: str, title: str, body: str) -> str:
    return (f'<div class="speech {cls}"><div class="nameplate">{title}</div>'
            f'<div class="speech-body">{_esc(body)}</div></div>')


def stream_bubble(cls: str, title: str, messages, temp: float) -> str:
    """流式渲染一个对战气泡，返回完整文本。"""
    ph = st.empty()
    full = ""
    for delta in stream_text(messages, temp):
        full += delta
        ph.markdown(_bubble_html(cls, title, full), unsafe_allow_html=True)
    return full


# ============================ 侧边栏 ============================
with st.sidebar:
    st.markdown("### ⚙️ 赛事设置")
    if has_api_key():
        st.success("DeepSeek 模型已就绪 ✅")
    else:
        st.error("未配置 DEEPSEEK_API_KEY")

    rounds = st.slider("辩论回合数（每回合正反各发言一次）", 1, 5, 2)
    temp = st.slider("AI 发挥程度 temperature", 0.0, 1.5, 0.9, 0.1)

    st.divider()
    st.markdown("#### 📎 论据库（可选 · 启用 RAG）")
    up = st.file_uploader("上传 txt / pdf，AI 将检索其中事实作为论据",
                          type=["txt", "pdf"])
    retriever = None
    if up is not None:
        text = read_uploaded(up)
        if text.strip():
            retriever = SimpleRetriever(text)
            st.caption(f"✅ 已建立索引：{len(retriever.chunks)} 个文本块")


# ============================ 竞技场横幅 ============================
st.markdown("""
<div class="arena-hero">
  <div class="hero-emblem">
    <span class="team pro">正方</span>
    <span class="vs">VS</span>
    <span class="team con">反方</span>
  </div>
  <div class="hero-title">思 辨 场</div>
  <div class="hero-sub">MULTI-AGENT&nbsp;&nbsp;DEBATE&nbsp;&nbsp;ARENA</div>
  <div class="hero-badges">
    <span class="badge">🎙 主持人</span>
    <span class="badge">🔵 正方辩手</span>
    <span class="badge">🔴 反方辩手</span>
    <span class="badge">⚖ 裁判</span>
  </div>
</div>
""", unsafe_allow_html=True)

motion = st.text_input("输入辩题，开启一场 AI 思想对决",
                       placeholder="例如：人工智能的发展利大于弊")

c1, c2 = st.columns([3, 1])
start = c1.button("🚀 开始辩论", type="primary", use_container_width=True)
clear = c2.button("清空", use_container_width=True)

if clear:
    st.session_state.pop("transcript_md", None)
    st.rerun()


def run_debate(motion: str):
    history, md_parts = [], [f"# 辩题：{motion}\n"]

    # 1) 主持人开场
    host = stream_bubble("host", "🎙 主持人", build_host_messages(motion), temp)
    history.append(("主持人", host))
    md_parts.append(f"## 🎙 主持人\n{host}\n")

    # 2) 多回合辩论
    for r in range(1, rounds + 1):
        st.markdown(f'<div class="round-chip"><span>ROUND {r} · 第 {r} 回合</span></div>',
                    unsafe_allow_html=True)

        ev_pro = retriever.search(f"{motion} 支持 理由 证据", 3) if retriever else ""
        pro = stream_bubble("pro", f"🔵 正方辩手 · 第 {r} 回合",
                            build_debater_messages("正方", motion, history, ev_pro), temp)
        history.append((f"正方·第{r}回合", pro))
        md_parts.append(f"## 🔵 正方（第 {r} 回合）\n{pro}\n")

        ev_con = retriever.search(f"{motion} 反对 风险 弊端 证据", 3) if retriever else ""
        con = stream_bubble("con", f"🔴 反方辩手 · 第 {r} 回合",
                            build_debater_messages("反方", motion, history, ev_con), temp)
        history.append((f"反方·第{r}回合", con))
        md_parts.append(f"## 🔴 反方（第 {r} 回合）\n{con}\n")

    # 3) 裁判裁决（保留 Markdown 表格渲染）
    st.markdown('<div class="verdict-banner">⚖ 裁判裁决'
                '<small>FINAL VERDICT &amp; DECISION</small></div>',
                unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<span class="vflag"></span>', unsafe_allow_html=True)
        ph = st.empty()
        verdict = ""
        for delta in stream_text(build_judge_messages(motion, history), 0.3):
            verdict += delta
            ph.markdown(verdict)
    md_parts.append(f"## ⚖ 裁判 · 评判与决策建议书\n{verdict}\n")

    st.session_state["transcript_md"] = "\n".join(md_parts)


if start:
    if not motion.strip():
        st.warning("请先输入辩题。")
    elif not has_api_key():
        st.error("请先配置 DEEPSEEK_API_KEY 再开始。")
    else:
        run_debate(motion.strip())

# ============================ 导出 ============================
if "transcript_md" in st.session_state:
    st.divider()
    st.download_button(
        "⬇️ 导出完整辩论记录（Markdown）",
        data=st.session_state["transcript_md"].encode("utf-8"),
        file_name="辩论记录.md",
        mime="text/markdown",
        use_container_width=True,
    )
