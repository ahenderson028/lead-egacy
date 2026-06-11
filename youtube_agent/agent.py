import os
import json
from pathlib import Path
from datetime import datetime
import anthropic
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from rich.text import Text

from .trend_finder import find_trends
from .script_writer import write_script
from .script_editor import edit_script, suggest_titles_and_thumbnails

console = Console()

OUTPUT_DIR = Path("output")


class YouTubeContentAgent:
    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        OUTPUT_DIR.mkdir(exist_ok=True)

    def _save_output(self, content: str, prefix: str) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = OUTPUT_DIR / f"{prefix}_{timestamp}.txt"
        filename.write_text(content, encoding="utf-8")
        console.print(f"[dim]💾 Saved to {filename}[/dim]")
        return filename

    def _load_script_from_file(self) -> str:
        path = Prompt.ask("[cyan]Enter the path to your script file[/cyan]")
        try:
            return Path(path).read_text(encoding="utf-8")
        except FileNotFoundError:
            console.print(f"[red]File not found: {path}[/red]")
            return ""

    def run_trend_research(self) -> str:
        niche = Prompt.ask("\n[bold]What niche/topic area do you want to research?[/bold]")
        trends = find_trends(niche, self.client)
        self._save_output(f"Niche: {niche}\n\n{trends}", "trends")
        return trends

    def run_full_pipeline(self) -> None:
        console.print(Panel(
            "[bold]Step 1: Trend Research[/bold]",
            style="cyan",
            expand=False,
        ))
        trends = self.run_trend_research()

        console.print(Panel(
            "[bold]Step 2: Script Writing[/bold]",
            style="green",
            expand=False,
        ))
        topic = Prompt.ask("\n[bold]Which topic do you want to write a script about?[/bold]")
        video_length = Prompt.ask(
            "[bold]Video length?[/bold]",
            choices=["short", "medium", "long"],
            default="medium",
        )
        target_audience = Prompt.ask(
            "[bold]Describe your target audience[/bold]",
            default="general YouTube viewers",
        )

        script = write_script(topic, trends, video_length, target_audience, self.client)
        script_path = self._save_output(f"Topic: {topic}\n\n{script}", "script")

        if Confirm.ask("\n[bold]Generate title & thumbnail ideas?[/bold]"):
            titles = suggest_titles_and_thumbnails(script, self.client)
            self._save_output(f"Topic: {topic}\n\n{titles}", "titles_thumbnails")

        if Confirm.ask("\n[bold]Edit/refine the script now?[/bold]"):
            self.run_script_editing(script)

    def run_script_editing(self, script: str | None = None) -> None:
        if script is None:
            choice = Prompt.ask(
                "[bold]Load script from:[/bold]",
                choices=["file", "paste"],
                default="file",
            )
            if choice == "file":
                script = self._load_script_from_file()
            else:
                console.print("[cyan]Paste your script (press Enter twice when done):[/cyan]")
                lines = []
                while True:
                    line = input()
                    if line == "" and lines and lines[-1] == "":
                        break
                    lines.append(line)
                script = "\n".join(lines[:-1])

        if not script:
            console.print("[red]No script to edit.[/red]")
            return

        edit_instructions = Prompt.ask(
            "\n[bold]What editing focus? (or press Enter for general improvements)[/bold]",
            default="Improve hook, tighten pacing, make language more conversational",
        )

        edited = edit_script(script, edit_instructions, self.client)
        self._save_output(edited, "edited_script")

        if Confirm.ask("\n[bold]Generate title & thumbnail ideas for this script?[/bold]"):
            titles = suggest_titles_and_thumbnails(script, self.client)
            self._save_output(titles, "titles_thumbnails")

    def run_topics_only(self) -> None:
        """Generate a list of video topic ideas without full scripts."""
        niche = Prompt.ask("\n[bold]What niche are you creating content for?[/bold]")
        count = Prompt.ask("[bold]How many topic ideas?[/bold]", default="10")
        style = Prompt.ask(
            "[bold]Content style preference[/bold]",
            default="mix of educational, entertaining, and trending",
        )

        console.print(f"\n[bold cyan]💡 Generating {count} video topic ideas...[/bold cyan]\n")

        messages = [
            {
                "role": "user",
                "content": (
                    f"I need {count} YouTube video topic ideas for the '{niche}' niche. "
                    f"My content style preference: {style}. "
                    "Search for what's currently trending in this space, then generate topic ideas. "
                    "For each idea, include:\n"
                    "- The video title (optimized for clicks)\n"
                    "- A 1-2 sentence description of what the video covers\n"
                    "- The psychological hook (why someone would click)\n"
                    "- Estimated difficulty to make (easy/medium/hard)\n"
                    "- Content format (listicle, story, how-to, reaction, documentary, etc.)"
                ),
            }
        ]

        full_response = ""

        with self.client.messages.stream(
            model="claude-opus-4-6",
            max_tokens=4096,
            tools=[
                {"type": "web_search_20260209", "name": "web_search"},
            ],
            messages=messages,
        ) as stream:
            for event in stream:
                if event.type == "content_block_delta" and event.delta.type == "text_delta":
                    console.print(event.delta.text, end="", markup=False)
                    full_response += event.delta.text
                elif event.type == "content_block_start":
                    if event.content_block.type == "server_tool_use":
                        console.print(f"\n[dim]🌐 Searching for trends...[/dim]")

        console.print("\n")
        self._save_output(f"Niche: {niche}\n\n{full_response}", "topic_ideas")
