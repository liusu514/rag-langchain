from langchain_community.vectorstores import Chroma
from core.embeddings import get_embedding
from config.settings import CHROMA_PERSIST_DIR, COLLECTION_NAME
import os
import hashlib
from datetime import datetime


class VectorStoreService:
    """向量数据库服务封装"""

    def __init__(self):
        self._vectorstore = None

    def get_vectorstore(self):
        """获取或创建Chroma向量数据库实例"""
        if self._vectorstore is None:
            # 确保存储目录存在
            os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)

            embedding = get_embedding()
            self._vectorstore = Chroma(
                collection_name=COLLECTION_NAME,
                embedding_function=embedding,
                persist_directory=CHROMA_PERSIST_DIR
            )
        return self._vectorstore

    def _generate_hash(self, content):
        """生成文档内容的哈希值"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def check_duplicates(self, documents):
        """检查文档块是否已存在于向量库中"""
        vectorstore = self.get_vectorstore()
        existing_hashes = set()

        # 获取向量库中已有的所有文档的哈希值
        try:
            # 获取所有文档的元数据
            all_docs = vectorstore.get()
            if all_docs and all_docs['metadatas']:
                for metadata in all_docs['metadatas']:
                    if metadata and 'content_hash' in metadata:
                        existing_hashes.add(metadata['content_hash'])
        except Exception:
            # 如果获取失败，假设没有重复
            pass

        # 检查新文档中的重复
        new_docs = []
        duplicate_count = 0

        # 获取当前时间作为上传时间
        upload_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for doc in documents:
            content_hash = self._generate_hash(doc.page_content)
            if content_hash in existing_hashes:
                duplicate_count += 1
            else:
                # 添加哈希和上传时间到元数据
                if not hasattr(doc, 'metadata') or doc.metadata is None:
                    doc.metadata = {}
                doc.metadata['content_hash'] = content_hash
                doc.metadata['upload_time'] = upload_time
                new_docs.append(doc)
                existing_hashes.add(content_hash)  # 防止同一批次内的重复

        return {
            'total': len(documents),
            'duplicates': duplicate_count,
            'new_docs': new_docs
        }

    def add_documents(self, documents):
        """添加文档到向量数据库（带查重）"""
        # 检查重复
        result = self.check_duplicates(documents)

        if result['new_docs']:
            vectorstore = self.get_vectorstore()
            vectorstore.add_documents(result['new_docs'])

        return {
            'added': len(result['new_docs']),
            'duplicates': result['duplicates'],
            'total': result['total']
        }

    def get_retriever(self):
        """获取检索器"""
        from config.settings import TOP_K
        vectorstore = self.get_vectorstore()
        return vectorstore.as_retriever(search_kwargs={"k": TOP_K})

    def get_doc_count(self):
        """获取知识库中的文档块数量"""
        vectorstore = self.get_vectorstore()
        return vectorstore._collection.count()

    def clear(self):
        """清空向量数据库"""
        if self._vectorstore:
            # 获取所有文档ID并删除
            all_docs = self._vectorstore.get()
            if all_docs and all_docs['ids']:
                self._vectorstore._collection.delete(ids=all_docs['ids'])

    def list_documents(self):
        """按文件名分组返回文档列表"""
        vectorstore = self.get_vectorstore()
        all_docs = vectorstore.get()

        if not all_docs or not all_docs['metadatas']:
            return []

        # 按文件名分组
        doc_groups = {}
        for i, metadata in enumerate(all_docs['metadatas']):
            if metadata is None:
                continue
            source = metadata.get('source', '未知来源')
            # 提取文件名（去掉路径）
            filename = os.path.basename(source)

            if filename not in doc_groups:
                doc_groups[filename] = {
                    'filename': filename,
                    'source': source,
                    'upload_time': metadata.get('upload_time', '未知'),
                    'chunk_count': 0,
                    'ids': []
                }
            doc_groups[filename]['chunk_count'] += 1
            doc_groups[filename]['ids'].append(all_docs['ids'][i])

        return list(doc_groups.values())

    def get_document_content(self, filename):
        """获取指定文档的所有内容"""
        vectorstore = self.get_vectorstore()
        all_docs = vectorstore.get()

        if not all_docs or not all_docs['documents']:
            return []

        contents = []
        for i, metadata in enumerate(all_docs['metadatas']):
            if metadata is None:
                continue
            source = metadata.get('source', '')
            if os.path.basename(source) == filename:
                contents.append({
                    'content': all_docs['documents'][i],
                    'metadata': metadata
                })

        return contents

    def delete_document(self, filename):
        """删除指定文档的所有分块"""
        vectorstore = self.get_vectorstore()
        all_docs = vectorstore.get()

        if not all_docs or not all_docs['ids']:
            return 0

        # 找到该文档的所有ID
        ids_to_delete = []
        for i, metadata in enumerate(all_docs['metadatas']):
            if metadata is None:
                continue
            source = metadata.get('source', '')
            if os.path.basename(source) == filename:
                ids_to_delete.append(all_docs['ids'][i])

        # 删除这些ID
        if ids_to_delete:
            vectorstore._collection.delete(ids=ids_to_delete)

        return len(ids_to_delete)


# 全局实例
vectorstore_service = VectorStoreService()


def get_vectorstore():
    """获取向量数据库的便捷函数"""
    return vectorstore_service.get_vectorstore()
