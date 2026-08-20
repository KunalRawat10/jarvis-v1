"""
Intent Classifier

Classifies user requests into high-level intents
using weighted keyword scoring and semantic precedence logic.
"""

import re
from core.skills.intents import Intent


class IntentClassifier:

    def __init__(self):

        self.rules = {

            # ---------------------------------
            # Launcher
            # ---------------------------------

            Intent.LAUNCHER: {

                "open": 3,
                "launch": 3,
                "start": 2,
                "run": 2,

            },

            # ---------------------------------
            # Browser
            # ---------------------------------

            Intent.BROWSER: {

                "search": 3,
                "google": 3,
                "youtube": 3,
                "gmail": 3,
                "github": 3,
                "website": 2,
                "browse": 2,
                "stackoverflow": 3,
                "reddit": 3,

            },

            # ---------------------------------
            # Memory
            # ---------------------------------

            Intent.MEMORY: {

                "remember": 5,
                "forget": 5,

                "what do you know about me": 5,
                "what do you know about my": 5,
                "what have you remembered": 5,

                "tell me about me": 5,

                "who am i": 5,

                "my name": 3,

                "favorite": 2,

                "preference": 3,
                "preferences": 3,

                "project": 3,
                "projects": 3,

                "birthday": 3,

            },

            # ---------------------------------
            # Calculator
            # ---------------------------------

            Intent.CALCULATOR: {

                "calculate": 5,

            },

            # ---------------------------------
            # Filesystem
            # ---------------------------------

            Intent.FILESYSTEM: {

                "file": 3,
                "folder": 3,
                "directory": 3,

                "rename": 5,
                "re-name": 5,
                "re name": 5,
                "delete": 3,
                "copy": 3,
                "move": 3,
                "create": 5,

                "desktop": 6,
                "downloads": 6,
                "documents": 6,
                "pictures": 6,

            },

            # ---------------------------------
            # Notes
            # ---------------------------------

            Intent.NOTES: {

                "note": 6,
                "notes": 6,

                "create note": 10,
                "make note": 10,
                "open note": 10,
                "read note": 10,
                "list notes": 10,

                "write note": 10,
                "append note": 10,
                "delete note": 10,
                "write inside": 10,
                "add to it": 10,
                "write to": 6,
                "put in": 6,

            },

            # ---------------------------------
            # Web Search
            # ---------------------------------

            Intent.WEB_SEARCH: {

                "search the web": 10,
                "search online": 10,
                "look up": 8,
                "find information about": 8,
                "search for": 6,
                "latest information": 8,
                "latest info": 8,
                "latest news": 8,
                "what happened today": 8,
                "current price": 8,

            },

        }

    def classify(
        self,
        text: str,
    ) -> Intent:

        text = text.lower().strip()

        scores = {

            intent: 0

            for intent in self.rules

        }

        for intent, keywords in self.rules.items():

            for keyword, weight in keywords.items():

                pattern = r"\b" + r"\s+".join(re.escape(w) for w in keyword.split()) + r"\b"
                if re.search(pattern, text):
                    scores[intent] += weight

        # ---------------------------------
        # Semantic Precedence Logic
        # ---------------------------------
        web_targets = [
            "google",
            "youtube",
            "gmail",
            "github",
            "stackoverflow",
            "reddit",
            "facebook",
            "twitter",
            "x.com",
            "chatgpt",
            "wikipedia",
            "amazon",
            "netflix",
            "website",
            "web page",
        ]

        app_targets = [
            "chrome",
            "notepad",
            "calculator",
            "cmd",
            "terminal",
            "explorer",
            "paint",
            "word",
            "excel",
            "powerpoint",
            "vscode",
            "code",
            "spotify",
            "vlc",
        ]

        # 1. Notes Precedence Detection
        is_notepad = bool(re.search(r"\bnotepad\b", text))
        has_note_keyword = bool(re.search(r"\bnotes?\b", text)) and not is_notepad
        has_note_action = not is_notepad and bool(
            re.search(
                r"\b(create|make|start|delete|remove|list)\b.*?\b(notes?|files?)\b",
                text,
            )
            or re.search(r"\b(open|launch|read|view|show)\b.*?\bnotes?\b", text)
            or re.search(r"\b(create|make|start)\s+(?:file\s+)?[\w\s-]+\.(?:text|txt|md)\b", text)
            or re.search(r"\b(create|make|start|delete)\s+(?:a\s+|the\s+)?(note|file)\b", text)
            or re.search(r"\bnotes?\b.*?\b(called|named|titled|for)\b", text)
            or re.search(
                r"\b(write|add|put|append|type)\b.*?\b(?:inside|into|to|in|on|onto)?\s*(it|the\s+note|this\s+note|the\s+file|this\s+file)\b",
                text,
            )
            or re.search(
                r"\b(write|add|put|append|type)\b.*?\b(inside|into|to|in|on|onto)\s+that\b",
                text,
            )
            or re.search(
                r"\b(write|add|put|append)\b.*?\b(to|in|inside|on|onto)\s+(?:the\s+note\s+|note\s+|the\s+file\s+|file\s+)\w+",
                text,
            )
            or re.search(r"\bwhat\s+(?:is|are)\s+(?:in|inside)\s+.*?\bnote\b", text)
            or text in ("jarvis note", "note", "notes", "open the note", "read the note", "create a note", "make a note")
        )

        if has_note_action or (
            has_note_keyword
            and any(
                re.search(r"\b" + verb + r"\b", text)
                for verb in ["create", "make", "open", "read", "write", "add", "delete", "list"]
            )
        ):
            scores[Intent.NOTES] = max(scores[Intent.NOTES] + 15, 15)

        # 2. Detect explicit personal memory queries
        # e.g., "what is my dog's name", "what's my favorite editor", "do you remember my dog", "what do you know about me"
        has_memory_pattern = bool(
            re.search(r"^(?:what\s+is|what\'?s|when\s+is|where\s+is|who\s+is|which\s+is|tell\s+me)\s+(?:about\s+)?my\b", text)
            or re.search(r"\b(?:do\s+you|can\s+you|did\s+you)\s+(?:remember|recall|know)\s+(?:about\s+)?(?:me|my|what\s+i)\b", text)
            or re.search(r"\b(?:what\s+do\s+you|what\s+have\s+you)\s+(?:remember|remembered|know|recalled)\s+about\s+(?:me|my|myself)\b", text)
            or re.search(r"\b(?:what\s+have\s+i|what\s+did\s+i)\s+told?\s+you\s+about\s+(?:me|my|myself)\b", text)
            or re.search(r"\b(?:who\s+am\s+i|tell\s+me\s+about\s+me|tell\s+me\s+about\s+myself)\b", text)
            or re.search(r"\bmy\s+(?:favorite|favourite|preferred|preference|preferences|dog|cat|pet|pets|birthday|age|editor|ide|stack|project|projects|hobby|hobbies|email|phone|city)\b", text)
            or re.search(r"\bwhat\s+(?:is|are)\s+my\b", text)
            or text in ("what is my name", "what's my name", "who am i", "what do you know about me", "what do you remember about me")
        ) and not has_note_action and not is_notepad

        if has_memory_pattern:
            scores[Intent.MEMORY] = max(scores[Intent.MEMORY] + 15, 15)

        # 3. Detect explicit web-search action/pattern
        search_phrases = [
            "search the web",
            "search online",
            "look up",
            "find information about",
            "find info about",
            "find info on",
            "latest information",
            "latest info",
            "latest news",
            "what happened today",
            "current price",
        ]

        has_search_intent = any(phrase in text for phrase in search_phrases) or bool(
            re.search(
                r"\b(search|look\s+up|find\s+info(rmation)?)\b.*(\bfor\b|\babout\b|\bon\b|\bonline\b|\bweb\b)",
                text,
            )
        )

        has_open_verb = any(
            re.search(r"\b" + verb + r"\b", text)
            for verb in ["open", "launch", "start", "browse", "go to"]
        )
        has_web_target = any(
            re.search(r"\b" + target + r"\b", text) for target in web_targets
        )
        has_app_target = any(
            re.search(r"\b" + target + r"\b", text) for target in app_targets
        )

        if has_search_intent:
            # Explicit search intent takes precedence over browser site navigation
            scores[Intent.WEB_SEARCH] = max(
                scores[Intent.WEB_SEARCH] + 10,
                scores[Intent.BROWSER] + 10,
            )
        elif has_open_verb and has_web_target:
            # Navigation to a web target when no search intent exists -> BROWSER
            scores[Intent.BROWSER] = max(
                scores[Intent.BROWSER] + 5,
                scores[Intent.LAUNCHER] + 5,
            )
        elif has_open_verb and has_app_target:
            # Launching desktop application -> LAUNCHER
            scores[Intent.LAUNCHER] += 5
        elif has_app_target and not (has_search_intent or has_memory_pattern or has_note_action):
            # Standalone or STT noise prefix app target (e.g. "plus, chrome", "chrome") -> LAUNCHER
            scores[Intent.LAUNCHER] = max(scores[Intent.LAUNCHER] + 10, 10)

        # 4. Interjection / Acknowledgement Precedence Detection (Intent.IGNORE)
        interjection_patterns = [
            r"^(?:oh|hmm|hmmm|ah|aha|huh|umm|uh|urgh)[.!?\s]*$",
            r"^(?:thanks|thank\s+you|thankyou|thanks\s+jarvis|thank\s+you\s+jarvis)[.!?\s]*$",
            r"^(?:okay|ok|alright|got\s+it|cool)[.!?\s]*$",
        ]
        if any(re.search(pat, text, flags=re.IGNORECASE) for pat in interjection_patterns):
            scores[Intent.IGNORE] = max(scores.get(Intent.IGNORE, 0) + 20, 20)

        best_intent = max(
            scores,
            key=scores.get,
        )

        # ---------------------------------
        # Close / Action Handling
        # Distinguish: Website/Tab (BROWSER) vs Desktop Application (LAUNCHER)
        # ---------------------------------
        close_verbs = ["close", "terminate", "stop", "kill"]
        if any(re.search(r"\b" + verb + r"\b", text) for verb in close_verbs):
            from core.ai.context import context

            last_target = context.get_last_action_target()

            has_web_close = any(
                re.search(r"\b" + re.escape(w) + r"\b", text)
                for w in web_targets + ["tab", "tabs", "browser tab", "current tab", "this tab"]
            )
            has_app_close = any(
                re.search(r"\b" + re.escape(app) + r"\b", text)
                for app in app_targets + ["calc"]
            )
            has_pronoun = any(
                re.search(r"\b" + p + r"\b", text)
                for p in ["it", "that", "app", "application", "program", "browser", "window"]
            )

            if has_web_close:
                scores[Intent.BROWSER] = max(scores[Intent.BROWSER] + 15, 15)
                best_intent = max(scores, key=scores.get)
            elif has_app_close:
                scores[Intent.LAUNCHER] = max(scores[Intent.LAUNCHER] + 15, 15)
                best_intent = max(scores, key=scores.get)
            elif has_pronoun and last_target:
                if last_target.lower() in web_targets:
                    scores[Intent.BROWSER] = max(scores[Intent.BROWSER] + 15, 15)
                else:
                    scores[Intent.LAUNCHER] = max(scores[Intent.LAUNCHER] + 15, 15)
                best_intent = max(scores, key=scores.get)

        # ---------------------------------
        # Calculator Intent Detection
        # e.g., "25 plus 4", "now divide that by 5", "plus 10", "minus 3", "add 5", "subtract 2"
        # ---------------------------------
        from core.ai.context import context
        last_res = context.get_last_skill_result()

        has_calc_word = "calculate" in text
        has_number = bool(re.search(r"\b\d+(\.\d+)?\b", text))
        has_pronoun = any(
            re.search(r"\b" + p + r"\b", text)
            for p in ["that", "it", "result", "answer", "ans"]
        )
        has_math_op = any(
            re.search(r"\b" + op + r"\b", text) if op.isalpha() else (op in text)
            for op in [
                "plus",
                "minus",
                "times",
                "divide",
                "divided",
                "multiply",
                "multiplied",
                "add",
                "subtract",
                "+",
                "-",
                "*",
                "/",
            ]
        )

        number_count = len(re.findall(r"\b\d+(\.\d+)?\b", text))

        if has_calc_word or (has_math_op and number_count >= 2):
            scores[Intent.CALCULATOR] += 5
            best_intent = max(
                scores,
                key=scores.get,
            )
        elif last_res is not None and has_math_op and (has_number or has_pronoun):
            scores[Intent.CALCULATOR] += 5
            best_intent = max(
                scores,
                key=scores.get,
            )

        # ---------------------------------
        # Open file extension detection:
        # e.g., open hello.text, open report.pdf
        # (Exclude note commands handled above)
        # ---------------------------------
        if text.startswith("open ") and not has_note_action:

            if re.search(r"\b[a-zA-Z0-9_-]+\.[a-zA-Z0-9]{1,10}\b", text):

                if not re.search(r"\.(?:com|org|net|io|gov|edu)\b", text):

                    scores[Intent.FILESYSTEM] += 5

                    best_intent = max(
                        scores,
                        key=scores.get,
                    )

        if scores[best_intent] == 0:

            return Intent.AI

        return best_intent


classifier = IntentClassifier()