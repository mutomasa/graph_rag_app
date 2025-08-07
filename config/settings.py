import os
from typing import Optional
from dotenv import load_dotenv

# .envファイルを読み込み
load_dotenv()

class Settings:
    """アプリケーション設定クラス"""
    
    # Neo4j設定
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "password")
    
    # vLLM設定
    VLLM_SERVER_URL: str = os.getenv("VLLM_SERVER_URL", "http://localhost:8000/v1")
    VLLM_MODEL_NAME: str = os.getenv("VLLM_MODEL_NAME", "qwen-8b")
    
    # RAG設定
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "2048"))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    TOP_K: int = int(os.getenv("TOP_K", "5"))
    
    # グラフ検索設定
    MAX_GRAPH_DEPTH: int = int(os.getenv("MAX_GRAPH_DEPTH", "3"))
    MAX_NODES_TO_RETRIEVE: int = int(os.getenv("MAX_NODES_TO_RETRIEVE", "20"))
    
    @classmethod
    def get_neo4j_config(cls) -> dict:
        """Neo4j接続設定を取得"""
        return {
            "uri": cls.NEO4J_URI,
            "user": cls.NEO4J_USER,
            "password": cls.NEO4J_PASSWORD
        }
    
    @classmethod
    def get_vllm_config(cls) -> dict:
        """vLLM設定を取得"""
        return {
            "server_url": cls.VLLM_SERVER_URL,
            "model_name": cls.VLLM_MODEL_NAME,
            "max_tokens": cls.MAX_TOKENS,
            "temperature": cls.TEMPERATURE
        }

# グローバル設定インスタンス
settings = Settings()
