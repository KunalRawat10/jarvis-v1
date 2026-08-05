"""
Jarvis Request Router
"""

import core.skills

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

    return True, reply