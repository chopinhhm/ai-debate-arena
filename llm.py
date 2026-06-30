"""DeepSeek 大模型调用封装。

DeepSeek 的接口与 OpenAI 完全兼容，因此直接复用 openai 官方 SDK，
只需把 base_url 指向 DeepSeek 即可。
"""
import os
from openai import OpenAI

BASE_URL = "https://api.deepseek.com"
MODEL = "deepseek-chat"          # DeepSeek-V3 通用对话模型，便宜稳定

# 密钥从环境变量 / .env 读取（.env 不会上传到仓库，避免泄露）。
def _api_key() -> str:
    return os.getenv("DEEPSEEK_API_KEY", "")


def has_api_key() -> bool:
    """是否已配置 API 密钥。"""
    return bool(_api_key())


def _client() -> OpenAI:
    key = _api_key()
    if not key:
        raise RuntimeError("未检测到 DEEPSEEK_API_KEY，请在 .env 文件中配置。")
    return OpenAI(api_key=key, base_url=BASE_URL)


def chat(messages, temperature: float = 0.8) -> str:
    """一次性返回完整回复（用于裁判这种需要整段结果的场景）。"""
    resp = _client().chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
        stream=False,
    )
    return resp.choices[0].message.content


def stream_text(messages, temperature: float = 0.8):
    """流式返回，逐字吐出，配合 Streamlit 的 st.write_stream 形成打字机效果。"""
    resp = _client().chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
        stream=True,
    )
    for chunk in resp:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
