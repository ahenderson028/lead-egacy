#!/usr/bin/env python3
"""YouTube Content Agent — find trending topics, write scripts, and edit content."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

load_dotenv()

console = Console()

BANNER = """
[bold yellow]██╗   ██╗████████╗██╗   ██╗██████╗ ███████╗[/bold yellow]
[bold red]╚██╗ ██╔╝╚══██╔══╝██║   ██║██╔══██╗██╔════╝[/bold red]
[bold magenta] ╚████╔╝    ██║   ██║   ██║██████╔╝█████╗[/bold magenta]
[bold cyan]  ╚██╔╝     ██║   ██║   ██║██╔══██╗██╔══╝[/bold cyan]
[bold blue]   ██║      ██║   ╚██████╔╝██████╔╝███████╗[/bold blue]
[bold green]   ╚═╝      ╚═╝    ╚═════╝ ╚═════╝ ╚══════╝[/bold green]

[bold]YouTube Content Agent[/bold] — Powered by Claude
"""


def check_api_key() -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        console.print("[bold red]Error:[/bold red] ANTHROPIC_API_KEY not set.")
        console.print("Copy [cyan].env.example[/cyan] to [cyan].env[/cyan] and add your key, or set the environment variable.")
        sys.exit(1)
    return api_key


def show_menu() -> str:
    console.print(Panel(
        "[bold]1.[/bold] 🔥 Find trending topics + write full script (full pipeline)\n"
        "[bold]2.[/bold] 💡 Generate video topic ideas only\n"
        "[bold]3.[/bold] 🔍 Research trends in a niche\n"
        "[bold]4.[/bold] ✍️  Write a script for a specific topic\n"
        "[bold]5.[/bold] ✏️  Edit an existing script\n"
        "[bold]6.[/bold] 🚪 Exit",
        title="[bold cyan]What would you like to do?[/bold cyan]",
        border_style="cyan",
    ))
    return Prompt.ask("[bold]Choose an option[/bold]", choices=["1", "2", "3", "4", "5", "6"])


def main():
    console.print(BANNER)

    api_key = check_api_key()

    from youtube_agent import YouTubeContentAgent
    agent = YouTubeContentAgent(api_key=api_key)

    while True:
        choice = show_menu()

        if choice == "1":
            agent.run_full_pipeline()

        elif choice == "2":
            agent.run_topics_only()

        elif choice == "3":
            agent.run_trend_research()

        elif choice == "4":
            from rich.prompt import Prompt as P
            topic = P.ask("\n[bold]What topic do you want to write a script about?[/bold]")
            video_length = P.ask(
                "[bold]Video length?[/bold]",
                choices=["short", "medium", "long"],
                default="medium",
            )
            target_audience = P.ask(
                "[bold]Describe your target audience[/bold]",
                default="general YouTube viewers",
            )
            from youtube_agent.script_writer import write_script
            script = write_script(topic, "", video_length, target_audience, agent.client)
            agent._save_output(f"Topic: {topic}\n\n{script}", "script")

        elif choice == "5":
            agent.run_script_editing()

        elif choice == "6":
            console.print("\n[bold green]Goodbye! Go create amazing content! 🎬[/bold green]\n")
            break

        console.print("\n" + "─" * 60 + "\n")


if __name__ == "__main__":
    main()
