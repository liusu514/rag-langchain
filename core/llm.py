from langchain_openai import ChatOpenAI
from config.settings import MIMO_API_KEY, MIMO_API_BASE, MIMO_MODEL


class LLMService:
    """LLM服务封装 - 使用小米mimo API"""

    def __init__(self):
        self._llm = None

    def get_llm(self):
        """获取LLM实例（单例模式）"""
        if self._llm is None:
            self._llm = ChatOpenAI(
                model=MIMO_MODEL,
                api_key=MIMO_API_KEY,
                base_url=MIMO_API_BASE,
                streaming=True
            )
        return self._llm

    def reset_llm(self):
        """重置LLM配置"""
        self._llm = None
        return self.get_llm()


# 全局实例
llm_service = LLMService()


def get_llm():
    """获取LLM的便捷函数"""
    return llm_service.get_llm()
