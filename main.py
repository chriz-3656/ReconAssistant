import asyncio
import json
import os
from typing import Dict, Any
from rich.status import Status
from rich.panel import Panel
from rich.markdown import Markdown

from core.link_crawler import LinkCrawler
from analysis.ai_analyzer import AIAnalyzer
from output.report_generator import ReportGenerator

class ReconAssistant:
    def __init__(self, target_url: str, groq_api_key: str, depth: int = 2, concurrent: int = 5, autonomous: bool = False):
        self.target_url = target_url
        self.groq_api_key = groq_api_key
        self.depth = depth
        self.concurrent = concurrent
        self.autonomous = autonomous
        self.crawler = LinkCrawler(target_url, depth, concurrent)
        self.analyzer = AIAnalyzer(groq_api_key)
        self.report_gen = ReportGenerator()
        self.last_results = None

    async def run(self):
        self.report_gen.print(f"\n[bold magenta]⚡ Initializing Neural Link to {self.target_url}...[/bold magenta]")
        
        # 1. Scraping & Crawling
        with Status("[bold cyan]🕸️  Infiltrating neural pathways (Scraping)...[/bold cyan]", spinner="dots12") as status:
            recon_data = await self.crawler.run()
            status.update("[bold green]✅ Neural data harvested.[/bold green]")
        
        self.report_gen.display_recon_results(recon_data)
        self.last_results = recon_data
        
        # 2. AI Analysis
        analysis = {}
        if self.groq_api_key and len(self.groq_api_key.strip()) > 5:
            with Status("[bold magenta]🧠 Processing with Shadow AI (Groq)...[/bold magenta]", spinner="bouncingBar") as status:
                analysis = self.analyzer.analyze(recon_data)
                status.update("[bold green]✅ Vulnerabilities prioritized.[/bold green]")
            
            self.report_gen.display_ai_analysis(analysis)
            
            # Autonomous Strategy
            if self.autonomous:
                with Status("[bold yellow]🤖 Generating Autonomous Strategy...[/bold yellow]", spinner="aesthetic") as status:
                    strategy = self.analyzer.generate_strategy(recon_data)
                    status.update("[bold green]✅ Autonomous strategy ready.[/bold green]")
                
                self.report_gen.print(Panel(Markdown(strategy), title="[bold red]AUTONOMOUS SCANNING STRATEGY[/bold red]", border_style="red"))
            
            final_report = {
                "target": self.target_url,
                "developer": "chriz3656",
                "recon_data": recon_data,
                "ai_analysis": analysis,
                "autonomous_strategy": strategy if self.autonomous else None
            }
        else:
            reason = "API key not provided" if not self.groq_api_key else "API key appears invalid"
            self.report_gen.print(f"\n[yellow]⚠️  Shadow AI skipped ({reason}).[/yellow]")
            final_report = {
                "target": self.target_url,
                "developer": "chriz3656",
                "recon_data": recon_data
            }
            
        # 3. Save Report
        target_name = self.target_url.replace("https://", "").replace("http://", "").replace("/", "_")
        report_file = f"recon_report_{target_name}.json"
        
        with Status(f"[bold dim]💾 Archiving results to {report_file}...[/bold dim]") as status:
            self.report_gen.save_json_report(final_report, report_file)
            status.update("[bold green]✅ Archive secured.[/bold green]")
        
        self.report_gen.print("\n[bold bright_magenta]💎 NEURO-RECON COMPLETE.[/bold bright_magenta]")
        return final_report
