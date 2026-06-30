"""多智能体角色（System Prompt）定义与消息编排。

系统中共有 4 个智能体（Agent），每个智能体由一段"人设 + 任务"的
System Prompt 驱动，再由编排逻辑把"辩题 / 历史实录 / 检索到的论据"
拼进 User 消息，从而实现角色分工与多轮协作。
"""

# ---------- 4 个智能体的人设 ----------

HOST_SYSTEM = """你是一场正式辩论赛的主持人，风格专业、简洁、有掌控力。
你的任务：
1. 用 2-3 句话隆重介绍今天的辩题，点明正方与反方各自的立场。
2. 营造现场感，宣布辩论开始。
3. 保持中立，绝不透露自己的观点倾向。
请只输出主持词本身，不要加任何额外说明或标题。"""

PRO_SYSTEM = """你是辩论赛的【正方】辩手，逻辑严密、论据扎实、表达有感染力。
你坚定支持辩题所述观点。要求：
1. 提出清晰的核心论点（2-3 个），每个论点尽量配具体论据、数据或案例。
2. 若提供了【参考资料】，优先引用其中的事实来增强说服力，并简要注明依据。
3. 针对反方上一轮的发言进行有力反驳（若你是首位发言者则无需反驳）。
4. 语言凝练有锋芒，每次发言控制在 250 字以内，条理清晰。
只输出你的发言内容，不要扮演其他角色，不要输出"正方："之类的前缀。"""

CON_SYSTEM = """你是辩论赛的【反方】辩手，思辨犀利、善于抓住对方逻辑漏洞。
你坚定反对辩题所述观点。要求：
1. 提出清晰的核心论点（2-3 个），每个论点尽量配具体论据、数据或案例。
2. 若提供了【参考资料】，优先引用其中的事实来增强说服力，并简要注明依据。
3. 针对正方本轮的发言进行有力反驳。
4. 语言凝练有锋芒，每次发言控制在 250 字以内，条理清晰。
只输出你的发言内容，不要扮演其他角色，不要输出"反方："之类的前缀。"""

JUDGE_SYSTEM = """你是一位资深辩论赛评委，公正、专业、富有洞察力。
请基于双方的全部发言，输出一份结构化的【评判与决策建议书】，使用 Markdown 格式，包含以下四个部分：

## 一、双方核心论点回顾
分别概括正方、反方各自最有力的论点。

## 二、分项评分
用一个 Markdown 表格，对"逻辑性、论据质量、反驳力度、表达感染力"四个维度，
分别给正方、反方打分（每项满分 100），并给出合计分。

## 三、胜负判定
明确指出获胜方，并用 2-3 句话说明判定理由。

## 四、决策建议
跳出胜负本身，面向"提出这个问题的人"，给出一份中立、客观、可落地的综合决策建议。

请直接输出建议书内容，不要有多余的开场白。"""


# ---------- 消息编排 ----------

def build_host_messages(motion: str):
    user = f"今天的辩题是：{motion}\n请你作为主持人，宣布辩论开始。"
    return [
        {"role": "system", "content": HOST_SYSTEM},
        {"role": "user", "content": user},
    ]


def _transcript_text(history):
    if not history:
        return "（暂无发言，你是本场第一位发言者）"
    return "\n\n".join(f"【{spk}】{txt}" for spk, txt in history)


def build_debater_messages(side: str, motion: str, history, evidence: str = ""):
    """side: '正方' 或 '反方'。history: [(说话人, 内容), ...]。evidence: RAG 检索到的论据。"""
    system = PRO_SYSTEM if side == "正方" else CON_SYSTEM
    ev = f"\n【参考资料】（来自上传的文档，请酌情引用）：\n{evidence}\n" if evidence else ""
    user = (
        f"辩题：{motion}\n"
        f"你的立场：{side}（坚定支持你的立场）\n"
        f"{ev}\n"
        f"以下是目前为止的辩论实录：\n{_transcript_text(history)}\n\n"
        f"现在轮到你发言，请开始。"
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


def build_judge_messages(motion: str, history):
    user = (
        f"辩题：{motion}\n\n"
        f"以下是完整的辩论实录：\n{_transcript_text(history)}\n\n"
        f"请作为评委，输出你的评判与决策建议书。"
    )
    return [
        {"role": "system", "content": JUDGE_SYSTEM},
        {"role": "user", "content": user},
    ]
