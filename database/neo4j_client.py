from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
import logging
from config.settings import settings

logger = logging.getLogger(__name__)

class Neo4jClient:
    """Neo4jデータベースクライアント"""
    
    def __init__(self):
        """Neo4jクライアントを初期化"""
        self.config = settings.get_neo4j_config()
        self.driver = None
        self._connect()
    
    def _connect(self):
        """Neo4jデータベースに接続"""
        try:
            self.driver = GraphDatabase.driver(
                self.config["uri"],
                auth=(self.config["user"], self.config["password"])
            )
            # 接続テスト
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info("Neo4jデータベースに正常に接続しました")
        except Exception as e:
            logger.error(f"Neo4j接続エラー: {e}")
            raise
    
    def close(self):
        """接続を閉じる"""
        if self.driver:
            self.driver.close()
    
    def test_connection(self) -> bool:
        """接続テスト"""
        try:
            with self.driver.session() as session:
                result = session.run("RETURN 1 as test")
                return result.single()["test"] == 1
        except Exception as e:
            logger.error(f"接続テスト失敗: {e}")
            return False
    
    def get_database_info(self) -> Dict[str, Any]:
        """データベース情報を取得"""
        try:
            with self.driver.session() as session:
                # ノード数とリレーションシップ数を取得
                node_count = session.run("MATCH (n) RETURN count(n) as count").single()["count"]
                rel_count = session.run("MATCH ()-[r]->() RETURN count(r) as count").single()["count"]
                
                # ラベル一覧を取得
                labels = session.run("CALL db.labels() YIELD label RETURN collect(label) as labels").single()["labels"]
                
                # リレーションシップタイプ一覧を取得
                rel_types = session.run("CALL db.relationshipTypes() YIELD relationshipType RETURN collect(relationshipType) as types").single()["types"]
                
                return {
                    "node_count": node_count,
                    "relationship_count": rel_count,
                    "labels": labels,
                    "relationship_types": rel_types
                }
        except Exception as e:
            logger.error(f"データベース情報取得エラー: {e}")
            return {}
    
    def search_nodes_by_text(self, text: str, limit: int = 10) -> List[Dict[str, Any]]:
        """テキストでノードを検索"""
        try:
            with self.driver.session() as session:
                # プロパティにテキストが含まれるノードを検索
                query = """
                MATCH (n)
                WHERE any(prop in keys(n) WHERE toString(n[prop]) CONTAINS $text)
                RETURN n, labels(n) as labels
                LIMIT $limit
                """
                result = session.run(query, text=text, limit=limit)
                return [{"node": dict(record["n"]), "labels": record["labels"]} for record in result]
        except Exception as e:
            logger.error(f"ノード検索エラー: {e}")
            return []
    
    def get_subgraph(self, node_id: str, depth: int = 2) -> Dict[str, Any]:
        """指定されたノードのサブグラフを取得"""
        try:
            with self.driver.session() as session:
                query = """
                MATCH path = (start)-[*1..$depth]-(related)
                WHERE id(start) = $node_id
                RETURN path
                LIMIT 100
                """
                result = session.run(query, node_id=int(node_id), depth=depth)
                
                nodes = set()
                relationships = set()
                
                for record in result:
                    path = record["path"]
                    for node in path.nodes:
                        nodes.add((node.id, dict(node), list(node.labels)))
                    for rel in path.relationships:
                        relationships.add((rel.id, rel.type, rel.start_node.id, rel.end_node.id, dict(rel)))
                
                return {
                    "nodes": [{"id": n[0], "properties": n[1], "labels": n[2]} for n in nodes],
                    "relationships": [{"id": r[0], "type": r[1], "start": r[2], "end": r[3], "properties": r[4]} for r in relationships]
                }
        except Exception as e:
            logger.error(f"サブグラフ取得エラー: {e}")
            return {"nodes": [], "relationships": []}
    
    def execute_cypher(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Cypherクエリを実行"""
        try:
            with self.driver.session() as session:
                if parameters is None:
                    parameters = {}
                result = session.run(query, **parameters)
                return [dict(record) for record in result]
        except Exception as e:
            logger.error(f"Cypherクエリ実行エラー: {e}")
            return []
    
    def create_sample_data(self):
        """サンプルデータを作成"""
        try:
            with self.driver.session() as session:
                # サンプルデータの作成
                session.run("""
                CREATE (alice:Person {name: 'Alice', age: 30, occupation: 'Engineer'})
                CREATE (bob:Person {name: 'Bob', age: 25, occupation: 'Designer'})
                CREATE (charlie:Person {name: 'Charlie', age: 35, occupation: 'Manager'})
                CREATE (project:Project {name: 'Graph RAG Project', description: 'A project using graph database and RAG'})
                CREATE (tech:Technology {name: 'Neo4j', category: 'Database'})
                CREATE (tech2:Technology {name: 'vLLM', category: 'AI'})
                CREATE (tech3:Technology {name: 'LangChain', category: 'Framework'})
                
                CREATE (alice)-[:WORKS_ON]->(project)
                CREATE (bob)-[:WORKS_ON]->(project)
                CREATE (charlie)-[:MANAGES]->(project)
                CREATE (project)-[:USES]->(tech)
                CREATE (project)-[:USES]->(tech2)
                CREATE (project)-[:USES]->(tech3)
                CREATE (alice)-[:KNOWS]->(bob)
                CREATE (bob)-[:KNOWS]->(charlie)
                """)
                logger.info("サンプルデータを作成しました")
        except Exception as e:
            logger.error(f"サンプルデータ作成エラー: {e}")
    
    def clear_database(self):
        """データベースをクリア"""
        try:
            with self.driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
                logger.info("データベースをクリアしました")
        except Exception as e:
            logger.error(f"データベースクリアエラー: {e}")

# シングルトンインスタンス
neo4j_client = Neo4jClient()
