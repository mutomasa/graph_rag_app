from typing import List, Dict, Any, Optional
import logging
from database.neo4j_client import neo4j_client
from config.settings import settings

logger = logging.getLogger(__name__)

class GraphRetriever:
    """グラフデータベースからの情報検索"""
    
    def __init__(self):
        """グラフリトリーバーを初期化"""
        self.max_depth = settings.MAX_GRAPH_DEPTH
        self.max_nodes = settings.MAX_NODES_TO_RETRIEVE
    
    def search_relevant_nodes(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """クエリに関連するノードを検索"""
        if top_k is None:
            top_k = settings.TOP_K
            
        try:
            # テキストベースの検索
            text_results = neo4j_client.search_nodes_by_text(query, limit=top_k)
            
            # グラフベースの検索（関連ノードの探索）
            graph_results = self._search_graph_context(query, top_k)
            
            # 結果をマージして重複を除去
            all_results = text_results + graph_results
            unique_results = self._deduplicate_results(all_results)
            
            return unique_results[:top_k]
            
        except Exception as e:
            logger.error(f"ノード検索エラー: {e}")
            return []
    
    def _search_graph_context(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """グラフコンテキストを考慮した検索"""
        try:
            # クエリに関連するノードを見つけ、その周辺のノードも取得
            query = """
            MATCH (n)
            WHERE any(prop in keys(n) WHERE toString(n[prop]) CONTAINS $query)
            WITH n, labels(n) as labels
            MATCH (n)-[*1..2]-(related)
            RETURN DISTINCT related, labels(related) as labels
            LIMIT $limit
            """
            
            results = neo4j_client.execute_cypher(query, {
                "query": query,
                "limit": top_k * 2  # より多くの候補を取得
            })
            
            return [{"node": record["related"], "labels": record["labels"]} for record in results]
            
        except Exception as e:
            logger.error(f"グラフコンテキスト検索エラー: {e}")
            return []
    
    def get_context_subgraph(self, node_ids: List[str], depth: int = 2) -> Dict[str, Any]:
        """指定されたノードのコンテキストサブグラフを取得"""
        try:
            # 複数のノードを中心としたサブグラフを取得
            query = """
            MATCH (n)
            WHERE id(n) IN $node_ids
            WITH collect(n) as center_nodes
            UNWIND center_nodes as center
            MATCH path = (center)-[*1..$depth]-(related)
            RETURN path
            LIMIT 200
            """
            
            results = neo4j_client.execute_cypher(query, {
                "node_ids": [int(nid) for nid in node_ids],
                "depth": depth
            })
            
            # パスからノードとリレーションシップを抽出
            nodes = set()
            relationships = set()
            
            for record in results:
                path = record["path"]
                # パスの解析（実際の実装ではNeo4jのパスオブジェクトを適切に処理）
                # ここでは簡略化
                pass
            
            return {
                "nodes": list(nodes),
                "relationships": list(relationships)
            }
            
        except Exception as e:
            logger.error(f"コンテキストサブグラフ取得エラー: {e}")
            return {"nodes": [], "relationships": []}
    
    def format_context_for_llm(self, nodes: List[Dict[str, Any]]) -> str:
        """LLM用にコンテキストをフォーマット"""
        if not nodes:
            return "関連する情報が見つかりませんでした。"
        
        context_parts = []
        for i, node_data in enumerate(nodes, 1):
            node = node_data["node"]
            labels = node_data["labels"]
            
            # ノードの情報を構造化
            label_str = ":".join(labels) if labels else "Unknown"
            properties = []
            
            for key, value in node.items():
                if key != "id":  # idは除外
                    properties.append(f"{key}: {value}")
            
            properties_str = ", ".join(properties)
            context_parts.append(f"{i}. [{label_str}] {properties_str}")
        
        return "\n".join(context_parts)
    
    def _deduplicate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """結果の重複を除去"""
        seen = set()
        unique_results = []
        
        for result in results:
            node = result["node"]
            # ノードのIDまたは一意の識別子で重複チェック
            node_id = node.get("id", str(node))
            
            if node_id not in seen:
                seen.add(node_id)
                unique_results.append(result)
        
        return unique_results
    
    def search_with_semantic_similarity(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """セマンティック類似性を考慮した検索（将来の拡張用）"""
        # この機能は将来的にベクトル検索やエンベディングを追加する際に実装
        # 現在は基本的なテキスト検索を使用
        return self.search_relevant_nodes(query, top_k)
    
    def get_node_relationships(self, node_id: str) -> List[Dict[str, Any]]:
        """指定されたノードのリレーションシップを取得"""
        try:
            query = """
            MATCH (n)-[r]-(related)
            WHERE id(n) = $node_id
            RETURN type(r) as type, related, labels(related) as labels
            """
            
            results = neo4j_client.execute_cypher(query, {"node_id": int(node_id)})
            return [
                {
                    "relationship_type": record["type"],
                    "related_node": record["related"],
                    "related_labels": record["labels"]
                }
                for record in results
            ]
            
        except Exception as e:
            logger.error(f"ノードリレーションシップ取得エラー: {e}")
            return []

# シングルトンインスタンス
graph_retriever = GraphRetriever()
