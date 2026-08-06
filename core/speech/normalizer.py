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

            # Common numbers
            "too": "to",
            "two": "to",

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