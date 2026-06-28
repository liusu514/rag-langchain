import streamlit as st
from core.rag_chain import rag_chain_service
from core.vectorstore import vectorstore_service
from utils.document_loader import load_document
from utils.text_splitter import split_documents
from langchain_core.callbacks import StreamingStdOutCallbackHandler
import tempfile
import os


# 自定义流式输出回调处理器
class StreamlitCallbackHandler(StreamingStdOutCallbackHandler):
    """Streamlit流式输出回调处理器"""

    def __init__(self, placeholder):
        self.placeholder = placeholder
        self.text = ""

    def on_llm_new_token(self, token: str, **kwargs) -> None:
        """收到新token时更新显示"""
        self.text += token
        # 使用空字符串，直接显示文本，更简洁
        self.placeholder.markdown(self.text)

    def on_llm_end(self, response, **kwargs) -> None:
        """LLM结束"""
        self.placeholder.markdown(self.text)


# ==================== 页面配置 ====================
st.set_page_config(
    page_title="RAG智能对话助手",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================== 自定义样式 ====================
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ==================== 初始化Session State ====================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "show_sources" not in st.session_state:
    st.session_state.show_sources = True


# ==================== 侧边栏 ====================
with st.sidebar:
    st.image("https://img.icons8.com/color/96/chat.png", width=64)
    st.title("📚 知识库管理")
    st.divider()

    # 文件上传区域
    st.subheader("上传文档")
    uploaded_files = st.file_uploader(
        "选择文件",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True,
        help="支持PDF、TXT、DOCX格式"
    )

    # 处理按钮
    if uploaded_files:
        if st.button("📥 处理文档", type="primary", use_container_width=True):
            with st.spinner("正在处理文档..."):
                try:
                    # 创建临时目录存储上传文件
                    with tempfile.TemporaryDirectory() as tmp_dir:
                        temp_files = []

                        # 保存上传的文件
                        for file in uploaded_files:
                            temp_path = os.path.join(tmp_dir, file.name)
                            with open(temp_path, "wb") as f:
                                f.write(file.getvalue())
                            temp_files.append(temp_path)

                        # 加载所有文档
                        all_docs = []
                        for temp_path in temp_files:
                            docs = load_document(temp_path)
                            all_docs.extend(docs)

                        # 分割文档
                        chunks = split_documents(all_docs)

                        # 添加到向量数据库（带查重）
                        result = vectorstore_service.add_documents(chunks)

                    # 根据查重结果显示不同的消息
                    if result['duplicates'] > 0 and result['added'] == 0:
                        st.warning(f"⚠️ 所有文档内容已存在于知识库中，未添加任何新内容")
                    elif result['duplicates'] > 0:
                        st.info(f"ℹ️ 已跳过 {result['duplicates']} 个重复文档块，新增 {result['added']} 个文档块")
                    else:
                        st.success(f"✅ 成功处理 {len(uploaded_files)} 个文件，新增 {result['added']} 个文档块")
                        st.balloons()

                except Exception as e:
                    st.error(f"❌ 处理失败: {str(e)}")

    st.divider()

    # 知识库概览 - 统计和文档管理放在一起
    doc_count = vectorstore_service.get_doc_count()
    doc_list = vectorstore_service.list_documents()
    file_count = len(doc_list)

    st.caption(f"📊 {doc_count} 个文档块 / {file_count} 个文件")

    # 文档列表 - 使用 expander 动效
    with st.expander("文档列表", expanded=False):
        if not doc_list:
            st.info("知识库暂无文档")
        else:
            for doc in doc_list:
                # 每个文档用 expander 包裹，点击展开详情
                with st.expander(f"📄 {doc['filename']}", expanded=False):
                    st.caption(f"上传时间: {doc['upload_time']} | 共 {doc['chunk_count']} 个块")

                    if st.button("删除", key=f"del_{doc['filename']}", use_container_width=True):
                        deleted = vectorstore_service.delete_document(doc['filename'])
                        st.success(f"已删除 {doc['filename']}（{deleted}个块）")
                        st.rerun()

                    # 显示文档内容详情
                    contents = vectorstore_service.get_document_content(doc['filename'])
                    for i, item in enumerate(contents, 1):
                        with st.container():
                            st.markdown(f"**块 {i}:**")
                            st.text_area(
                                "内容",
                                value=item['content'],
                                height=120,
                                disabled=True,
                                key=f"content_{doc['filename']}_{i}"
                            )

    # 清空知识库按钮 - 随着 expander 下移
    if st.button("清空知识库", use_container_width=True):
        st.session_state.show_clear_confirm = True

    # 清空知识库二次确认
    if st.session_state.get("show_clear_confirm", False):
        st.warning("⚠️ 确认清空整个知识库？此操作不可恢复！")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认清空", type="primary", use_container_width=True):
                vectorstore_service.clear()
                st.session_state.show_clear_confirm = False
                st.success("知识库已清空")
                st.rerun()
        with col2:
            if st.button("取消", use_container_width=True):
                st.session_state.show_clear_confirm = False
                st.rerun()

    st.divider()

    # 设置选项
    st.subheader("⚙️ 设置")
    st.session_state.show_sources = st.checkbox(
        "显示参考来源",
        value=st.session_state.show_sources
    )


# ==================== 主界面 ====================
st.title("🤖 RAG智能对话助手")
st.caption("基于 Ollama嵌入 + Chroma向量库 + 小米mimo API | 上传文档，智能问答")


# 显示历史消息
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # 显示参考来源
        if message["role"] == "assistant" and "sources" in message:
            if st.session_state.show_sources and message["sources"]:
                with st.expander("📎 参考来源", expanded=False):
                    for i, source in enumerate(message["sources"], 1):
                        st.markdown(f"**文档 {i}:**")
                        st.text(source["content"][:300] + "..." if len(source["content"]) > 300 else
                                source["content"])
                        st.caption(f"来源: {source.get('source', '未知')}")
                        st.divider()


# 用户输入
if prompt := st.chat_input("💬 请输入您的问题..."):
    # 添加用户消息
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # 生成助手回复
    with st.chat_message("assistant"):
        message_placeholder = st.empty()

        # 创建流式输出回调处理器
        callback_handler = StreamlitCallbackHandler(message_placeholder)

        with st.spinner("思考中..."):
            try:
                # 调用RAG链（流式输出）
                result = rag_chain_service.query_stream(prompt, callback_handler)

                answer = result["answer"]
                source_docs = result.get("source_documents", [])

                # 准备来源数据
                sources = []
                if source_docs:
                    for doc in source_docs:
                        sources.append({
                            "content": doc.page_content,
                            "source": doc.metadata.get("source", "未知")
                        })

                # 保存到历史记录
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

                # 显示来源（如果开启）
                if st.session_state.show_sources and sources:
                    with st.expander("📎 参考来源", expanded=False):
                        for i, source in enumerate(sources, 1):
                            st.markdown(f"**文档 {i}:**")
                            st.text(source["content"][:300] + "..." if len(source["content"]) > 300 else
                                    source["content"])
                            st.caption(f"来源: {source['source']}")
                            st.divider()

            except Exception as e:
                error_msg = f"抱歉，处理您的问题时出现错误: {str(e)}"
                message_placeholder.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg
                })
