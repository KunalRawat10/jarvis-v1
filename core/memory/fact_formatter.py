"""
Fact Formatter

Converts a structured memory fact
into a natural language response.
"""


class FactFormatter:

    def format(self, fact):

        if fact is None:

            return (
                "I couldn't find anything about that."
            )

        field = fact["field"].lower()

        value = fact["value"]

        responses = {

            "birthday":
                f"Your birthday is {value}.",

            "favorite editor":
                f"Your favorite editor is {value}.",

            "favorite programming language":
                f"Your favorite programming language is {value}.",

            "likes":
                f"You like {value}.",

            "topic":
                f"You are currently learning {value}.",

            "name":
                f"Your project is {value}.",

            "status":
                f"Your project status is {value}.",

            "description":
                value,

        }

        return responses.get(

            field,

            f"{fact['field']}: {value}",

        )


fact_formatter = FactFormatter()