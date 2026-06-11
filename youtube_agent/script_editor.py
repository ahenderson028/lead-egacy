import anthropic
from rich.console import Console

console = Console()

EDITOR_SYSTEM_PROMPT = """You are a senior YouTube content editor who specializes in optimizing
scripts for maximum retention, click-through rate, and audience engagement.

When editing a script, you analyze and improve:

**HOOK ANALYSIS**
- Is the first line irresistible? Would someone stop scrolling?
- Does it create an open loop or promise clear value?

**RETENTION MECHANICS**
- Are there "pattern interrupts" every 60-90 seconds?
- Do section transitions tease what's coming next?
- Is the pacing varied (not monotone)?
- Are there curiosity gaps that make viewers stay?

**LANGUAGE & TONE**
- Is it conversational or does it sound like an essay?
- Are sentences short and punchy where they need to be?
- Are filler words removed?
- Does the language match the target audience?

**SEO & DISCOVERABILITY**
- Are target keywords naturally woven in?
- Does the script support a strong title/thumbnail combination?

**CALL TO ACTION**
- Is the CTA natural and not pushy?
- Does it give a reason to subscribe beyond "subscribe for more content"?

Always provide:
1. An overall assessment (what's working, what isn't)
2. The specific edited script with changes tracked using ~~strikethrough~~ for removals and **bold** for additions
3. A list of key changes made and why"""


def edit_script(script: str, edit_instructions: str, client: anthropic.Anthropic) -> str:
    """Edit and improve an existing script based on instructions or general best practices."""
    console.print("\n[bold magenta]✏️  Editing script...[/bold magenta]\n")

    prompt = (
        f"Please edit and improve this YouTube script.\n\n"
        f"**Specific editing focus:**\n{edit_instructions}\n\n"
        f"---SCRIPT TO EDIT---\n\n{script}\n\n---END SCRIPT---\n\n"
        "Provide:\n"
        "1. Brief assessment of the current script's strengths and weaknesses\n"
        "2. The fully edited script\n"
        "3. Summary of key changes made"
    )

    messages = [{"role": "user", "content": prompt}]

    edited_script = ""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=8192,
        system=EDITOR_SYSTEM_PROMPT,
        thinking={"type": "adaptive"},
        messages=messages,
    ) as stream:
        thinking_shown = False
        for event in stream:
            if event.type == "content_block_start":
                if event.content_block.type == "thinking" and not thinking_shown:
                    console.print("[dim]💭 Analyzing script...[/dim]")
                    thinking_shown = True
            elif event.type == "content_block_delta":
                if event.delta.type == "text_delta":
                    console.print(event.delta.text, end="", markup=False)
                    edited_script += event.delta.text

    console.print("\n")
    return edited_script


def suggest_titles_and_thumbnails(script: str, client: anthropic.Anthropic) -> str:
    """Generate title and thumbnail concept suggestions for a script."""
    console.print("\n[bold blue]🎨 Generating titles & thumbnail concepts...[/bold blue]\n")

    messages = [
        {
            "role": "user",
            "content": (
                "Based on this YouTube script, generate:\n\n"
                "1. **10 title options** ranked from most to least clickable, with each title "
                "labeled by the psychological hook it uses (curiosity, fear, listicle, "
                "how-to, controversy, personal story, etc.)\n\n"
                "2. **5 thumbnail concepts** — describe exactly what should be in the image: "
                "facial expression, text overlay, colors, props, background. "
                "Make each concept distinct.\n\n"
                "3. **Best title + thumbnail pairing** recommendation with explanation.\n\n"
                f"---SCRIPT---\n\n{script[:3000]}...\n\n---END SCRIPT---"
            ),
        }
    ]

    full_response = ""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=2048,
        messages=messages,
    ) as stream:
        for event in stream:
            if event.type == "content_block_delta" and event.delta.type == "text_delta":
                console.print(event.delta.text, end="", markup=False)
                full_response += event.delta.text

    console.print("\n")
    return full_response
