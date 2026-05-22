"""MiMo Research Agent - Core Configuration Module."""

import os
import yaml
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from pathlib import Path

@dataclass
class MiMoConfig:
    """MiMo API configuration."""
    api_key: str
    model: str = "mimo-v2.5-pro"
    base_url: str = "https://api.xiaomimimo.com/v1"
    max_tokens: int = 4096
    temperature: float = 0.7
    timeout: int = 60

@dataclass
class ArxivConfig:
    """arXiv source configuration."""
    enabled: bool = True
    max_results: int = 50
    categories: List[str] = field(default_factory=lambda: ["cs.AI", "cs.CL", "cs.CV", "cs.LG"])
    sort_by: str = "relevance"

@dataclass
class SemanticScholarConfig:
    """Semantic Scholar source configuration."""
    enabled: bool = True
    api_key: Optional[str] = None
    max_results: int = 30
    fields: List[str] = field(default_factory=lambda: ["title", "abstract", "authors", "citationCount", "year", "url"])

@dataclass
class GoogleScholarConfig:
    """Google Scholar source configuration."""
    enabled: bool = False
    max_results: int = 20
    proxy: Optional[str] = None

@dataclass
class SourcesConfig:
    """Research sources configuration."""
    arxiv: ArxivConfig = field(default_factory=ArxivConfig)
    semantic_scholar: SemanticScholarConfig = field(default_factory=SemanticScholarConfig)
    google_scholar: GoogleScholarConfig = field(default_factory=GoogleScholarConfig)

@dataclass
class SummarizationConfig:
    """Summarization configuration."""
    style: str = "academic"
    max_length: int = 500
    include_citations: bool = True

@dataclass
class PaperAnalysisConfig:
    """Paper analysis configuration."""
    extract_contributions: bool = True
    analyze_methodology: bool = True
    evaluate_results: bool = True
    identify_limitations: bool = True
    suggest_improvements: bool = True

@dataclass
class KnowledgeGraphConfig:
    """Knowledge graph configuration."""
    max_nodes: int = 100
    include_citations: bool = True
    layout: str = "force-directed"
    color_by: str = "topic"
    show_labels: bool = True

@dataclass
class AnalysisConfig:
    """Analysis configuration."""
    summarization: SummarizationConfig = field(default_factory=SummarizationConfig)
    paper_analysis: PaperAnalysisConfig = field(default_factory=PaperAnalysisConfig)
    knowledge_graph: KnowledgeGraphConfig = field(default_factory=KnowledgeGraphConfig)

@dataclass
class QAConfig:
    """Q&A configuration."""
    max_context_papers: int = 5
    include_citations: bool = True
    confidence_threshold: float = 0.7
    explain_reasoning: bool = True

@dataclass
class OutputConfig:
    """Output configuration."""
    directory: str = "./output"
    formats: List[str] = field(default_factory=lambda: ["markdown", "html", "json"])
    auto_open: bool = True

@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    file: str = "mimo_research.log"
    console: bool = True

@dataclass
class RateLimitConfig:
    """Rate limiting configuration."""
    requests_per_minute: int = 60
    burst_limit: int = 10

@dataclass
class CacheConfig:
    """Cache configuration."""
    enabled: bool = True
    directory: str = "./cache"
    ttl_hours: int = 24

@dataclass
class ProxyConfig:
    """Proxy configuration."""
    enabled: bool = False
    http: Optional[str] = None
    https: Optional[str] = None

@dataclass
class Config:
    """Main configuration class."""
    mimo: MiMoConfig
    sources: SourcesConfig
    analysis: AnalysisConfig
    qa: QAConfig
    output: OutputConfig
    logging: LoggingConfig
    rate_limit: RateLimitConfig
    cache: CacheConfig
    proxy: ProxyConfig
    user_agent: str = "MiMo-Research-Agent/1.0 (Academic Research)"
    
    @classmethod
    def load(cls, config_path: str = "config.yaml") -> "Config":
        """Load configuration from YAML file."""
        
        # Load from file if exists
        path = Path(config_path)
        if path.exists():
            with open(path, 'r') as f:
                data = yaml.safe_load(f)
        else:
            data = {}
        
        # Expand environment variables
        data = cls._expand_env_vars(data)
        
        # Create config objects
        mimo = MiMoConfig(**data.get('mimo', {}))
        
        sources_data = data.get('sources', {})
        sources = SourcesConfig(
            arxiv=ArxivConfig(**sources_data.get('arxiv', {})),
            semantic_scholar=SemanticScholarConfig(**sources_data.get('semantic_scholar', {})),
            google_scholar=GoogleScholarConfig(**sources_data.get('google_scholar', {}))
        )
        
        analysis_data = data.get('analysis', {})
        analysis = AnalysisConfig(
            summarization=SummarizationConfig(**analysis_data.get('summarization', {})),
            paper_analysis=PaperAnalysisConfig(**analysis_data.get('paper_analysis', {})),
            knowledge_graph=KnowledgeGraphConfig(**analysis_data.get('knowledge_graph', {}))
        )
        
        qa = QAConfig(**data.get('qa', {}))
        output = OutputConfig(**data.get('output', {}))
        logging_config = LoggingConfig(**data.get('logging', {}))
        rate_limit = RateLimitConfig(**data.get('rate_limit', {}))
        cache = CacheConfig(**data.get('cache', {}))
        proxy = ProxyConfig(**data.get('proxy', {}))
        
        return cls(
            mimo=mimo,
            sources=sources,
            analysis=analysis,
            qa=qa,
            output=output,
            logging=logging_config,
            rate_limit=rate_limit,
            cache=cache,
            proxy=proxy,
            user_agent=data.get('user_agent', "MiMo-Research-Agent/1.0 (Academic Research)")
        )
    
    @classmethod
    def _expand_env_vars(cls, data):
        """Recursively expand environment variables in config."""
        
        if isinstance(data, dict):
            return {k: cls._expand_env_vars(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [cls._expand_env_vars(item) for item in data]
        elif isinstance(data, str) and data.startswith("${") and data.endswith("}"):
            env_var = data[2:-1]
            return os.getenv(env_var, data)
        else:
            return data
    
    def save(self, config_path: str = "config.yaml"):
        """Save configuration to YAML file."""
        
        data = {
            'mimo': {
                'api_key': self.mimo.api_key,
                'model': self.mimo.model,
                'base_url': self.mimo.base_url,
                'max_tokens': self.mimo.max_tokens,
                'temperature': self.mimo.temperature,
                'timeout': self.mimo.timeout
            },
            'sources': {
                'arxiv': {
                    'enabled': self.sources.arxiv.enabled,
                    'max_results': self.sources.arxiv.max_results,
                    'categories': self.sources.arxiv.categories,
                    'sort_by': self.sources.arxiv.sort_by
                },
                'semantic_scholar': {
                    'enabled': self.sources.semantic_scholar.enabled,
                    'api_key': self.sources.semantic_scholar.api_key,
                    'max_results': self.sources.semantic_scholar.max_results,
                    'fields': self.sources.semantic_scholar.fields
                },
                'google_scholar': {
                    'enabled': self.sources.google_scholar.enabled,
                    'max_results': self.sources.google_scholar.max_results,
                    'proxy': self.sources.google_scholar.proxy
                }
            },
            'analysis': {
                'summarization': {
                    'style': self.analysis.summarization.style,
                    'max_length': self.analysis.summarization.max_length,
                    'include_citations': self.analysis.summarization.include_citations
                },
                'paper_analysis': {
                    'extract_contributions': self.analysis.paper_analysis.extract_contributions,
                    'analyze_methodology': self.analysis.paper_analysis.analyze_methodology,
                    'evaluate_results': self.analysis.paper_analysis.evaluate_results,
                    'identify_limitations': self.analysis.paper_analysis.identify_limitations,
                    'suggest_improvements': self.analysis.paper_analysis.suggest_improvements
                },
                'knowledge_graph': {
                    'max_nodes': self.analysis.knowledge_graph.max_nodes,
                    'include_citations': self.analysis.knowledge_graph.include_citations,
                    'layout': self.analysis.knowledge_graph.layout,
                    'color_by': self.analysis.knowledge_graph.color_by,
                    'show_labels': self.analysis.knowledge_graph.show_labels
                }
            },
            'qa': {
                'max_context_papers': self.qa.max_context_papers,
                'include_citations': self.qa.include_citations,
                'confidence_threshold': self.qa.confidence_threshold,
                'explain_reasoning': self.qa.explain_reasoning
            },
            'output': {
                'directory': self.output.directory,
                'formats': self.output.formats,
                'auto_open': self.output.auto_open
            },
            'logging': {
                'level': self.logging.level,
                'file': self.logging.file,
                'console': self.logging.console
            },
            'rate_limit': {
                'requests_per_minute': self.rate_limit.requests_per_minute,
                'burst_limit': self.rate_limit.burst_limit
            },
            'cache': {
                'enabled': self.cache.enabled,
                'directory': self.cache.directory,
                'ttl_hours': self.cache.ttl_hours
            },
            'proxy': {
                'enabled': self.proxy.enabled,
                'http': self.proxy.http,
                'https': self.proxy.https
            },
            'user_agent': self.user_agent
        }
        
        with open(config_path, 'w') as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)
