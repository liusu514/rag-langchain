from langchain_classic.chains import ConversationalRetrievalChain
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_core.prompts import PromptTemplate
from langchain_core.callbacks import StreamingStdOutCallbackHandler
from core.llm import get_llm
from core.vectorstore import vectorstore_service


# 自定义提示词模板
CUSTOM_PROMPT_TEMPLATE = """你是一个智能助手，请根据以下规则回答用户的问题。

规则：
1. 首先，尝试基于提供的上下文信息回答问题
2. 如果上下文中有相关信息，请基于上下文回答，并在回答前标注"【基于文档】"
3. 如果上下文中没有相关信息，请使用你自身的知识来回答，并在回答前标注"【基于AI知识】"
4. 用中文回答

上下文信息:
{context}

用户问题: {question}

中文回答:"""


class RAGChainService:
    """RAG对话链服务"""

    def __init__(self):
        self._chain = None
        self._memory = None

    def _create_prompt(self):
        """创建自定义提示词模板"""
        return PromptTemplate(
            template=CUSTOM_PROMPT_TEMPLATE,
            input_variables=["context", "question"]
        )

    def _create_memory(self):
        """创建对话记忆（保留最近10轮对话）"""
        memory = ConversationBufferWindowMemory(
            memory_key="chat_history",
            return_messages=True,
            k=10
        )
        memory.output_key = "answer"
        return memory

    def get_chain(self):
        """获取RAG对话链"""
        if self._chain is None:
            llm = get_llm()
            retriever = vectorstore_service.get_retriever()
            self._memory = self._create_memory()
            prompt = self._create_prompt()

            self._chain = ConversationalRetrievalChain.from_llm(
                llm=llm,
                retriever=retriever,
                memory=self._memory,
                return_source_documents=True,
                combine_docs_chain_kwargs={"prompt": prompt}
            )
            # 显式设置 output_key
            self._chain.output_key = "answer"
        return self._chain

    def query(self, question):
        """执行查询"""
        chain = self.get_chain()
        result = chain({"question": question})
        return result

    def query_stream(self, question, callback_handler=None):
        """执行流式查询"""
        chain = self.get_chain()
        # 如果有回调处理器，创建新的LLM实例用于流式输出
        if callback_handler:
            from langchain_openai import ChatOpenAI
            from config.settings import MIMO_API_KEY, MIMO_API_BASE, MIMO_MODEL
            streaming_llm = ChatOpenAI(
                model=MIMO_MODEL,
                api_key=MIMO_API_KEY,
                base_url=MIMO_API_BASE,
                streaming=True,
                callbacks=[callback_handler]
            )
            # 临时替换链中的LLM（通过 llm_chain 访问）
            original_llm = chain.combine_docs_chain.llm_chain.llm
            chain.combine_docs_chain.llm_chain.llm = streaming_llm
            try:
                result = chain({"question": question})
                return result
            finally:
                # 恢复原始LLM
                chain.combine_docs_chain.llm_chain.llm = original_llm
        else:
            return self.query(question)

    def clear_memory(self):
        """清空对话记忆"""
        if self._memory:
            self._memory.clear()
        self._chain = None


# 全局实例
rag_chain_service = RAGChainService()
