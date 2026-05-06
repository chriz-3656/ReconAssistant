import json
import os
from typing import Dict, Any

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

class ReportGenerator:
    def __init__(self):
        if RICH_AVAILABLE:
            self.console = Console()
        else:
            self.console = None

    def print(self, message: str):
        if self.console:
            self.console.print(message)
        else:
            print(message)

    def display_recon_results(self, results: Dict[str, Any]):
        if RICH_AVAILABLE:
            self.console.print(Panel("[bold blue]Reconnaissance Results Summary[/bold blue]"))
            
            table = Table(title="Neural Harvest: Found Items")
            table.add_column("Category", style="cyan")
            table.add_column("Count", style="magenta")

            table.add_row("Total URLs Crawled", str(len(results.get("urls", []))))
            table.add_row("JavaScript Files", str(len(results.get("js_files", []))))
            table.add_row("Extracted Endpoints", str(len(results.get("endpoints", []))))
            table.add_row("API Route Hints", str(len(results.get("api_hints", []))))
            table.add_row("HTML Forms Detected", str(len(results.get("forms", []))))
            table.add_row("Emails Discovered", str(len(results.get("emails", []))))
            table.add_row("Sensitive Keywords", str(len(results.get("sensitive_patterns", []))))
            table.add_row("URL Parameters", str(len(results.get("parameters", []))))

            self.console.print(table)
        else:
            print("\n--- Reconnaissance Results Summary ---")
            for key, val in results.items():
                if isinstance(val, list):
                    print(f"{key.capitalize()}: {len(val)}")

    def display_ai_analysis(self, analysis: Dict[str, Any]):
        if RICH_AVAILABLE:
            self.console.print(Panel("[bold green]Shadow AI: Vulnerability Prioritization[/bold green]"))
            
            if "error" in analysis:
                self.console.print(f"[bold red]AI Error: {analysis['error']}[/bold red]")
                return

            for priority in ["high_priority", "medium_priority", "low_priority"]:
                color = "red" if "high" in priority else ("yellow" if "medium" in priority else "green")
                title = priority.replace("_", " ").title()
                
                findings = analysis.get(priority, [])
                if not findings:
                    continue
                    
                table = Table(title=f"[{color}]{title}[/{color}]")
                table.add_column("Finding", style=color)
                table.add_column("Reason")
                table.add_column("Location")

                for item in findings:
                    table.add_row(item.get("finding", ""), item.get("reason", ""), item.get("location", ""))
                
                self.console.print(table)
            
            self.console.print(f"\n[bold]Summary:[/bold] {analysis.get('summary', 'No summary provided.')}")
        else:
            print("\n--- AI Vulnerability Prioritization ---")
            if "error" in analysis:
                print(f"AI Error: {analysis['error']}")
                return
            
            for priority in ["high_priority", "medium_priority", "low_priority"]:
                findings = analysis.get(priority, [])
                if findings:
                    print(f"\n{priority.replace('_', ' ').upper()}:")
                    for item in findings:
                        print(f"- {item.get('finding')}: {item.get('reason')} ({item.get('location')})")
            
            print(f"\nSummary: {analysis.get('summary')}")

    def save_json_report(self, data: Dict[str, Any], filename: str):
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        self.print(f"[bold dim]Report saved to {filename}[/bold dim]")
