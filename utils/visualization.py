import streamlit as st
import plotly.graph_objects as go
import networkx as nx
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class GraphVisualizer:
    """グラフ可視化クラス"""
    
    def __init__(self):
        """グラフ可視化を初期化"""
        self.color_map = {
            'Person': '#1f77b4',
            'Project': '#ff7f0e',
            'Technology': '#2ca02c',
            'Company': '#d62728',
            'default': '#7f7f7f'
        }
    
    def create_network_graph(self, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]]) -> go.Figure:
        """NetworkXとPlotlyを使用してグラフを作成"""
        try:
            # NetworkXグラフを作成
            G = nx.Graph()
            
            # ノードを追加
            for node in nodes:
                node_id = str(node.get('id', node.get('name', 'unknown')))
                G.add_node(node_id, **node)
            
            # エッジを追加
            for rel in relationships:
                start_id = str(rel.get('start', rel.get('from')))
                end_id = str(rel.get('end', rel.get('to')))
                rel_type = rel.get('type', 'RELATES_TO')
                G.add_edge(start_id, end_id, type=rel_type, **rel)
            
            # レイアウトを計算
            pos = nx.spring_layout(G, k=1, iterations=50)
            
            # ノードの位置と色を準備
            node_x = []
            node_y = []
            node_text = []
            node_colors = []
            
            for node in G.nodes():
                x, y = pos[node]
                node_x.append(x)
                node_y.append(y)
                
                # ノードのラベルを取得
                node_data = G.nodes[node]
                labels = node_data.get('labels', [])
                name = node_data.get('name', node_data.get('id', node))
                node_text.append(f"{name}<br>{':'.join(labels) if labels else 'Unknown'}")
                
                # 色を決定
                color = self.color_map['default']
                for label in labels:
                    if label in self.color_map:
                        color = self.color_map[label]
                        break
                node_colors.append(color)
            
            # エッジの位置を準備
            edge_x = []
            edge_y = []
            edge_text = []
            
            for edge in G.edges():
                x0, y0 = pos[edge[0]]
                x1, y1 = pos[edge[1]]
                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])
                
                edge_data = G.edges[edge]
                rel_type = edge_data.get('type', 'RELATES_TO')
                edge_text.append(rel_type)
            
            # Plotly Figureを作成
            fig = go.Figure()
            
            # エッジを追加
            fig.add_trace(go.Scatter(
                x=edge_x, y=edge_y,
                line=dict(width=0.5, color='#888'),
                hoverinfo='none',
                mode='lines',
                name='Relationships'
            ))
            
            # ノードを追加
            fig.add_trace(go.Scatter(
                x=node_x, y=node_y,
                mode='markers+text',
                hoverinfo='text',
                text=node_text,
                textposition="top center",
                marker=dict(
                    size=20,
                    color=node_colors,
                    line=dict(width=2, color='white')
                ),
                name='Nodes'
            ))
            
            # レイアウトを設定
            fig.update_layout(
                title='Graph Database Visualization',
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                plot_bgcolor='white'
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"グラフ可視化エラー: {e}")
            # エラー時の空のグラフ
            fig = go.Figure()
            fig.add_annotation(
                text="グラフの可視化に失敗しました",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            return fig
    
    def create_simple_graph(self, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]]) -> go.Figure:
        """シンプルなグラフ可視化"""
        try:
            # ノードの情報を整理
            node_ids = [str(node.get('id', i)) for i, node in enumerate(nodes)]
            node_names = [node.get('name', node.get('id', f'Node {i}')) for i, node in enumerate(nodes)]
            node_labels = [':'.join(node.get('labels', [])) for node in nodes]
            
            # エッジの情報を整理
            edge_starts = []
            edge_ends = []
            edge_types = []
            
            for rel in relationships:
                start_id = str(rel.get('start', rel.get('from')))
                end_id = str(rel.get('end', rel.get('to')))
                rel_type = rel.get('type', 'RELATES_TO')
                
                # ノードIDが存在する場合のみ追加
                if start_id in node_ids and end_id in node_ids:
                    edge_starts.append(start_id)
                    edge_ends.append(end_id)
                    edge_types.append(rel_type)
            
            # ノードの位置を計算（円形配置）
            import math
            num_nodes = len(node_ids)
            angles = [2 * math.pi * i / num_nodes for i in range(num_nodes)]
            node_x = [math.cos(angle) for angle in angles]
            node_y = [math.sin(angle) for angle in angles]
            
            # エッジの位置を計算
            edge_x = []
            edge_y = []
            
            for start_id, end_id in zip(edge_starts, edge_ends):
                start_idx = node_ids.index(start_id)
                end_idx = node_ids.index(end_id)
                
                edge_x.extend([node_x[start_idx], node_x[end_idx], None])
                edge_y.extend([node_y[start_idx], node_y[end_idx], None])
            
            # Plotly Figureを作成
            fig = go.Figure()
            
            # エッジを追加
            if edge_x:
                fig.add_trace(go.Scatter(
                    x=edge_x, y=edge_y,
                    line=dict(width=1, color='#888'),
                    hoverinfo='none',
                    mode='lines',
                    name='Relationships'
                ))
            
            # ノードを追加
            fig.add_trace(go.Scatter(
                x=node_x, y=node_y,
                mode='markers+text',
                hoverinfo='text',
                text=[f"{name}<br>{label}" for name, label in zip(node_names, node_labels)],
                textposition="top center",
                marker=dict(
                    size=15,
                    color='#1f77b4',
                    line=dict(width=2, color='white')
                ),
                name='Nodes'
            ))
            
            # レイアウトを設定
            fig.update_layout(
                title='Simple Graph Visualization',
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.2, 1.2]),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.2, 1.2]),
                plot_bgcolor='white'
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"シンプルグラフ可視化エラー: {e}")
            # エラー時の空のグラフ
            fig = go.Figure()
            fig.add_annotation(
                text="グラフの可視化に失敗しました",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            return fig
    
    def display_graph_stats(self, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]]):
        """グラフ統計情報を表示"""
        try:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("ノード数", len(nodes))
            
            with col2:
                st.metric("リレーションシップ数", len(relationships))
            
            with col3:
                # ラベル統計
                all_labels = []
                for node in nodes:
                    labels = node.get('labels', [])
                    all_labels.extend(labels)
                
                unique_labels = list(set(all_labels))
                st.metric("ラベル種類", len(unique_labels))
            
            with col4:
                # リレーションシップタイプ統計
                rel_types = [rel.get('type', 'Unknown') for rel in relationships]
                unique_rel_types = list(set(rel_types))
                st.metric("リレーションシップ種類", len(unique_rel_types))
            
            # 詳細情報
            if unique_labels:
                st.subheader("ノードラベル分布")
                label_counts = {}
                for label in all_labels:
                    label_counts[label] = label_counts.get(label, 0) + 1
                
                for label, count in sorted(label_counts.items(), key=lambda x: x[1], reverse=True):
                    st.write(f"- {label}: {count}")
            
            if unique_rel_types:
                st.subheader("リレーションシップタイプ分布")
                rel_type_counts = {}
                for rel_type in rel_types:
                    rel_type_counts[rel_type] = rel_type_counts.get(rel_type, 0) + 1
                
                for rel_type, count in sorted(rel_type_counts.items(), key=lambda x: x[1], reverse=True):
                    st.write(f"- {rel_type}: {count}")
                    
        except Exception as e:
            logger.error(f"グラフ統計表示エラー: {e}")
            st.error("グラフ統計の表示に失敗しました")

# シングルトンインスタンス
graph_visualizer = GraphVisualizer()
