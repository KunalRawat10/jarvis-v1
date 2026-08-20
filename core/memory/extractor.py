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
                    r"(?:remember[,\s]+)?(?:that\s+)?my name is\s+(.+)",
                ],
            },

            # ---------------------------------
            # Birthday
            # ---------------------------------

            {
                "category": "profile",
                "filename": "user",
                "field": "birthday",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?my birthday is\s+(.+)",
                ],
            },

            # ---------------------------------
            # Residence / Location
            # ---------------------------------

            {
                "category": "profile",
                "filename": "location",
                "field": "city",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?i (?:have been living in|am living in|live in)\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?my city is\s+(.+)",
                ],
            },

            # ---------------------------------
            # Pets / Animals
            # ---------------------------------

            {
                "category": "profile",
                "filename": "pets",
                "field": "dog_name",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?my dog(?:'s)? name is\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?my dog is named\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?my dog is\s+(.+)",
                ],
            },

            {
                "category": "profile",
                "filename": "pets",
                "field": "cat_name",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?my cat(?:'s)? name is\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?my cat is named\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?my cat is\s+(.+)",
                ],
            },

            {
                "category": "profile",
                "filename": "pets",
                "field": "pet_name",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?my pet(?:'s)? name is\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?my pet is named\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?my pet is\s+(.+)",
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
                    r"(?:remember[,\s]+)?(?:that\s+)?my favorite editor is\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?favorite editor is\s+(.+)",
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
                    r"(?:remember[,\s]+)?(?:that\s+)?my favorite programming language is\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?favorite programming language is\s+(.+)",
                ],
            },

            # ---------------------------------
            # Likes
            # ---------------------------------

            {
                "category": "preferences",
                "filename": "preferences",
                "field": "likes",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?i like\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?i love\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?i enjoy\s+(.+)",
                ],
            },

            # ---------------------------------
            # Dislikes
            # ---------------------------------

            {
                "category": "preferences",
                "filename": "preferences",
                "field": "dislikes",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?i dislike\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?i hate\s+(.+)",
                ],
            },

            # ---------------------------------
            # Projects
            # ---------------------------------

            {
                "category": "projects",
                "filename": "project",
                "field": "building",
                "patterns": [
                    r"(?:remember[,\s]+)?(?:that\s+)?i am building\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?i'm building\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?working on\s+(.+)",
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
                    r"(?:remember[,\s]+)?(?:that\s+)?i am learning\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?i'm learning\s+(.+)",
                    r"(?:remember[,\s]+)?(?:that\s+)?learning\s+(.+)",
                ],
            },

        ]

    def extract(self, text: str):

        text = text.lower().strip()
        # Clean trailing and leading punctuation
        text = text.rstrip(".?!")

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

                    break

        return memories


extractor = MemoryExtractor()