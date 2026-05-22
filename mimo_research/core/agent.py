"""MiMo Research Agent - Core Agent Module."""

import asyncio
import json
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import httpx
from rich.console import Console

from .config import Config

console = Console()

@dataclass
class Paper:
    """Represents a research paper."""
    id: str
    title: str
    authors: List[str]
    abstract: str
    url: str
    published: str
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

class ResearchAgent:
    """Main research agent class."""
    
    def __init__(self, api_key: str = None, config: Config = None):
        self.api_key = api_key
        self.config = config or Config.load()
        
        if not self.api_key:
            raise ValueError("API key is required")
        
        self.client = httpx.AsyncClient(
            base_url=self.config.mimo.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=self.config.mimo.timeout
        )
        
        console.print("[green]✓[/green] Research Agent initialized")
    
    async def search(self, query: str, max_results: int = 10) -> List[Paper]:
        """Search for papers using natural language query."""
        
        # Use MiMo to understand and expand the query
        expanded_query = await self._expand_query(query)
        
        # Search across sources (simplified for example)
        papers = []
        
        # Score and rank papers using MiMo
        scored_papers = await self._score_papers(papers, query)
        
        return scored_papers[:max_results]
    
    async def analyze_paper(self, paper_id: str) -> Analysis:
        """Analyze a specific paper in depth."""
        
        # Fetch paper details
        paper = await self._fetch_paper(paper_id)
        
        # Analyze using MiMo
        analysis = await self._analyze_with_mimo(paper)
        
        return analysis
    
    async def summarize(self, topic: str, style: str = "academic") -> str:
        """Generate a comprehensive summary on a topic."""
        
        # Search for relevant papers
        papers = await self.search(topic, max_results=10)
        
        # Generate summary using MiMo
        summary = await self._generate_summary(papers, style)
        
        return summary
    
    async def ask(self, question: str, context_papers: List[Paper] = None) -> QAResponse:
        """Ask a question about research."""
        
        # Search for relevant papers if no context provided
        if not context_papers:
            context_papers = await self.search(question, max_results=5)
        
        # Generate answer using MiMo
        response = await self._answer_question(question, context_papers)
        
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
            for i, p in enumerate(papers[:20])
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
        
        # Simplified implementation
        return Paper(
            id=paper_id,
            title="Sample Paper",
            authors=["Author 1", "Author 2"],
            abstract="This is a sample paper abstract.",
            url=f"https://arxiv.org/abs/{paper_id}",
            published="2026-01-01",
            source="arxiv"
        )
    
    async def _analyze_with_mimo(self, paper: Paper) -> Analysis:
        """Analyze paper using MiMo."""
        
        prompt = f"""You are an expert research paper analyzer. Analyze the following paper and provide detailed insights.

Paper Title: {paper.title}
Abstract: {paper.abstract}

Please provide:
1. Key contributions (list)
2. Methodology description
3. Main results
4. Future work directions (list)
5. Innovation score (0-10)
6. Strengths (list)
7. Limitations (list)
8. Related papers (list)
9. Key findings (list)

Response format (JSON):
{{
    "contributions": ["contribution1", "contribution2"],
    "methodology": "description",
    "results": "description",
    "future_work": ["direction1", "direction2"],
    "innovation_score": 8.5,
    "strengths": ["strength1", "strength2"],
    "limitations": ["limitation1", "limitation2"],
    "related_papers": ["paper1", "paper2"],
    "key_finding": ["finding1", "finding2"]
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
        
        return Analysis(
            paper_id=paper.id,
            contributions=result["contributions"],
            methodology=result["methodology"],
            results=result["results"],
            future_work=result["future_work"],
            innovation_score=result["innovation_score"],
            strengths=result["strengths"],
            limitations=result["limitations"],
            related_papers=result["related_papers"],
            key_findings=result["key_findings"]
        )
    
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
