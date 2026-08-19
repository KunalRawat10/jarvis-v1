"""
Speech Normalizer

Corrects common speech-to-text mistakes
before intent classification.
"""


class SpeechNormalizer:

    def __init__(self):

        self.replacements = {

            # Notes
            "node": "note",
            "nodes": "notes",

            "right": "write",
            "rite": "write",

            # Filesystem
            "dockuments": "documents",
            "documentss": "documents",

            # Common words
            "shipping": "shopping",
        }

    def normalize(
        self,
        text: str,
    ) -> str:

        if not text:
            return ""

        # Replace commas with spaces
        text = text.replace(",", " ")

        # Normalize re-name / re name to rename
        import re

        text = re.sub(r"\bre[\s-]name\b", "rename", text, flags=re.IGNORECASE)

        # Remove whitespace before file extensions (e.g. hello .text -> hello.text)
        text = re.sub(r"(\w+)\s+\.([a-zA-Z0-9]+)", r"\1.\2", text)

        words = text.split()

        normalized = [

            self.replacements.get(
                word.lower(),
                word,
            )

            for word in words
        ]

        return " ".join(normalized)


speech_normalizer = SpeechNormalizer()