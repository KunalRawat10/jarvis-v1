"""
Jarvis Request Router
"""

import core.skills

from core.logger import logger
from core.skills.classifier import classifier
from core.skills.registry import registry


def handle_request(prompt: str):
    """
    Route a request to the correct skill.

    Returns
    -------
    (handled, response)
    """

    intent = classifier.classify(prompt)

    reply = registry.execute(
        intent,
        prompt,
    )

    if reply is None:
        return False, None

    logger.info(
        f"Route decision:\n  input=\"{prompt}\"\n  intent={intent.name}\n  handler={intent.value}\n  ai_fallback=false"
    )
    return True, reply