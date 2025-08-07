import streamlit as st
import logging
import sys
import os

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# インポート
from config.settings import settings
from database.neo4j_client import neo4j_client
from llm.vllm_client import vllm_client
from rag.chain import graph_rag_chain
from rag.graph_retriever import graph_retriever
from utils.visualization import graph_visualizer

# ページ設定
st.set_page_config(
    page_title="Graph RAG Application",
    page_icon="🕸️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# カスタムCSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .status-success {
        color: #28a745;
        font-weight: bold;
    }
    .status-error {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """メインアプリケーション"""
    
    # ヘッダー
    st.markdown('<h1 class="main-header">🕸️ Graph RAG Application</h1>', unsafe_allow_html=True)
    
    # サイドバー
    with st.sidebar:
        st.header("🔧 設定")
        
        # 接続状態の確認
        st.subheader("接続状態")
        
        # Neo4j接続確認
        neo4j_status = "🟢 接続済み" if neo4j_client.test_connection() else "🔴 未接続"
        st.write(f"Neo4j: {neo4j_status}")
        
        # vLLM接続確認
        vllm_status = "🟢 接続済み" if vllm_client.test_connection() else "🔴 未接続"
        st.write(f"vLLM: {vllm_status}")
        
        st.divider()
        
        # データベース操作
        st.subheader("データベース操作")
        
        if st.button("📊 サンプルデータ作成"):
            with st.spinner("サンプルデータを作成中..."):
                try:
                    neo4j_client.create_sample_data()
                    st.success("サンプルデータを作成しました！")
                except Exception as e:
                    st.error(f"エラー: {e}")
        
        if st.button("🗑️ データベースクリア"):
            if st.checkbox("本当にクリアしますか？"):
                with st.spinner("データベースをクリア中..."):
                    try:
                        neo4j_client.clear_database()
                        st.success("データベースをクリアしました！")
                    except Exception as e:
                        st.error(f"エラー: {e}")
        
        st.divider()
        
        # 設定
        st.subheader("RAG設定")
        top_k = st.slider("検索ノード数", 1, 20, 5)
        max_depth = st.slider("グラフ深さ", 1, 5, 2)
        
        st.divider()
        
        # 情報
        st.subheader("ℹ️ 情報")
        st.write("**Graph RAG Application**")
        st.write("Neo4j + vLLM + LangChain")
        st.write("Version: 0.1.0")
    
    # メインコンテンツ
    tab1, tab2, tab3, tab4 = st.tabs(["💬 RAG チャット", "🔍 グラフ検索", "📊 データベース情報", "📈 グラフ可視化"])
    
    with tab1:
        rag_chat_tab(top_k)
    
    with tab2:
        graph_search_tab()
    
    with tab3:
        database_info_tab()
    
    with tab4:
        graph_visualization_tab()

def rag_chat_tab(top_k: int):
    """RAGチャットタブ"""
    st.header("💬 Graph RAG チャット")
    
    # チャット履歴の初期化
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # チャット履歴の表示
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # ユーザー入力
    if prompt := st.chat_input("質問を入力してください..."):
        # ユーザーメッセージを追加
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # アシスタントの回答を生成
        with st.chat_message("assistant"):
            with st.spinner("回答を生成中..."):
                try:
                    # RAGクエリを実行
                    result = graph_rag_chain.query(prompt, top_k=top_k)
                    
                    # 回答を表示
                    st.markdown(result["answer"])
                    
                    # ソース情報を表示
                    if result.get("sources"):
                        with st.expander("📚 参照情報"):
                            for i, source in enumerate(result["sources"], 1):
                                st.write(f"**{i}.** {source}")
                    
                    # アシスタントメッセージを追加
                    st.session_state.messages.append({"role": "assistant", "content": result["answer"]})
                    
                except Exception as e:
                    error_msg = f"エラーが発生しました: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

def graph_search_tab():
    """グラフ検索タブ"""
    st.header("🔍 グラフ検索")
    
    # 検索クエリ
    search_query = st.text_input("検索クエリを入力してください")
    
    if st.button("🔍 検索") and search_query:
        with st.spinner("検索中..."):
            try:
                # ノードを検索
                nodes = graph_retriever.search_relevant_nodes(search_query)
                
                if nodes:
                    st.success(f"{len(nodes)}個のノードが見つかりました")
                    
                    # 検索結果を表示
                    for i, node_data in enumerate(nodes, 1):
                        node = node_data["node"]
                        labels = node_data["labels"]
                        
                        with st.expander(f"{i}. {node.get('name', node.get('id', 'Unknown'))} ({':'.join(labels)})"):
                            st.json(node)
                            
                            # リレーションシップを表示
                            if node.get('id'):
                                relationships = graph_retriever.get_node_relationships(str(node['id']))
                                if relationships:
                                    st.subheader("関連ノード")
                                    for rel in relationships:
                                        st.write(f"- **{rel['relationship_type']}**: {rel['related_node'].get('name', 'Unknown')}")
                else:
                    st.warning("関連するノードが見つかりませんでした")
                    
            except Exception as e:
                st.error(f"検索エラー: {e}")

def database_info_tab():
    """データベース情報タブ"""
    st.header("📊 データベース情報")
    
    try:
        # データベース情報を取得
        db_info = neo4j_client.get_database_info()
        
        if db_info:
            # 基本統計
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("ノード数", db_info.get("node_count", 0))
            
            with col2:
                st.metric("リレーションシップ数", db_info.get("relationship_count", 0))
            
            with col3:
                st.metric("ラベル種類", len(db_info.get("labels", [])))
            
            with col4:
                st.metric("リレーションシップ種類", len(db_info.get("relationship_types", [])))
            
            # ラベル一覧
            if db_info.get("labels"):
                st.subheader("ノードラベル")
                for label in db_info["labels"]:
                    st.write(f"- {label}")
            
            # リレーションシップタイプ一覧
            if db_info.get("relationship_types"):
                st.subheader("リレーションシップタイプ")
                for rel_type in db_info["relationship_types"]:
                    st.write(f"- {rel_type}")
        else:
            st.warning("データベース情報を取得できませんでした")
            
    except Exception as e:
        st.error(f"データベース情報取得エラー: {e}")

def graph_visualization_tab():
    """グラフ可視化タブ"""
    st.header("📈 グラフ可視化")
    
    # 可視化オプション
    viz_type = st.selectbox(
        "可視化タイプ",
        ["全体グラフ", "サブグラフ", "統計情報"]
    )
    
    if viz_type == "全体グラフ":
        if st.button("📊 全体グラフを表示"):
            with st.spinner("グラフを生成中..."):
                try:
                    # 全ノードとリレーションシップを取得
                    query = """
                    MATCH (n)
                    OPTIONAL MATCH (n)-[r]-(m)
                    RETURN n, r, m
                    LIMIT 100
                    """
                    
                    results = neo4j_client.execute_cypher(query)
                    
                    # ノードとリレーションシップを分離
                    nodes = []
                    relationships = []
                    seen_nodes = set()
                    
                    for record in results:
                        # 開始ノード
                        if record.get('n') and record['n'].get('id') not in seen_nodes:
                            nodes.append(record['n'])
                            seen_nodes.add(record['n'].get('id'))
                        
                        # 終了ノード
                        if record.get('m') and record['m'].get('id') not in seen_nodes:
                            nodes.append(record['m'])
                            seen_nodes.add(record['m'].get('id'))
                        
                        # リレーションシップ
                        if record.get('r'):
                            relationships.append(record['r'])
                    
                    if nodes:
                        # グラフを生成
                        fig = graph_visualizer.create_network_graph(nodes, relationships)
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # 統計情報を表示
                        graph_visualizer.display_graph_stats(nodes, relationships)
                    else:
                        st.warning("表示するデータがありません")
                        
                except Exception as e:
                    st.error(f"グラフ生成エラー: {e}")
    
    elif viz_type == "サブグラフ":
        # ノードID入力
        node_id = st.text_input("ノードIDを入力してください")
        depth = st.slider("深さ", 1, 3, 2)
        
        if st.button("🔍 サブグラフを表示") and node_id:
            with st.spinner("サブグラフを生成中..."):
                try:
                    subgraph = graph_retriever.get_context_subgraph([node_id], depth)
                    
                    if subgraph.get("nodes"):
                        # サブグラフを生成
                        fig = graph_visualizer.create_simple_graph(subgraph["nodes"], subgraph["relationships"])
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # 統計情報を表示
                        graph_visualizer.display_graph_stats(subgraph["nodes"], subgraph["relationships"])
                    else:
                        st.warning("サブグラフが見つかりませんでした")
                        
                except Exception as e:
                    st.error(f"サブグラフ生成エラー: {e}")
    
    elif viz_type == "統計情報":
        st.subheader("📊 グラフ統計")
        
        try:
            # 全ノードとリレーションシップを取得
            query = """
            MATCH (n)
            OPTIONAL MATCH (n)-[r]-(m)
            RETURN n, r, m
            LIMIT 200
            """
            
            results = neo4j_client.execute_cypher(query)
            
            # ノードとリレーションシップを分離
            nodes = []
            relationships = []
            seen_nodes = set()
            
            for record in results:
                # 開始ノード
                if record.get('n') and record['n'].get('id') not in seen_nodes:
                    nodes.append(record['n'])
                    seen_nodes.add(record['n'].get('id'))
                
                # 終了ノード
                if record.get('m') and record['m'].get('id') not in seen_nodes:
                    nodes.append(record['m'])
                    seen_nodes.add(record['m'].get('id'))
                
                # リレーションシップ
                if record.get('r'):
                    relationships.append(record['r'])
            
            if nodes:
                graph_visualizer.display_graph_stats(nodes, relationships)
            else:
                st.warning("統計情報を表示するデータがありません")
                
        except Exception as e:
            st.error(f"統計情報取得エラー: {e}")

if __name__ == "__main__":
    main()
