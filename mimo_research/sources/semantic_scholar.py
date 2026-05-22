"""MiMo Research Agent - Semantic Scholar Source Module."""

import asyncio
import httpx
from typing import List, Optional
from datetime import datetime

from ..core.agent import Paper

class SemanticScholarSource:
    """Semantic Scholar paper source."""
    
    def __init__(self, api_key: str = None):
        self.base_url = "https://api.semanticscholar.org/graph/v1"
        self.api_key = api_key
        
        headers = {}
        if api_key:
            headers["x-api-key"] = api_key
        
        self.client = httpx.AsyncClient(
            timeout=30,
            headers=headers
        )
    
    async def search(
        self,
        query: str,
        max_results: int = 10,
        fields: List[str] = None
    ) -> List[Paper]:
        """Search Semantic Scholar for papers."""
        
        if fields is None:
            fields = ["title", "abstract", "authors", "citationCount", "year", "url"]
        
        # Make API request
        params = {
            "query": query,
            "limit": max_results,
            "fields": ",".join(fields)
        }
        
        response = await self.client.get(
            f"{self.base_url}/paper/search",
            params=params
        )
        
        if response.status_code != 200:
            raise Exception(f"Semantic Scholar API error: {response.status_code}")
        
        data = response.json()
        
        # Parse response
        papers = []
        for item in data.get("data", []):
            paper = self._parse_paper(item)
            if paper:
                papers.append(paper)
        
        return papers
    
    async def fetch(self, paper_id: str) -> Optional[Paper]:
        """Fetch a specific paper by ID."""
        
        # Clean paper ID
        paper_id = paper_id.replace("s2:", "").strip()
        
        # Make API request
        params = {
            "fields": "title,abstract,authors,citationCount,year,url,externalIds"
        }
        
        response = await self.client.get(
            f"{self.base_url}/paper/{paper_id}",
            params=params
        )
        
        if response.status_code != 200:
            return None
        
        data = response.json()
        
        return self._parse_paper(data)
    
    def _parse_paper(self, data: dict) -> Optional[Paper]:
        """Parse Semantic Scholar paper data."""
        
        try:
            # Extract paper information
            paper_id = data.get("paperId", "")
            title = data.get("title", "")
            abstract = data.get("abstract", "")
            
            # Extract authors
            authors = []
            for author in data.get("authors", []):
                name = author.get("name", "")
                if name:
                    authors.append(name)
            
            # Extract URL
            url = data.get("url", "")
            
            # Extract year
            year = data.get("year")
            published = f"{year}-01-01" if year else datetime.now().isoformat()
            
            # Extract citation count
            citations = data.get("citationCount", 0)
            
            # Extract external IDs
            external_ids = data.get("externalIds", {})
            arxiv_id = external_ids.get("ArXiv")
            
            # Create paper object
            paper = Paper(
                id=paper_id,
                title=title,
                authors=authors,
                abstract=abstract or "No abstract available",
                url=url,
                published=published,
                source="semantic_scholar",
                citations=citations,
                categories=[]
            )
            
            return paper
        
        except Exception as e:
            print(f"Error parsing paper: {e}")
            return None
    
    async def get_citations(self, paper_id: str, limit: int = 10) -> List[Paper]:
        """Get papers that cite this paper."""
        
        params = {
            "fields": "title,abstract,authors,citationCount,year,url",
            "limit": limit
        }
        
        response = await self.client.get(
            f"{self.base_url}/paper/{paper_id}/citations",
            params=params
        )
        
        if response.status_code != 200:
            return []
        
        data = response.json()
        
        papers = []
        for item in data.get("data", []):
            paper = self._parse_paper(item.get("citingPaper", {}))
            if paper:
                papers.append(paper)
        
        return papers
    
    async def get_references(self, paper_id: str, limit: int = 10) -> List[Paper]:
        """Get papers referenced by this paper."""
        
        params = {
            "fields": "title,abstract,authors,citationCount,year,url",
            "limit": limit
        }
        
        response = await self.client.get(
            f"{self.base_url}/paper/{paper_id}/references",
            params=params
        )
        
        if response.status_code != 200:
            return []
        
        data = response.json()
        
        papers = []
        for item in data.get("data", []):
            paper = self._parse_paper(item.get("citedPaper", {}))
            if paper:
                papers.append(paper)
        
        return papers
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
