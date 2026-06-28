from langchain_classic.chains import ConversationalRetrievalChain
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_core.prompts import PromptTemplate
from core.llm import get_llm
from core.vectorstore import vectorstore_service


# 自定义提示词模板
CUSTOM_PROMPT_TEMPLATE = """基于以下提供的上下文信息来回答用户的问题。
如果上下文中没有足够的信息来回答问题，请说明你无法基于提供的文档回答该问题，不要编造答案。

重要提示：
1. 只基于提供的上下文回答
2. 如果上下文不够，请明确告知用户
3. 用中文回答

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

    def clear_memory(self):
        """清空对话记忆"""
        if self._memory:
            self._memory.clear()
        self._chain = None


# 全局实例
rag_chain_service = RAGChainService()
