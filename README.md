# Graph RAG Application

グラフデータベース（Neo4j）とvLLMサーバーを使用したRAG（Retrieval-Augmented Generation）アプリケーションです。

## 機能

- StreamlitベースのWebインターフェース
- Neo4jグラフデータベースとの連携
- vLLMサーバーとのChatCompletion API連携
- LangChainを使用したRAGパイプライン
- グラフデータの可視化

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -e .
```

### 2. 環境変数の設定

`.env`ファイルを作成し、以下の環境変数を設定してください：

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
VLLM_SERVER_URL=http://localhost:8000/v1
```

### 3. Neo4jの起動

Neo4jデータベースが起動していることを確認してください。

### 4. vLLMサーバーの起動

vLLMサーバーが起動していることを確認してください。

### 5. アプリケーションの起動

```bash
streamlit run app.py
```

## 使用方法

1. ブラウザで `http://localhost:8501` にアクセス
2. サイドバーでNeo4j接続設定を確認
3. クエリを入力してグラフRAGを実行
4. 結果とグラフ可視化を確認

## プロジェクト構造

```
graphrag_app/
├── app.py                 # メインStreamlitアプリケーション
├── config/
│   └── settings.py        # 設定管理
├── database/
│   └── neo4j_client.py    # Neo4j接続・操作
├── llm/
│   └── vllm_client.py     # vLLMサーバー連携
├── rag/
│   ├── graph_retriever.py # グラフ検索
│   └── chain.py          # RAGチェーン
├── utils/
│   └── visualization.py   # グラフ可視化
└── data/
    └── sample_data.cypher # サンプルデータ
```
