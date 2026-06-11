import anthropic
from rich.console import Console

console = Console()

TREND_SYSTEM_PROMPT = """You are a YouTube trend research specialist. Your job is to find the most
relevant, currently trending topics in a given niche for YouTube content creators.

When researching trends, focus on:
- Topics with high search volume and engagement RIGHT NOW
- Emerging topics that haven't been over-saturated yet
- Topics that have strong emotional hooks (curiosity, fear, inspiration, humor)
- Viral formats (listicles, how-tos, reactions, deep-dives, controversies)
- Cross-platform signals (TikTok trends often predict YouTube spikes)

For each trend you find, assess:
1. Current momentum (rising, peak, or declining)
2. Content angle that would perform best
3. Target audience
4. Why this would get clicks (the psychological hook)

Always cite your sources so the creator knows how fresh the data is."""


def find_trends(niche: str, client: anthropic.Anthropic) -> str:
    """Search for trending YouTube topics in a given niche using web search."""
    console.print(f"\n[bold cyan]🔍 Researching trends in:[/bold cyan] [yellow]{niche}[/yellow]\n")

    messages = [
        {
            "role": "user",
            "content": (
                f"Find the top 5-7 trending YouTube topics in the '{niche}' niche right now. "
                "Search for recent viral videos, trending searches, and rising topics. "
                "For each trend, explain why it's hot and what angle would work best for a YouTube video. "
                "Also identify any patterns in what's getting the most views/engagement lately."
            ),
        }
    ]

    full_response = ""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        system=TREND_SYSTEM_PROMPT,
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
                    console.print(f"\n[dim]🌐 Searching: {event.content_block.name}...[/dim]")

    console.print("\n")
    return full_response
