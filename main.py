#!/usr/bin/env python3
"""
MiMo AI Research Agent
A powerful AI-powered research assistant using Xiaomi MiMo models.
"""

import os
import sys
import json
import yaml
import asyncio
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime

# Third-party imports
import httpx
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

# Local imports
from mimo_research.core.agent import ResearchAgent
from mimo_research.core.config import Config
from mimo_research.sources.arxiv import ArxivSource
from mimo_research.sources.semantic_scholar import SemanticScholarSource
from mimo_research.analysis.paper_analyzer import PaperAnalyzer
from mimo_research.visualization.knowledge_graph import KnowledgeGraph
from mimo_research.utils.logger import setup_logger

console = Console()
logger = setup_logger(__name__)

@dataclass
class Paper:
    """Represents a research paper."""
    id: str
    title: str
    authors: List[str]
    abstract: str
    url: str
    published: datetime
    source: str
    relevance_score: float = 0.0
    ai_summary: str = ""
    citations: int = 0
    categories: List[str] = None
    
    def __post_init__(self):
        if self.categories is None:
            self.categories = []

@dataclass
class Analysis:
    """Represents paper analysis results."""
    paper_id: str
    contributions: List[str]
    methodology: str
    results: str
    future_work: List[str]
    innovation_score: float
    strengths: List[str]
    limitations: List[str]
    related_papers: List[str]
    key_findings: List[str]

@dataclass
class QAResponse:
    """Represents a Q&A response."""
    question: str
    response: str
    citations: List[str]
    confidence: float
    reasoning: str

class MiMoResearchAgent:
    """Main research agent class."""
    
    def __init__(self, api_key: str = None, config_path: str = "config.yaml"):
        self.api_key = api_key or os.getenv("MIMO_API_KEY")
        if not self.api_key:
            raise ValueError("MIMO_API_KEY is required")
        
        self.config = Config.load(config_path)
        self.client = httpx.AsyncClient(
            base_url=self.config.mimo.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        
        # Initialize sources
        self.sources = {
            "arxiv": ArxivSource(),
            "semantic_scholar": SemanticScholarSource(
                api_key=os.getenv("S2_API_KEY")
            )
        }
        
        # Initialize analyzers
        self.analyzer = PaperAnalyzer(self.client, self.config)
        self.graph_builder = KnowledgeGraph()
        
        console.print("[green]✓[/green] MiMo Research Agent initialized")
    
    async def search(
        self,
        query: str,
        max_results: int = 10,
        date_range: str = None,
        sources: List[str] = None
    ) -> List[Paper]:
        """Search for papers using natural language query."""
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Searching papers...", total=None)
            
            # Use MiMo to understand and expand the query
            expanded_query = await self._expand_query(query)
            
            # Search across sources
            papers = []
            search_sources = sources or list(self.sources.keys())
            
            for source_name in search_sources:
                if source_name in self.sources:
                    source = self.sources[source_name]
                    results = await source.search(
                        expanded_query,
                        max_results=max_results // len(search_sources),
                        date_range=date_range
                    )
                    papers.extend(results)
            
            # Score and rank papers using MiMo
            scored_papers = await self._score_papers(papers, query)
            
            progress.update(task, description=f"Found {len(scored_papers)} papers")
        
        return scored_papers[:max_results]
    
    async def analyze_paper(self, paper_id: str) -> Analysis:
        """Analyze a specific paper in depth."""
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Analyzing paper...", total=None)
            
            # Fetch paper details
            paper = await self._fetch_paper(paper_id)
            
            # Analyze using MiMo
            analysis = await self.analyzer.analyze(paper)
            
            progress.update(task, description="Analysis complete")
        
        return analysis
    
    async def summarize(
        self,
        topic: str,
        max_papers: int = 10,
        style: str = "academic"
    ) -> str:
        """Generate a comprehensive summary on a topic."""
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Generating summary...", total=None)
            
            # Search for relevant papers
            papers = await self.search(topic, max_results=max_papers)
            
            # Generate summary using MiMo
            summary = await self._generate_summary(papers, style)
            
            progress.update(task, description="Summary generated")
        
        return summary
    
    async def build_knowledge_graph(
        self,
        topic: str,
        depth: int = 2,
        include_citations: bool = True
    ):
        """Build a visual knowledge graph."""
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Building knowledge graph...", total=None)
            
            # Search for papers
            papers = await self.search(topic, max_results=50)
            
            # Build graph
            graph = await self.graph_builder.build(
                papers,
                depth=depth,
                include_citations=include_citations
            )
            
            progress.update(task, description=f"Graph with {len(graph.nodes)} nodes built")
        
        return graph
    
    async def ask(
        self,
        question: str,
        context_papers: List[Paper] = None
    ) -> QAResponse:
        """Ask a question about research."""
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Processing question...", total=None)
            
            # Search for relevant papers if no context provided
            if not context_papers:
                context_papers = await self.search(question, max_results=5)
            
            # Generate answer using MiMo
            response = await self._answer_question(question, context_papers)
            
            progress.update(task, description="Answer generated")
        
        return response
    
    async def _expand_query(self, query: str) -> str:
        """Use MiMo to expand and improve search query."""
        
        prompt = f"""You are a research query optimizer. Given the following natural language query about research, 
expand it into a more effective search query that will find relevant academic papers.

Original query: {query}

Please provide an expanded query that:
1. Includes relevant technical terms
2. Considers synonyms and related concepts
3. Maintains the original intent
4. Is optimized for academic search engines

Expanded query:"""
        
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.config.mimo.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 200,
                "temperature": 0.3
            }
        )
        
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    
    async def _score_papers(self, papers: List[Paper], original_query: str) -> List[Paper]:
        """Score papers based on relevance to original query."""
        
        if not papers:
            return []
        
        # Create scoring prompt
        papers_text = "\n".join([
            f"{i+1}. {p.title} - {p.abstract[:200]}..."
            for i, p in enumerate(papers[:20])  # limit for token efficiency
        ])
        
        prompt = f"""You are a research paper relevance scorer. Rate each paper's relevance to the query.

Query: {original_query}

Papers:
{papers_text}

For each paper, provide a relevance score from 0.0 to 1.0.

Response format (JSON):
{{"scores": [0.95, 0.87, 0.72, ...]}}"""
        
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.config.mimo.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 500,
                "temperature": 0.1
            }
        )
        
        data = response.json()
        scores = json.loads(data["choices"][0]["message"]["content"])["scores"]
        
        # Apply scores
        for paper, score in zip(papers[:len(scores)], scores):
            paper.relevance_score = score
        
        # Sort by relevance
        papers.sort(key=lambda p: p.relevance_score, reverse=True)
        
        return papers
    
    async def _fetch_paper(self, paper_id: str) -> Paper:
        """Fetch paper details from source."""
        
        # Try each source
        for source in self.sources.values():
            try:
                paper = await source.fetch(paper_id)
                if paper:
                    return paper
            except Exception as e:
                logger.warning(f"Failed to fetch from {source}: {e}")
        
        raise ValueError(f"Paper {paper_id} not found in any source")
    
    async def _generate_summary(self, papers: List[Paper], style: str) -> str:
        """Generate a comprehensive summary."""
        
        papers_text = "\n\n".join([
            f"## {p.title}\n\n{p.abstract}\n\nKey findings: {p.ai_summary}"
            for p in papers[:10]
        ])
        
        prompt = f"""You are an expert research summarizer. Create a comprehensive summary of the following research papers.

Style: {style}

Papers:
{papers_text}

Please provide:
1. Overview of the research area
2. Key themes and trends
3. Major findings and contributions
4. Gaps and future directions
5. Practical implications

Summary:"""
        
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.config.mimo.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000,
                "temperature": 0.7
            }
        )
        
        data = response.json()
        return data["choices"][0]["message"]["content"]
    
    async def _answer_question(self, question: str, papers: List[Paper]) -> QAResponse:
        """Answer a question using paper context."""
        
        context = "\n\n".join([
            f"Paper: {p.title}\nAbstract: {p.abstract}"
            for p in papers[:5]
        ])
        
        prompt = f"""You are a research assistant. Answer the following question based on the provided research papers.

Question: {question}

Context Papers:
{context}

Please provide:
1. A clear, comprehensive answer
2. Citations to specific papers
3. Your confidence level (0.0 to 1.0)
4. Your reasoning process

Response format (JSON):
{{
    "answer": "Your detailed answer here",
    "citations": ["Paper Title 1", "Paper Title 2"],
    "confidence": 0.85,
    "reasoning": "Your reasoning process"
}}"""
        
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.config.mimo.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1500,
                "temperature": 0.5
            }
        )
        
        data = response.json()
        result = json.loads(data["choices"][0]["message"]["content"])
        
        return QAResponse(
            question=question,
            response=result["answer"],
            citations=result["citations"],
            confidence=result["confidence"],
            reasoning=result["reasoning"]
        )
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

def main():
    """CLI entry point."""
    
    import argparse
    
    parser = argparse.ArgumentParser(
        description="MiMo AI Research Agent - Intelligent research assistant"
    )
    parser.add_argument(
        "command",
        choices=["search", "analyze", "summarize", "graph", "chat"],
        help="Command to execute"
    )
    parser.add_argument("query", nargs="?", help="Search query or paper ID")
    parser.add_argument("--max-results", type=int, default=10)
    parser.add_argument("--style", default="academic")
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--output", help="Output file path")
    parser.add_argument("--config", default="config.yaml")
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = MiMoResearchAgent(config_path=args.config)
    
    try:
        if args.command == "search":
            results = asyncio.run(agent.search(
                args.query,
                max_results=args.max_results
            ))
            
            # Display results
            table = Table(title="Search Results")
            table.add_column("Score", style="cyan")
            table.add_column("Title", style="green")
            table.add_column("Authors", style="yellow")
            table.add_column("Source", style="magenta")
            
            for paper in results:
                table.add_row(
                    f"{paper.relevance_score:.2f}",
                    paper.title[:60] + "..." if len(paper.title) > 60 else paper.title,
                    ", ".join(paper.authors[:2]) + ("..." if len(paper.authors) > 2 else ""),
                    paper.source
                )
            
            console.print(table)
        
        elif args.command == "analyze":
            analysis = asyncio.run(agent.analyze_paper(args.query))
            
            console.print(Panel(
                f"[bold]Innovation Score:[/bold] {analysis.innovation_score}/10\n\n"
                f"[bold]Key Contributions:[/bold]\n" + "\n".join(f"• {c}" for c in analysis.contributions) + "\n\n"
                f"[bold]Methodology:[/bold]\n{analysis.methodology}\n\n"
                f"[bold]Strengths:[/bold]\n" + "\n".join(f"• {s}" for s in analysis.strengths) + "\n\n"
                f"[bold]Limitations:[/bold]\n" + "\n".join(f"• {l}" for l in analysis.limitations),
                title=f"Analysis: {args.query}"
            ))
        
        elif args.command == "summarize":
            summary = asyncio.run(agent.summarize(
                args.query,
                style=args.style
            ))
            
            console.print(Markdown(summary))
        
        elif args.command == "graph":
            graph = asyncio.run(agent.build_knowledge_graph(
                args.query,
                depth=args.depth
            ))
            
            output = args.output or f"knowledge_graph_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            graph.export_html(output)
            console.print(f"[green]✓[/green] Knowledge graph saved to {output}")
        
        elif args.command == "chat":
            console.print("[bold green]MiMo Research Chat[/bold green]")
            console.print("Type 'quit' to exit\n")
            
            while True:
                question = console.input("[cyan]You:[/cyan] ")
                if question.lower() in ["quit", "exit", "q"]:
                    break
                
                response = asyncio.run(agent.ask(question))
                
                console.print(f"\n[bold green]MiMo:[/bold green] {response.response}\n")
                console.print(f"[dim]Confidence: {response.confidence:.2%}[/dim]")
                console.print(f"[dim]Sources: {', '.join(response.citations)}[/dim]\n")
    
    finally:
        asyncio.run(agent.close())

if __name__ == "__main__":
    main()
