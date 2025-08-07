from typing import List, Dict, Any, Optional
import logging
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain.schema import BaseRetriever, Document
from llm.vllm_client import langchain_vllm
from rag.graph_retriever import graph_retriever

logger = logging.getLogger(__name__)

class GraphRetrieverAdapter(BaseRetriever):
    """グラフリトリーバーをLangChainのBaseRetrieverに適合させるアダプター"""
    
    def get_relevant_documents(self, query: str) -> List[Document]:
        """クエリに関連するドキュメントを取得"""
        try:
            nodes = graph_retriever.search_relevant_nodes(query)
            documents = []
            
            for node_data in nodes:
                node = node_data["node"]
                labels = node_data["labels"]
                
                # ノードの情報をテキストとしてフォーマット
                content = graph_retriever.format_context_for_llm([node_data])
                
                # メタデータを作成
                metadata = {
                    "node_id": node.get("id"),
                    "labels": labels,
                    "properties": node
                }
                
                documents.append(Document(page_content=content, metadata=metadata))
            
            return documents
            
        except Exception as e:
            logger.error(f"ドキュメント取得エラー: {e}")
            return []
    
    async def aget_relevant_documents(self, query: str) -> List[Document]:
        """非同期版（現在は同期版と同じ実装）"""
        return self.get_relevant_documents(query)

class GraphRAGChain:
    """グラフRAGチェーン"""
    
    def __init__(self):
        """RAGチェーンを初期化"""
        self.retriever = GraphRetrieverAdapter()
        self.llm = langchain_vllm
        
        # プロンプトテンプレート
        self.prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""
以下のグラフデータベースからの情報を参考にして、質問に答えてください。

グラフデータベースの情報:
{context}

質問: {question}

回答:"""
        )
        
        # LangChainチェーン
        self.chain = LLMChain(
            llm=self.llm,
            prompt=self.prompt_template
        )
    
    def query(self, question: str, top_k: int = 5) -> Dict[str, Any]:
        """RAGクエリを実行"""
        try:
            # 関連ドキュメントを取得
            documents = self.retriever.get_relevant_documents(question)
            
            if not documents:
                return {
                    "answer": "関連する情報が見つかりませんでした。",
                    "context": "",
                    "sources": []
                }
            
            # コンテキストを結合
            context_parts = []
            sources = []
            
            for doc in documents[:top_k]:
                context_parts.append(doc.page_content)
                sources.append(doc.metadata)
            
            context = "\n\n".join(context_parts)
            
            # LLMで回答生成
            response = self.chain.run({
                "context": context,
                "question": question
            })
            
            return {
                "answer": response.strip(),
                "context": context,
                "sources": sources
            }
            
        except Exception as e:
            logger.error(f"RAGクエリエラー: {e}")
            return {
                "answer": f"エラーが発生しました: {str(e)}",
                "context": "",
                "sources": []
            }
    
    def query_with_graph_context(self, question: str, node_ids: List[str] = None) -> Dict[str, Any]:
        """グラフコンテキストを考慮したクエリ"""
        try:
            # 基本的な検索
            basic_result = self.query(question)
            
            # グラフコンテキストを追加
            if node_ids:
                subgraph = graph_retriever.get_context_subgraph(node_ids)
                graph_context = self._format_subgraph_for_context(subgraph)
                
                # グラフコンテキストを含む拡張プロンプト
                extended_prompt = f"""
以下のグラフデータベースからの情報を参考にして、質問に答えてください。

基本情報:
{basic_result['context']}

グラフ構造情報:
{graph_context}

質問: {question}

回答:"""
                
                # 拡張回答を生成
                extended_response = self.llm.generate_text(extended_prompt)
                
                return {
                    "answer": extended_response,
                    "context": basic_result["context"],
                    "graph_context": graph_context,
                    "sources": basic_result["sources"],
                    "subgraph": subgraph
                }
            
            return basic_result
            
        except Exception as e:
            logger.error(f"グラフコンテキストクエリエラー: {e}")
            return {
                "answer": f"エラーが発生しました: {str(e)}",
                "context": "",
                "sources": []
            }
    
    def _format_subgraph_for_context(self, subgraph: Dict[str, Any]) -> str:
        """サブグラフをコンテキスト用にフォーマット"""
        if not subgraph.get("nodes") and not subgraph.get("relationships"):
            return "グラフ構造情報はありません。"
        
        context_parts = []
        
        # ノード情報
        if subgraph.get("nodes"):
            context_parts.append("ノード:")
            for node in subgraph["nodes"]:
                context_parts.append(f"  - {node}")
        
        # リレーションシップ情報
        if subgraph.get("relationships"):
            context_parts.append("リレーションシップ:")
            for rel in subgraph["relationships"]:
                context_parts.append(f"  - {rel}")
        
        return "\n".join(context_parts)
    
    def get_chain_info(self) -> Dict[str, Any]:
        """チェーンの情報を取得"""
        return {
            "retriever_type": "GraphRetriever",
            "llm_type": "vLLM",
            "prompt_template": self.prompt_template.template,
            "max_context_length": 2048  # 設定可能
        }

# シングルトンインスタンス
graph_rag_chain = GraphRAGChain()
