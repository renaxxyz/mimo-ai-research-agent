"""MiMo Research Agent - arXiv Source Module."""

import asyncio
import httpx
from typing import List, Optional
from datetime import datetime
import xml.etree.ElementTree as ET

from ..core.agent import Paper

class ArxivSource:
    """arXiv paper source."""
    
    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"
        self.client = httpx.AsyncClient(timeout=30)
    
    async def search(
        self,
        query: str,
        max_results: int = 10,
        categories: List[str] = None,
        date_range: str = None,
        sort_by: str = "relevance"
    ) -> List[Paper]:
        """Search arXiv for papers."""
        
        # Build search query
        search_query = self._build_query(query, categories, date_range)
        
        # Make API request
        params = {
            "search_query": search_query,
            "start": 0,
            "max_results": max_results,
            "sortBy": sort_by,
            "sortOrder": "descending"
        }
        
        response = await self.client.get(self.base_url, params=params)
        
        if response.status_code != 200:
            raise Exception(f"arXiv API error: {response.status_code}")
        
        # Parse XML response
        papers = self._parse_response(response.text)
        
        return papers
    
    async def fetch(self, paper_id: str) -> Optional[Paper]:
        """Fetch a specific paper by ID."""
        
        # Clean paper ID
        paper_id = paper_id.replace("arxiv:", "").strip()
        
        # Make API request
        params = {
            "id_list": paper_id,
            "max_results": 1
        }
        
        response = await self.client.get(self.base_url, params=params)
        
        if response.status_code != 200:
            return None
        
        papers = self._parse_response(response.text)
        
        return papers[0] if papers else None
    
    def _build_query(
        self,
        query: str,
        categories: List[str] = None,
        date_range: str = None
    ) -> str:
        """Build arXiv search query."""
        
        # Clean query
        query = query.strip()
        
        # Add category filter if specified
        if categories:
            category_filter = " OR ".join([f"cat:{cat}" for cat in categories])
            query = f"({query}) AND ({category_filter})"
        
        # Add date range if specified
        if date_range:
            # Parse date range (e.g., "2024-2026")
            try:
                start_year, end_year = date_range.split("-")
                date_filter = f"submittedDate:[{start_year}0101 TO {end_year}1231]"
                query = f"({query}) AND {date_filter}"
            except ValueError:
                pass  # Ignore invalid date range
        
        return query
    
    def _parse_response(self, xml_text: str) -> List[Paper]:
        """Parse arXiv XML response."""
        
        papers = []
        
        # Define namespace
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "arxiv": "http://arxiv.org/schemas/atom"
        }
        
        try:
            root = ET.fromstring(xml_text)
            
            for entry in root.findall("atom:entry", ns):
                # Extract paper information
                paper_id = entry.find("atom:id", ns).text.split("/abs/")[-1]
                title = entry.find("atom:title", ns).text.strip().replace("\n", " ")
                abstract = entry.find("atom:summary", ns).text.strip().replace("\n", " ")
                
                # Extract authors
                authors = []
                for author in entry.findall("atom:author", ns):
                    name = author.find("atom:name", ns).text
                    authors.append(name)
                
                # Extract URL
                url = entry.find("atom:id", ns).text
                
                # Extract published date
                published = entry.find("atom:published", ns).text
                published_dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
                
                # Extract categories
                categories = []
                for category in entry.findall("atom:category", ns):
                    categories.append(category.get("term"))
                
                # Create paper object
                paper = Paper(
                    id=paper_id,
                    title=title,
                    authors=authors,
                    abstract=abstract,
                    url=url,
                    published=published_dt.isoformat(),
                    source="arxiv",
                    categories=categories
                )
                
                papers.append(paper)
        
        except ET.ParseError as e:
            print(f"XML parsing error: {e}")
        
        return papers
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
