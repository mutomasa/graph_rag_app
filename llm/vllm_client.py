import requests
import json
import logging
from typing import List, Dict, Any, Optional
from langchain.llms.base import LLM
from langchain.callbacks.manager import CallbackManagerForLLMRun
from config.settings import settings

logger = logging.getLogger(__name__)

class VLLMClient:
    """vLLMサーバークライアント"""
    
    def __init__(self):
        """vLLMクライアントを初期化"""
        self.config = settings.get_vllm_config()
        self.base_url = self.config["server_url"]
        self.model_name = self.config["model_name"]
    
    def test_connection(self) -> bool:
        """vLLMサーバーとの接続テスト"""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"vLLM接続テスト失敗: {e}")
            return False
    
    def get_models(self) -> List[Dict[str, Any]]:
        """利用可能なモデル一覧を取得"""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=10)
            if response.status_code == 200:
                return response.json().get("data", [])
            return []
        except Exception as e:
            logger.error(f"モデル一覧取得エラー: {e}")
            return []
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: float = 1.0,
        stream: bool = False
    ) -> Dict[str, Any]:
        """ChatCompletion APIを呼び出し"""
        try:
            payload = {
                "model": self.model_name,
                "messages": messages,
                "temperature": temperature or self.config["temperature"],
                "max_tokens": max_tokens or self.config["max_tokens"],
                "top_p": top_p,
                "stream": stream
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=60,
                stream=stream
            )
            
            if response.status_code == 200:
                if stream:
                    return response
                else:
                    return response.json()
            else:
                logger.error(f"ChatCompletion API エラー: {response.status_code} - {response.text}")
                return {"error": f"API error: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"ChatCompletion API呼び出しエラー: {e}")
            return {"error": str(e)}
    
    def generate_text(self, prompt: str, **kwargs) -> str:
        """テキスト生成（シンプル版）"""
        messages = [{"role": "user", "content": prompt}]
        result = self.chat_completion(messages, **kwargs)
        
        if "error" in result:
            return f"エラー: {result['error']}"
        
        try:
            return result["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as e:
            logger.error(f"レスポンス解析エラー: {e}")
            return "レスポンス解析エラー"

class VLLMLangChainWrapper(LLM):
    """LangChain用のvLLMラッパー"""
    
    def __init__(self):
        super().__init__()
        self.vllm_client = VLLMClient()
    
    @property
    def _llm_type(self) -> str:
        return "vllm"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs
    ) -> str:
        """LangChainのLLMインターフェース実装"""
        return self.vllm_client.generate_text(prompt, **kwargs)
    
    @property
    def _identifying_params(self) -> Dict[str, Any]:
        """識別パラメータ"""
        return {
            "model_name": self.vllm_client.model_name,
            "server_url": self.vllm_client.base_url
        }

# シングルトンインスタンス
vllm_client = VLLMClient()
langchain_vllm = VLLMLangChainWrapper()
