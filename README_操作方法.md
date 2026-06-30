# 思辨场 · AI 多智能体辩论系统 —— 操作方法

> 环境：Windows + Python 3.9 及以上。全程复制粘贴即可跑起来。

---

## 一、准备 DeepSeek API 密钥（3 分钟，一次性）

1. 打开 https://platform.deepseek.com ，注册并登录。
2. 左侧菜单 **API keys → 创建 API key**，复制以 `sk-` 开头的字符串。
   （新用户通常有免费额度；之后充值几元即可用很久。）

---

## 二、安装与配置（首次运行做一次）

打开 **PowerShell**，依次执行：

```powershell
# 1. 进入项目目录
cd "C:\Users\颜天赐\Desktop\text\ai-debate-arena"

# 2.（建议）创建并激活虚拟环境，避免污染系统 Python
python -m venv venv
.\venv\Scripts\Activate.ps1
# 若提示"禁止运行脚本"，先执行下面这行再重试激活：
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 3. 安装依赖
pip install -r requirements.txt
```

**配置密钥**：把 `.env.example` 复制一份改名为 `.env`，用记事本打开，
把你的密钥粘进去（等号后面，不要加引号）：

```
DEEPSEEK_API_KEY=sk-你复制的真实密钥
```

> 也可以在 PowerShell 里临时设置（仅当前窗口有效）：
> `$env:DEEPSEEK_API_KEY = "sk-你的密钥"`

---

## 三、启动程序

```powershell
streamlit run app.py
```

执行后浏览器会自动打开 `http://localhost:8501`。
若没自动打开，手动复制终端里显示的网址到浏览器即可。
**关闭程序**：回到 PowerShell 按 `Ctrl + C`。

---

## 四、使用步骤（演示流程）

1. 看左侧边栏，确认显示 **"DeepSeek API 密钥已配置 ✅"**。
2. 在 **「辩论轮数」** 拉杆选轮数（演示建议 **2 轮**，太多会变慢）。
3. 在中间输入框填 **辩题**，例如：`人工智能的发展利大于弊`。
4. 点 **「🚀 开始辩论」**：
   - 主持人开场 → 正方(蓝)/反方(红)逐轮交锋 → 裁判打分判胜并给建议。
   - 文字是**逐字流式**出现的，演示视频拍这段最出效果。
5. （**亮点功能**）想展示 RAG：在左侧 **上传 txt / pdf** 资料，再点一次开始，
   AI 发言会引用文档里的事实。
6. 结束后点底部 **「⬇️ 导出完整辩论记录」**，得到一份 Markdown，可放进报告附录。

---

## 五、常见问题排查

| 现象 | 原因 / 解决 |
|---|---|
| 侧边栏红色"未配置 KEY" | `.env` 没建好或密钥写错；改好后重启 `streamlit run app.py` |
| `ModuleNotFoundError` | 依赖没装；确认在项目目录且已激活 venv，再 `pip install -r requirements.txt` |
| 报 401 / 余额不足 | 密钥失效或账户没额度，去 DeepSeek 后台检查、充值 |
| `streamlit` 不是命令 | 用 `python -m streamlit run app.py` 代替 |
| PDF 上传后没内容 | 可能是扫描版图片 PDF（无文本层），换成 txt 或可复制文字的 PDF |
| 输出很慢 | 正常，受网络与轮数影响；演示用 2 轮即可 |

---

## 六、项目结构

```
ai-debate-arena/
├── app.py            # 主程序（Streamlit 界面 + 辩论流程编排）
├── agents.py         # 4 个智能体的人设与消息编排
├── llm.py            # DeepSeek 大模型调用封装（流式 / 非流式）
├── rag.py            # 极简 RAG：TF-IDF 文档检索
├── requirements.txt  # 依赖清单
├── .env.example      # 密钥配置模板（复制为 .env 使用）
├── 讲解稿.md         # 视频口播 + 答辩讲解词
└── README_操作方法.md # 本文件
```
