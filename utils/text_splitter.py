from langchain_text_splitters import RecursiveCharacterTextSplitter
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP


class TextSplitter:
    """文本分割器"""

    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""]
        )

    def split_documents(self, documents):
        """分割文档列表"""
        return self.splitter.split_documents(documents)

    def split_text(self, text):
        """分割纯文本"""
        return self.splitter.split_text(text)


# 便捷函数
def split_documents(documents):
    """分割文档的便捷函数"""
    splitter = TextSplitter()
    return splitter.split_documents(documents)
