from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader
)
import os


class DocumentLoader:
    """文档加载器"""

    # 支持的文件类型及对应加载器
    LOADER_MAP = {
        ".pdf": PyPDFLoader,
        ".txt": TextLoader,
        ".docx": Docx2txtLoader,
    }

    @classmethod
    def load_file(cls, file_path):
        """加载单个文件"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        loader_class = cls.LOADER_MAP.get(ext)

        if loader_class is None:
            raise ValueError(f"不支持的文件格式: {ext}")

        # TextLoader 在 Windows 上默认使用 GBK 编码，需要指定 UTF-8
        if loader_class == TextLoader:
            loader = loader_class(file_path, encoding="utf-8")
        else:
            loader = loader_class(file_path)
        return loader.load()

    @classmethod
    def load_multiple_files(cls, file_paths):
        """加载多个文件"""
        all_documents = []
        for file_path in file_paths:
            try:
                docs = cls.load_file(file_path)
                all_documents.extend(docs)
            except Exception as e:
                print(f"加载文件失败 {file_path}: {str(e)}")
        return all_documents


# 便捷函数
def load_document(file_path):
    """加载文档的便捷函数"""
    return DocumentLoader.load_file(file_path)
