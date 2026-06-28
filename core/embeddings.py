from langchain_ollama import OllamaEmbeddings
from config.settings import OLLAMA_BASE_URL, EMBEDDING_MODEL


class EmbeddingService:
    """嵌入模型服务封装 - 使用langchain-ollama包"""

    def __init__(self):
        self.model = None

    def get_embedding_model(self):
        """获取Ollama嵌入模型实例（单例模式）"""
        if self.model is None:
            self.model = OllamaEmbeddings(
                model=EMBEDDING_MODEL,
                base_url=OLLAMA_BASE_URL
            )
        return self.model


# 全局实例
embedding_service = EmbeddingService()


def get_embedding():
    """获取嵌入模型的便捷函数"""
    return embedding_service.get_embedding_model()
