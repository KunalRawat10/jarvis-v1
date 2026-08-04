import re


def clean_text(text: str) -> str:
    """
    Clean AI responses before sending them to TTS.

    Removes:
    - Markdown
    - Code blocks
    - Inline code
    - URLs
    - Multiple spaces
    """

    if not text:
        return ""

    # Remove code blocks
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)

    # Remove inline code
    text = re.sub(r"`([^`]*)`", r"\1", text)

    # Remove markdown headers
    text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)

    # Remove bold
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)

    # Remove italic
    text = re.sub(r"\*(.*?)\*", r"\1", text)

    # Remove markdown links
    text = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", text)

    # Remove raw URLs
    text = re.sub(r"http\S+", "", text)

    # Replace underscores
    text = text.replace("_", " ")

    # Collapse whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()