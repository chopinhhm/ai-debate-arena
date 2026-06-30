"""极简 RAG（检索增强生成）模块。

为了零额外下载、开箱即跑，这里用 TF-IDF + 余弦相似度做检索；
针对中文采用字符级 n-gram（char_wb），无需分词词典即可工作。
（报告里可写明：可平滑升级为 sentence-transformers / 向量数据库。）
"""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def chunk_text(text: str, size: int = 300, overlap: int = 50):
    """把长文档切成带重叠的小块，便于精准检索。"""
    text = re.sub(r"\s+", " ", text or "").strip()
    chunks, i = [], 0
    while i < len(text):
        piece = text[i:i + size].strip()
        if piece:
            chunks.append(piece)
        i += max(1, size - overlap)
    return chunks


class SimpleRetriever:
    """对单篇文档建立 TF-IDF 索引并支持相似度检索。"""

    def __init__(self, text: str):
        self.chunks = chunk_text(text)
        self.ok = len(self.chunks) > 0
        if self.ok:
            self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3))
            self.matrix = self.vectorizer.fit_transform(self.chunks)

    def search(self, query: str, k: int = 3) -> str:
        """返回与 query 最相关的 k 个文本块，拼成一段参考资料。"""
        if not self.ok:
            return ""
        q_vec = self.vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self.matrix)[0]
        top_idx = sims.argsort()[::-1][:k]
        lines = [f"- {self.chunks[i]}" for i in top_idx if sims[i] > 0]
        return "\n".join(lines)
