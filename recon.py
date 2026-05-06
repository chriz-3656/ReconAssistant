import os
import sys
import json
import asyncio
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.table import Table
from rich.align import Align
from rich.text import Text
from rich.status import Status
from rich.markdown import Markdown

# Import core components
from main import ReconAssistant
from analysis.ai_analyzer import AIAnalyzer

load_dotenv()
console = Console()

BANNER = """
[bold bright_magenta]
 ███▄    █ ▓█████  █    ██  ██▀███   ▒█████           ██▀███  ▓█████  ▄████▄   ▒█████   ███▄    █ 
 ██ ▀█   █ ▓█   ▀  ██  ▓██▒▓██ ▒ ██▒▒██▒  ██▒        ▓██ ▒ ██▒▓█   ▀ ▒██▀ ▀█  ▒██▒  ██▒ ██ ▀█   █ 
▓██  ▀█ ██▒▒███   ▓██  ▒██░▓██ ░▄█ ▒▒██░  ██▒        ▓██ ░▄█ ▒▒███   ▒▓█    ▄ ▒██░  ██▒▓██  ▀█ ██▒
▓██▒  ▐▌██▒▒▓█  ▄ ▓▓█  ░██░▒██▀▀█▄  ▒██   ██░        ▒██▀▀█▄  ▒▓█  ▄ ▒▓▓▄ ▄██▒▒██   ██░▓██▒  ▐▌██▒
▒██░   ▓██░░▒████▒▒▒█████▓ ░██▓ ▒██▒░ ████▓▒░        ░██▓ ▒██▒░▒████▒▒ ▓███▀ ░░ ████▓▒░▒██░   ▓██░
░ ▒░   ▒ ▒ ░░ ▒░ ░░▒▓▒ ▒ ▒ ░ ▒▓ ░▒▓░░ ▒░▒░▒░         ░ ▒▓ ░▒▓░░░ ▒░ ░░ ░▒ ▒  ░░ ▒░▒░▒░ ░ ▒░   ▒ ▒ 
░ ░░   ░ ▒░ ░ ░  ░░░▒░ ░ ░   ░▒ ░ ▒░  ░ ▒ ▒░           ░▒ ░ ▒░ ░ ░  ░  ░  ▒     ░ ▒ ▒░ ░ ░░   ░ ▒░
   ░   ░ ░    ░    ░░░ ░ ░   ░░   ░ ░ ░ ░ ▒            ░░   ░    ░   ░        ░ ░ ░ ▒     ░   ░ ░ 
         ░    ░  ░   ░        ░         ░ ░             ░        ░  ░░ ░          ░ ░           ░ 
                                                                    ░                            
[/bold bright_magenta]
[bold cyan]                  >> NEURO-RECON: AI SHADOW SUITE <<[/bold cyan]
[bold white]                     Developed by: [bold green]chriz3656[/bold green][/bold white]
"""

class Launcher:
    def __init__(self):
        config_data = {}
        if os.path.exists("config.json"):
            try:
                with open("config.json", "r") as f:
                    config_data = json.load(f)
            except: pass

        recon_settings = config_data.get("recon_settings", {})
        self.config = {
            "target": "",
            "depth": recon_settings.get("default_depth", 2),
            "concurrent": config_data.get("scrapling_config", {}).get("concurrent_requests", 5),
            "api_key": os.getenv("GROQ_API_KEY") or config_data.get("groq_api_key", ""),
            "autonomous": False
        }
        self.last_recon_data = None

    def clear_screen(self):
        os.system('clear' if os.name == 'posix' else 'cls')

    def show_banner(self):
        console.print(Align.center(BANNER))

    def show_menu(self):
        table = Table(box=None, show_header=False)
        table.add_column("Option", style="bold magenta")
        table.add_column("Description", style="white")

        target_display = self.config["target"] if self.config["target"] else "[dim red]NOT SET[/dim red]"
        key_display = "[bold green]DETECTED[/bold green]" if self.config["api_key"] else "[bold red]MISSING[/bold red]"
        auto_display = "[bold green]ACTIVE[/bold green]" if self.config["autonomous"] else "[dim white]INACTIVE[/dim white]"

        table.add_row("1", f"📡 [bold]Target URL[/bold] [dim]({target_display})[/dim]")
        table.add_row("2", "🕸️  [bold]Crawl Depth[/bold] [dim]({})[/dim]".format(self.config["depth"]))
        table.add_row("3", "⚡ [bold]Concurrency[/bold] [dim]({})[/dim]".format(self.config["concurrent"]))
        table.add_row("4", f"🔑 [bold]Groq API Key[/bold] [dim]({key_display})[/dim]")
        table.add_row("5", f"🤖 [bold]Autonomous Mode[/bold] [dim]({auto_display})[/dim]")
        table.add_row("6", "[bold bright_red]🚀 INITIALIZE NEURAL RECON[/bold bright_red]")
        table.add_row("7", "📂 View Shadow Reports")
        table.add_row("8", "🧠 [bold cyan]Neural Chat (Interrogate Data)[/bold cyan]")
        table.add_row("0", "🔌 System Shutdown")

        console.print(Panel(table, title="[bold white]NEURAL INTERFACE[/bold white]", border_style="bright_magenta", expand=False))

    async def run_chat(self):
        if not self.last_recon_data:
            console.print("[bold red]Error: No active recon data to interrogate. Run a scan first![/bold red]")
            await asyncio.sleep(2)
            return

        analyzer = AIAnalyzer(self.config["api_key"])
        history = []
        
        self.clear_screen()
        console.print(Panel("[bold cyan]NEURAL CHAT INTERFACE: INTERROGATING HARVESTED DATA[/bold cyan]", border_style="cyan"))
        console.print("[dim]Type 'exit' or 'back' to return to menu.[/dim]\n")

        while True:
            user_input = Prompt.ask("[bold magenta]Researcher[/bold magenta]")
            if user_input.lower() in ["exit", "back", "quit"]:
                break
            
            with Status("[bold cyan]Shadow AI is thinking...[/bold cyan]", spinner="arc"):
                response = analyzer.chat(self.last_recon_data, user_input, history)
                history.append({"role": "user", "content": user_input})
                history.append({"role": "assistant", "content": response})
            
            console.print(f"\n[bold cyan]Shadow AI:[/bold cyan]")
            console.print(Markdown(response))
            console.print("-" * 40)

    async def run_recon(self):
        if not self.config["target"]:
            console.print("[bold red]CRITICAL ERROR: TARGET NEURAL PATH NOT DEFINED![/bold red]")
            await asyncio.sleep(2)
            return

        assistant = ReconAssistant(
            target_url=self.config["target"],
            groq_api_key=self.config["api_key"],
            depth=self.config["depth"],
            concurrent=self.config["concurrent"],
            autonomous=self.config["autonomous"]
        )
        
        self.clear_screen()
        self.show_banner()
        report = await assistant.run()
        self.last_recon_data = report.get("recon_data")
        Prompt.ask("\nNeural scan complete. Press [bold cyan]ENTER[/bold cyan] to return to interface")

    async def start(self):
        while True:
            self.clear_screen()
            self.show_banner()
            self.show_menu()
            
            choice = Prompt.ask("Select command", choices=["1", "2", "3", "4", "5", "6", "7", "8", "0"], default="6")
            
            if choice == "1":
                self.config["target"] = Prompt.ask("📡 Enter Neural Target (URL)")
            elif choice == "2":
                self.config["depth"] = IntPrompt.ask("🕸️ Enter Neural Depth", default=2)
            elif choice == "3":
                self.config["concurrent"] = IntPrompt.ask("⚡ Enter Concurrency level", default=5)
            elif choice == "4":
                self.config["api_key"] = Prompt.ask("🔑 Enter Neural Key (Groq API)", password=True)
            elif choice == "5":
                self.config["autonomous"] = not self.config["autonomous"]
            elif choice == "6":
                await self.run_recon()
            elif choice == "7":
                await self.list_reports()
            elif choice == "8":
                await self.run_chat()
            elif choice == "0":
                console.print("[bold bright_magenta]Disconnecting neural link... System Offline.[/bold bright_magenta]")
                break

if __name__ == "__main__":
    launcher = Launcher()
    try:
        asyncio.run(launcher.start())
    except KeyboardInterrupt:
        console.print("\n[bold red]Neural link severed by user interrupt.[/bold red]")
