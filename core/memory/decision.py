"""
Memory Decision Engine

Uses simple rules to decide whether something should be
remembered and how it should be stored.
"""

import re


class MemoryDecisionEngine:

    def decide(self, user_message: str):

        message = user_message.strip()

        lower = message.lower()

        # --------------------------------------------------
        # Profile
        # --------------------------------------------------

        match = re.search(
            r"my name is (.+)",
            lower,
        )

        if match:

            name = (
                match.group(1)
                .strip()
                .rstrip(".!?")
                .title()
            )

            return {
                "action": "UPDATE",
                "category": "profile",
                "filename": "user",
                "content": {
                    "name": name,
                },
            }

        # --------------------------------------------------
        # Favorite Programming Language
        # --------------------------------------------------

        match = re.search(
            r"my favorite programming language is (.+)",
            lower,
        )

        if match:

            language = (
                match.group(1)
                .strip()
                .rstrip(".!?")
                .title()
            )

            return {
                "action": "UPDATE",
                "category": "preferences",
                "filename": "programming_preferences",
                "content": {
                    "favorite_programming_language": language,
                },
            }

        # --------------------------------------------------
        # Favorite Editor
        # --------------------------------------------------

        match = re.search(
            r"my favorite editor is (.+)",
            lower,
        )

        if match:

            editor = (
                match.group(1)
                .strip()
                .rstrip(".!?")
            )

            return {
                "action": "UPDATE",
                "category": "preferences",
                "filename": "editor_preferences",
                "content": {
                    "favorite_editor": editor,
                },
            }

        # --------------------------------------------------
        # Projects
        # --------------------------------------------------

        match = re.search(
            r"i am building (.+)",
            lower,
        )

        if not match:

            match = re.search(
                r"i'm building (.+)",
                lower,
            )

        if match:

            project = (
                match.group(1)
                .strip()
                .rstrip(".!?")
                .title()
            )

            filename = (
                project.lower()
                .replace(" ", "_")
            )

            return {
                "action": "UPDATE",
                "category": "projects",
                "filename": filename,
                "content": {
                    "name": project,
                    "status": "In Progress",
                    "description": "User project",
                },
            }

        # --------------------------------------------------
        # Preferences
        # --------------------------------------------------

        match = re.search(
            r"i like (.+)",
            lower,
        )

        if match:

            preference = (
                match.group(1)
                .strip()
                .rstrip(".!?")
            )

            filename = (
                preference.lower()
                .replace(" ", "_")
            )

            return {
                "action": "UPDATE",
                "category": "preferences",
                "filename": filename,
                "content": {
                    "likes": preference,
                },
            }

        # --------------------------------------------------
        # Ignore Everything Else
        # --------------------------------------------------

        return {
            "action": "IGNORE",
        }


decision_engine = MemoryDecisionEngine()