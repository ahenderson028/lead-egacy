import anthropic
from rich.console import Console

console = Console()

SCRIPT_SYSTEM_PROMPT = """You are an expert YouTube scriptwriter who has written viral scripts for
channels with millions of subscribers. You understand pacing, hooks, retention, and what makes
viewers watch all the way through.

Your scripts follow this proven structure:
1. **HOOK** (0-30 seconds): Start with a pattern interrupt. State the most compelling promise
   or shocking fact immediately. Never start with "Hey guys" or channel intros.
2. **SETUP** (30-90 seconds): Establish credibility, expand on the hook, tell them what they'll
   learn/experience. Build anticipation.
3. **BODY** (main content): Deliver the value in digestible segments. Use storytelling, examples,
   and transitions. Include "open loops" that make viewers stay.
4. **CTA + OUTRO** (last 30-60 seconds): Call to action, tease next video, subscribe ask.

Script formatting rules:
- Use [B-ROLL: description] for visual cues
- Use [PAUSE] for dramatic effect
- Use **bold** for emphasis (for the creator to stress these words)
- Mark sections with timestamps estimates like [~0:30]
- Include notes in (parentheses) for delivery tips

Adapt tone to match the topic: educational topics = authoritative but warm, entertainment = high
energy, personal finance = trustworthy and urgent, lifestyle = aspirational and friendly."""


def write_script(
    topic: str,
    trend_context: str,
    video_length: str,
    target_audience: str,
    client: anthropic.Anthropic,
) -> str:
    """Generate a full YouTube video script for the given topic."""
    console.print(f"\n[bold green]✍️  Writing script for:[/bold green] [yellow]{topic}[/yellow]\n")

    length_guidance = {
        "short": "5-8 minutes (approximately 800-1200 words spoken)",
        "medium": "10-15 minutes (approximately 1500-2200 words spoken)",
        "long": "20-25 minutes (approximately 3000-3700 words spoken)",
    }.get(video_length, "10-15 minutes (approximately 1500-2200 words spoken)")

    messages = [
        {
            "role": "user",
            "content": (
                f"Write a complete YouTube video script on this topic:\n\n"
                f"**Topic:** {topic}\n"
                f"**Target Length:** {length_guidance}\n"
                f"**Target Audience:** {target_audience}\n\n"
                f"**Trend Context (use this to make the script timely and relevant):**\n{trend_context}\n\n"
                "Include a killer hook, clear structure with timestamps, B-roll suggestions, "
                "and a compelling CTA. Make it feel natural when spoken out loud — use "
                "conversational language, not essay language."
            ),
        }
    ]

    full_script = ""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=8192,
        system=SCRIPT_SYSTEM_PROMPT,
        thinking={"type": "adaptive"},
        messages=messages,
    ) as stream:
        thinking_shown = False
        for event in stream:
            if event.type == "content_block_start":
                if event.content_block.type == "thinking" and not thinking_shown:
                    console.print("[dim]💭 Planning script structure...[/dim]")
                    thinking_shown = True
            elif event.type == "content_block_delta":
                if event.delta.type == "text_delta":
                    console.print(event.delta.text, end="", markup=False)
                    full_script += event.delta.text

    console.print("\n")
    return full_script
