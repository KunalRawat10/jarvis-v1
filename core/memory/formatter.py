"""
Memory Formatter

Converts markdown memory into
natural language responses.
"""


class MemoryFormatter:

    def format(
        self,
        memory: str,
    ) -> str:

        if not memory.strip():

            return "I don't know anything about you yet."

        lines = memory.splitlines()

        responses = []

        i = 0

        while i < len(lines):

            line = lines[i].strip()

            if line.startswith("##"):

                field = line[2:].strip().lower()

                value = ""

                if i + 1 < len(lines):

                    value = lines[i + 1].strip()

                if value:

                    responses.append(
                        self._sentence(
                            field,
                            value,
                        )
                    )

                i += 2
                continue

            i += 1

        if not responses:

            return (
                "I don't know anything about you yet."
            )

        return (
            "Here's what I know about you:\n\n"
            + "\n".join(
                f"• {sentence}"
                for sentence in responses
            )
        )

    def _sentence(
        self,
        field: str,
        value: str,
    ) -> str:

        field = field.lower()

        templates = {

            "birthday":
                f"Your birthday is {value}.",

            "name":
                f"Your name is {value}.",

            "favorite editor":
                f"Your favorite editor is {value}.",

            "favorite programming language":
                f"Your favorite programming language is {value}.",

            "likes":
                f"You like {value}.",

            "dislikes":
                f"You dislike {value}.",

            "current project":
                f"You're currently working on {value}.",

            "building":
                f"You're building {value}.",

            "topic":
                f"You're learning {value}.",

            "learning":
                f"You're learning {value}.",

        }

        return templates.get(

            field,

            f"{field.title()}: {value}.",

        )


formatter = MemoryFormatter()