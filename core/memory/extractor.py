"""
Memory Extractor

Extracts structured memories from user messages.
"""

import re


class MemoryExtractor:

    def __init__(self):

        self.patterns = [

            # ---------------------------------
            # Name
            # ---------------------------------

            {
                "category": "profile",
                "filename": "user",
                "field": "name",
                "patterns": [
                    r"my name is\s+([a-zA-Z ]+)$",
                ],
            },

            # ---------------------------------
            # Favorite Editor
            # ---------------------------------

            {
                "category": "preferences",
                "filename": "preferences",
                "field": "favorite_editor",
                "patterns": [
                    r"my favorite editor is\s+(.+)",
                    r"favorite editor is\s+(.+)",
                    r"i use\s+(.+?)\s+as my editor",
                    r"i code in\s+(.+)",
                ],
            },

            # ---------------------------------
            # Favorite Programming Language
            # ---------------------------------

            {
                "category": "preferences",
                "filename": "preferences",
                "field": "favorite_programming_language",
                "patterns": [
                    r"my favorite programming language is\s+(.+)",
                    r"favorite programming language is\s+(.+)",
                    r"programming language is\s+(.+)",
                    r"i mainly use\s+(.+)",
                ],
            },

            # ---------------------------------
            # Project
            # ---------------------------------

            {
                "category": "projects",
                "filename": "project",
                "field": "building",
                "patterns": [
                    r"i am building\s+(.+)",
                    r"i'm building\s+(.+)",
                    r"working on\s+(.+)",
                ],
            },

            # ---------------------------------
            # Learning
            # ---------------------------------

            {
                "category": "knowledge",
                "filename": "learning",
                "field": "topic",
                "patterns": [
                    r"i am learning\s+(.+)",
                    r"i'm learning\s+(.+)",
                    r"learning\s+(.+)",
                    r"studying\s+(.+)",
                ],
            },
        ]

    def extract(self, text: str):

        text = text.lower().strip()

        memories = []

        for rule in self.patterns:

            for pattern in rule["patterns"]:

                match = re.search(
                    pattern,
                    text,
                )

                if match:

                    memories.append(
                        {
                            "category": rule["category"],
                            "filename": rule["filename"],
                            "field": rule["field"],
                            "value": match.group(1).strip().rstrip("."),
                        }
                    )

                    # Stop checking more patterns for this rule
                    break

        return memories


extractor = MemoryExtractor()