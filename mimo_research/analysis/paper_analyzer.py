"""MiMo Research Agent - Paper Analyzer Module."""

import json
from typing import List, Dict, Any
import httpx

from ..core.agent import Paper, Analysis
from ..core.config import Config

class PaperAnalyzer:
    """Analyzes research papers using MiMo."""
    
    def __init__(self, client: httpx.AsyncClient, config: Config):
        self.client = client
        self.config = config
    
    async def analyze(self, paper: Paper) -> Analysis:
        """Analyze a paper and extract insights."""
        
        prompt = f"""You are an expert research paper analyzer. Analyze the following paper and provide detailed insights.

Paper Title: {paper.title}
Authors: {', '.join(paper.authors)}
Abstract: {paper.abstract}
Source: {paper.source}
Categories: {', '.join(paper.categories)}

Please provide a comprehensive analysis in JSON format:

{{
    "contributions": ["List of key contributions"],
    "methodology": "Description of the methodology used",
    "results": "Summary of main results and findings",
    "future_work": ["List of suggested future research directions"],
    "innovation_score": 8.5,
    "strengths": ["List of paper strengths"],
    "limitations": ["List of paper limitations"],
    "related_papers": ["List of related paper topics"],
    "key_findings": ["List of key findings"]
}}

Provide only the JSON response, no additional text."""
        
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.config.mimo.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000,
                "temperature": 0.5
            }
        )
        
        data = response.json()
        result = json.loads(data["choices"][0]["message"]["content"])
        
        return Analysis(
            paper_id=paper.id,
            contributions=result.get("contributions", []),
            methodology=result.get("methodology", ""),
            results=result.get("results", ""),
            future_work=result.get("future_work", []),
            innovation_score=result.get("innovation_score", 0.0),
            strengths=result.get("strengths", []),
            limitations=result.get("limitations", []),
            related_papers=result.get("related_papers", []),
            key_findings=result.get("key_findings", [])
        )
    
    async def compare_papers(self, papers: List[Paper]) -> Dict[str, Any]:
        """Compare multiple papers and find relationships."""
        
        papers_text = "\n\n".join([
            f"Paper {i+1}: {p.title}\nAbstract: {p.abstract}"
            for i, p in enumerate(papers[:5])
        ])
        
        prompt = f"""Compare the following research papers and identify relationships, similarities, and differences.

Papers:
{papers_text}

Please provide a comparison in JSON format:

{{
    "similarities": ["List of common themes and approaches"],
    "differences": ["List of key differences"],
    "relationships": [
        {{
            "paper1": "Paper 1 title",
            "paper2": "Paper 2 title",
            "relationship": "Description of relationship"
        }}
    ],
    "combined_insights": "Insights from combining these papers",
    "research_gaps": ["Identified research gaps"]
}}

Provide only the JSON response, no additional text."""
        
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
        return json.loads(data["choices"][0]["message"]["content"])
    
    async def extract_keywords(self, paper: Paper) -> List[str]:
        """Extract keywords from a paper."""
        
        prompt = f"""Extract the most important keywords and key phrases from this research paper.

Title: {paper.title}
Abstract: {paper.abstract}

Please provide a list of 10-15 relevant keywords that capture the main topics, methods, and contributions.

Response format (JSON):
{{
    "keywords": ["keyword1", "keyword2", "keyword3", ...]
}}

Provide only the JSON response, no additional text."""
        
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.config.mimo.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 500,
                "temperature": 0.3
            }
        )
        
        data = response.json()
        result = json.loads(data["choices"][0]["message"]["content"])
        
        return result.get("keywords", [])
    
    async def generate_citation(self, paper: Paper, style: str = "apa") -> str:
        """Generate a citation for a paper."""
        
        prompt = f"""Generate a citation for this research paper in {style.upper()} style.

Title: {paper.title}
Authors: {', '.join(paper.authors)}
Published: {paper.published}
URL: {paper.url}

Please provide the citation in {style.upper()} format.

Response format (JSON):
{{
    "citation": "The formatted citation"
}}

Provide only the JSON response, no additional text."""
        
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.config.mimo.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 300,
                "temperature": 0.3
            }
        )
        
        data = response.json()
        result = json.loads(data["choices"][0]["message"]["content"])
        
        return result.get("citation", "")
