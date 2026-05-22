#!/usr/bin/env python3
"""
Example: Using MiMo Research Agent for AI Research
Demonstrates key features of the research agent.
"""

import asyncio
import os
from datetime import datetime

# Set API key
os.environ["MIMO_API_KEY"] = "your_api_key_here"

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

console = Console()

async def example_search():
    """Example: Search for papers."""
    
    console.print("\n[bold blue]📚 Example 1: Searching for Papers[/bold blue]")
    console.print("=" * 50)
    
    from mimo_research.core.agent import ResearchAgent
    
    agent = ResearchAgent(api_key=os.getenv("MIMO_API_KEY"))
    
    try:
        # Search for papers on a topic
        console.print("\n🔍 Searching for: 'large language models fine-tuning'")
        
        # Note: This would make actual API calls with a real API key
        # papers = await agent.search("large language models fine-tuning", max_results=5)
        
        # Mock results for demonstration
        mock_papers = [
            {
                "title": "Efficient Fine-Tuning of Large Language Models",
                "authors": ["Alice Johnson", "Bob Smith"],
                "score": 0.95,
                "source": "arxiv"
            },
            {
                "title": "LoRA: Low-Rank Adaptation of Large Language Models",
                "authors": ["Edward Hu", "Yelong Shen"],
                "score": 0.92,
                "source": "semantic_scholar"
            },
            {
                "title": "QLoRA: Efficient Finetuning of Quantized LLMs",
                "authors": ["Tim Dettmers", "Artidoro Pagnoni"],
                "score": 0.89,
                "source": "arxiv"
            }
        ]
        
        for i, paper in enumerate(mock_papers, 1):
            console.print(f"\n{i}. [green]{paper['title']}[/green]")
            console.print(f"   Authors: {', '.join(paper['authors'])}")
            console.print(f"   Score: {paper['score']:.2f}")
            console.print(f"   Source: {paper['source']}")
        
        console.print(f"\n✅ Found {len(mock_papers)} relevant papers")
    
    finally:
        await agent.close()

async def example_analysis():
    """Example: Analyze a paper."""
    
    console.print("\n[bold blue]🔬 Example 2: Paper Analysis[/bold blue]")
    console.print("=" * 50)
    
    console.print("\n📄 Analyzing: 'Attention Is All You Need'")
    
    # Mock analysis results
    analysis = {
        "innovation_score": 9.2,
        "contributions": [
            "Introduced the Transformer architecture",
            "Demonstrated self-attention mechanism superiority",
            "Achieved state-of-the-art results on translation tasks"
        ],
        "methodology": "Proposed a novel encoder-decoder architecture using multi-head self-attention",
        "strengths": [
            "Parallelizable training",
            "Better long-range dependency modeling",
            "Simpler architecture than RNNs"
        ],
        "limitations": [
            "Quadratic complexity with sequence length",
            "Requires large amounts of training data",
            "Positional encoding is fixed"
        ]
    }
    
    console.print(f"\n🎯 Innovation Score: [cyan]{analysis['innovation_score']}/10[/cyan]")
    
    console.print("\n[bold]Key Contributions:[/bold]")
    for contrib in analysis["contributions"]:
        console.print(f"  • {contrib}")
    
    console.print("\n[bold]Strengths:[/bold]")
    for strength in analysis["strengths"]:
        console.print(f"  ✅ {strength}")
    
    console.print("\n[bold]Limitations:[/bold]")
    for limitation in analysis["limitations"]:
        console.print(f"  ⚠️ {limitation}")

async def example_knowledge_graph():
    """Example: Build knowledge graph."""
    
    console.print("\n[bold blue]📊 Example 3: Knowledge Graph[/bold blue]")
    console.print("=" * 50)
    
    console.print("\n🕸️ Building knowledge graph for: 'transformer architecture'")
    
    # Mock graph statistics
    stats = {
        "nodes": 25,
        "edges": 48,
        "clusters": 4,
        "topics": ["attention", "transformers", "language models", "computer vision"]
    }
    
    console.print(f"\n📈 Graph Statistics:")
    console.print(f"  • Nodes: {stats['nodes']} papers")
    console.print(f"  • Edges: {stats['edges']} connections")
    console.print(f"  • Clusters: {stats['clusters']} topic groups")
    
    console.print("\n🎨 Topic Clusters:")
    for topic in stats["topics"]:
        console.print(f"  • {topic}")
    
    console.print("\n💾 Export options:")
    console.print("  • HTML (interactive)")
    console.print("  • PNG (static image)")
    console.print("  • JSON (data format)")

async def example_qa():
    """Example: Q&A session."""
    
    console.print("\n[bold blue]💬 Example 4: Research Q&A[/bold blue]")
    console.print("=" * 50)
    
    questions = [
        {
            "q": "What are the main challenges in scaling LLMs?",
            "a": "The main challenges include computational cost, memory requirements, data quality, and training stability.",
            "confidence": 0.92,
            "citations": 3
        },
        {
            "q": "How does RLHF improve model alignment?",
            "a": "RLHF uses human feedback to train a reward model, which then guides the LLM to generate more helpful and harmless responses.",
            "confidence": 0.88,
            "citations": 5
        }
    ]
    
    for qa in questions:
        console.print(f"\n❓ [cyan]{qa['q']}[/cyan]")
        console.print(f"\n🤖 {qa['a']}")
        console.print(f"\n   Confidence: {qa['confidence']:.0%}")
        console.print(f"   Citations: {qa['citations']} papers")

async def main():
    """Run all examples."""
    
    console.print(Panel(
        "[bold green]🧠 MiMo AI Research Agent - Examples[/bold green]\n\n"
        "This demonstrates the key features of the research agent.",
        title="Welcome",
        border_style="blue"
    ))
    
    await example_search()
    await example_analysis()
    await example_knowledge_graph()
    await example_qa()
    
    console.print("\n" + "=" * 50)
    console.print("[bold green]🎉 All examples completed![/bold green]")
    console.print("\nTo use the agent with real data:")
    console.print("1. Get API key from platform.xiaomimimo.com")
    console.print("2. Set MIMO_API_KEY environment variable")
    console.print("3. Run: python main.py search 'your topic'")

if __name__ == "__main__":
    asyncio.run(main())
