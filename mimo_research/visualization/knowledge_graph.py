"""MiMo Research Agent - Knowledge Graph Visualization Module."""

import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import networkx as nx
from pyvis.network import Network

from ..core.agent import Paper

@dataclass
class GraphNode:
    """Represents a node in the knowledge graph."""
    id: str
    label: str
    title: str
    size: int = 10
    color: str = "#97c2fc"
    group: str = ""
    x: float = 0.0
    y: float = 0.0

@dataclass
class GraphEdge:
    """Represents an edge in the knowledge graph."""
    source: str
    target: str
    label: str = ""
    width: int = 1
    color: str = "#848484"

@dataclass
class KnowledgeGraph:
    """Knowledge graph for visualizing research papers."""
    
    nodes: List[GraphNode] = field(default_factory=list)
    edges: List[GraphEdge] = field(default_factory=list)
    title: str = "Research Knowledge Graph"
    
    async def build(
        self,
        papers: List[Paper],
        depth: int = 2,
        include_citations: bool = True
    ) -> "KnowledgeGraph":
        """Build a knowledge graph from papers."""
        
        # Clear existing data
        self.nodes = []
        self.edges = []
        
        # Add paper nodes
        for paper in papers:
            node = GraphNode(
                id=paper.id,
                label=paper.title[:50] + "..." if len(paper.title) > 50 else paper.title,
                title=f"{paper.title}\n\n{paper.abstract[:200]}...",
                size=max(10, min(30, paper.citations // 10)),
                color=self._get_color(paper.source),
                group=paper.source
            )
            self.nodes.append(node)
        
        # Add citation edges if requested
        if include_citations:
            await self._add_citation_edges(papers, depth)
        
        # Add topic similarity edges
        self._add_similarity_edges(papers)
        
        return self
    
    async def _add_citation_edges(self, papers: List[Paper], depth: int):
        """Add citation relationships as edges."""
        
        # This is a simplified implementation
        # In a real implementation, you would fetch citation data from APIs
        
        for i, paper1 in enumerate(papers):
            for j, paper2 in enumerate(papers):
                if i >= j:
                    continue
                
                # Check if papers are related (simplified)
                if self._are_papers_related(paper1, paper2):
                    edge = GraphEdge(
                        source=paper1.id,
                        target=paper2.id,
                        label="related",
                        width=2,
                        color="#848484"
                    )
                    self.edges.append(edge)
    
    def _add_similarity_edges(self, papers: List[Paper]):
        """Add topic similarity edges."""
        
        # Group papers by category
        category_groups = {}
        for paper in papers:
            for category in paper.categories:
                if category not in category_groups:
                    category_groups[category] = []
                category_groups[category].append(paper)
        
        # Add edges between papers in same category
        for category, group_papers in category_groups.items():
            if len(group_papers) > 1:
                for i, paper1 in enumerate(group_papers):
                    for j, paper2 in enumerate(group_papers):
                        if i >= j:
                            continue
                        
                        # Check if edge already exists
                        existing = any(
                            e.source == paper1.id and e.target == paper2.id
                            for e in self.edges
                        )
                        
                        if not existing:
                            edge = GraphEdge(
                                source=paper1.id,
                                target=paper2.id,
                                label=f"same topic: {category}",
                                width=1,
                                color="#d4d4d4"
                            )
                            self.edges.append(edge)
    
    def _are_papers_related(self, paper1: Paper, paper2: Paper) -> bool:
        """Check if two papers are related (simplified)."""
        
        # Check for common authors
        common_authors = set(paper1.authors) & set(paper2.authors)
        if common_authors:
            return True
        
        # Check for common categories
        common_categories = set(paper1.categories) & set(paper2.categories)
        if len(common_categories) >= 2:
            return True
        
        # Check for keyword similarity (simplified)
        keywords1 = set(paper1.title.lower().split())
        keywords2 = set(paper2.title.lower().split())
        common_keywords = keywords1 & keywords2
        
        if len(common_keywords) >= 3:
            return True
        
        return False
    
    def _get_color(self, source: str) -> str:
        """Get color for a source."""
        
        colors = {
            "arxiv": "#97c2fc",
            "semantic_scholar": "#ffff00",
            "google_scholar": "#fb7e81"
        }
        
        return colors.get(source, "#97c2fc")
    
    def export_html(self, output_path: str):
        """Export graph as interactive HTML."""
        
        # Create pyvis network
        net = Network(
            height="750px",
            width="100%",
            bgcolor="#222222",
            font_color="white",
            directed=True
        )
        
        # Add nodes
        for node in self.nodes:
            net.add_node(
                node.id,
                label=node.label,
                title=node.title,
                size=node.size,
                color=node.color,
                group=node.group
            )
        
        # Add edges
        for edge in self.edges:
            net.add_edge(
                edge.source,
                edge.target,
                title=edge.label,
                width=edge.width,
                color=edge.color
            )
        
        # Set options
        net.set_options("""
        {
            "nodes": {
                "borderWidth": 2,
                "borderWidthSelected": 4,
                "shape": "dot",
                "size": 10
            },
            "edges": {
                "color": {
                    "inherit": true
                },
                "smooth": {
                    "type": "continuous"
                }
            },
            "physics": {
                "forceAtlas2Based": {
                    "gravitationalConstant": -100,
                    "centralGravity": 0.005,
                    "springLength": 230,
                    "springConstant": 0.18
                },
                "maxVelocity": 146,
                "solver": "forceAtlas2Based",
                "timestep": 0.35,
                "stabilization": {
                    "enabled": true,
                    "iterations": 150
                }
            }
        }
        """)
        
        # Generate HTML
        net.save_graph(output_path)
    
    def export_json(self, output_path: str):
        """Export graph as JSON."""
        
        data = {
            "nodes": [
                {
                    "id": node.id,
                    "label": node.label,
                    "title": node.title,
                    "size": node.size,
                    "color": node.color,
                    "group": node.group
                }
                for node in self.nodes
            ],
            "edges": [
                {
                    "source": edge.source,
                    "target": edge.target,
                    "label": edge.label,
                    "width": edge.width,
                    "color": edge.color
                }
                for edge in self.edges
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def export_png(self, output_path: str):
        """Export graph as PNG (requires matplotlib)."""
        
        try:
            import matplotlib.pyplot as plt
            
            # Create NetworkX graph
            G = nx.DiGraph()
            
            # Add nodes
            for node in self.nodes:
                G.add_node(node.id, label=node.label, size=node.size, color=node.color)
            
            # Add edges
            for edge in self.edges:
                G.add_edge(edge.source, edge.target, weight=edge.width)
            
            # Create layout
            pos = nx.spring_layout(G, k=2, iterations=50)
            
            # Draw graph
            plt.figure(figsize=(12, 8))
            
            # Draw nodes
            node_colors = [G.nodes[node].get('color', '#97c2fc') for node in G.nodes()]
            node_sizes = [G.nodes[node].get('size', 10) * 100 for node in G.nodes()]
            
            nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, alpha=0.8)
            
            # Draw edges
            nx.draw_networkx_edges(G, pos, edge_color='#848484', arrows=True, arrowsize=20, alpha=0.5)
            
            # Draw labels
            labels = {node: G.nodes[node].get('label', node)[:20] for node in G.nodes()}
            nx.draw_networkx_labels(G, pos, labels, font_size=8, font_color='white')
            
            plt.title(self.title, color='white', fontsize=16)
            plt.gca().set_facecolor('#222222')
            plt.axis('off')
            
            plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#222222')
            plt.close()
        
        except ImportError:
            print("matplotlib is required for PNG export. Install with: pip install matplotlib")
