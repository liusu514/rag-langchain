import os

# ==================== Ollama嵌入模型配置 ====================
# 从系统环境变量读取，不设置默认值
OLLAMA_BASE_URL = os.environ["OLLAMA_BASE_URL"]
EMBEDDING_MODEL = os.environ["EMBEDDING_MODEL"]

# ==================== 小米mimo API配置 ====================
# 从系统环境变量读取，不设置默认值
MIMO_API_KEY = os.environ["MIMO_API_KEY"]
MIMO_API_BASE = os.environ["MIMO_API_BASE"]
MIMO_MODEL = os.environ["MIMO_MODEL"]

# ==================== Chroma配置 ====================
CHROMA_PERSIST_DIR = os.environ["CHROMA_PERSIST_DIR"]
COLLECTION_NAME = os.environ["COLLECTION_NAME"]

# ==================== RAG参数配置 ====================
CHUNK_SIZE = int(os.environ["CHUNK_SIZE"])
CHUNK_OVERLAP = int(os.environ["CHUNK_OVERLAP"])
TOP_K = int(os.environ["TOP_K"])
