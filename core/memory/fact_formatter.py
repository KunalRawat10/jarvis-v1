"""
Fact Formatter

Converts structured memory facts
into natural conversational responses.
"""


class FactFormatter:

    def format(self, fact) -> str:

        if not fact:

            return "I don't think you've told me that yet."

        category = str(fact.get("category", "")).lower().strip()

        field = str(fact.get("field", "")).lower().strip()

        value = str(fact.get("value", "")).strip()

        if category == "projects" and field == "name":

            return f"You're working on {value}."

        responses = {

            "name":
                f"Your name is {value}.",

            "birthday":
                f"Your birthday is {value}.",

            "city":
                f"You live in {value}.",

            "location":
                f"You live in {value}.",

            "dog_name":
                f"Your dog's name is {value}.",

            "dog":
                f"Your dog's name is {value}.",

            "cat_name":
                f"Your cat's name is {value}.",

            "cat":
                f"Your cat's name is {value}.",

            "pet_name":
                f"Your pet's name is {value}.",

            "pet":
                f"Your pet is {value}.",

            "favorite editor":
                f"Your favorite editor is {value}.",

            "editor":
                f"Your favorite editor is {value}.",

            "ide":
                f"Your IDE is {value}.",

            "favorite programming language":
                f"Your favorite programming language is {value}.",

            "programming language":
                f"Your favorite programming language is {value}.",

            "language":
                f"Your favorite programming language is {value}.",

            "likes":
                f"You like {value}.",

            "like":
                f"You like {value}.",

            "topic":
                f"You are learning {value}.",

            "learning":
                f"You are learning {value}.",

            "project":
                f"You're working on {value}.",

            "status":
                f"Your project status is {value}.",

            "description":
                value,

        }

        return responses.get(

            field,

            f"Your {field.replace('_', ' ')} is {value}.",

        )

    def get_summary_phrases(self, facts: list) -> list:

        if not facts:

            return []

        name_val = None

        birthday_val = None

        editor_val = None

        lang_val = None

        learning_val = None

        project_val = None

        likes_list = []

        other_phrases = []

        for fact in facts:

            cat = str(fact.get("category", "")).lower().strip()

            field = str(fact.get("field", "")).lower().strip()

            val = str(fact.get("value", "")).strip()

            if not val:

                continue

            if cat == "projects" and field == "name":

                project_val = val

            elif field in ("name", "user name", "my name"):

                name_val = val

            elif field in ("birthday", "birthdate"):

                birthday_val = val

            elif "editor" in field or field == "ide":

                editor_val = val

            elif "language" in field:

                lang_val = val

            elif field in ("likes", "like"):

                if val not in likes_list:

                    likes_list.append(val)

            elif "learning" in field or field == "topic":

                learning_val = val

            elif "project" in field:

                project_val = val

            else:

                other_phrases.append(f"your {field} is {val}")

        phrases = []

        if name_val:

            phrases.append(f"your name is {name_val}")

        if likes_list:

            if len(likes_list) == 1:

                phrases.append(f"you like {likes_list[0]}")

            elif len(likes_list) == 2:

                phrases.append(f"you like {likes_list[0]} and {likes_list[1]}")

            else:

                phrases.append(

                    f"you like {', '.join(likes_list[:-1])}, and {likes_list[-1]}"

                )

        if project_val:

            phrases.append(f"you're working on {project_val}")

        if editor_val:

            phrases.append(f"you prefer {editor_val}")

        if lang_val and lang_val not in likes_list:

            phrases.append(f"your favorite programming language is {lang_val}")

        if learning_val:

            phrases.append(f"you're learning {learning_val}")

        if birthday_val:

            phrases.append(f"your birthday is {birthday_val}")

        phrases.extend(other_phrases)

        unique_phrases = []

        for p in phrases:

            if p not in unique_phrases:

                unique_phrases.append(p)

        return unique_phrases

    def format_summary(self, facts: list) -> str:

        unique_phrases = self.get_summary_phrases(facts)

        if not unique_phrases:

            return "I don't think you've told me that yet."

        if len(unique_phrases) == 1:

            first = unique_phrases[0]

            return first[0].upper() + first[1:] + "."

        if len(unique_phrases) <= 3:

            body = ", ".join(unique_phrases[:-1]) + f", and {unique_phrases[-1]}"

            return body[0].upper() + body[1:] + "."

        top = unique_phrases[:3]

        body = ", ".join(top[:-1]) + f", and {top[-1]}"

        return (

            f"I remember quite a few things about you. "

            f"{body[0].upper() + body[1:]}, "

            f"and I have a few other preferences saved if you'd like to hear more."

        )

    def format_remaining(self, facts: list, offset: int = 3) -> str:

        unique_phrases = self.get_summary_phrases(facts)

        remaining = unique_phrases[offset:]

        if not remaining:

            return "That's everything I currently have saved about you."

        if len(remaining) == 1:

            first = remaining[0]

            return "Sure. " + first[0].upper() + first[1:] + "."

        body = ", ".join(remaining[:-1]) + f", and {remaining[-1]}"

        return f"Sure. {body[0].upper() + body[1:]}."


fact_formatter = FactFormatter()