"""
Web Search Skill

Retrieves real-time information from the web and synthesizes answers via AI.
"""

import re
from core.ai.context import context
from core.ai.service import ai_service
from core.logger import logger
from core.search.service import web_search_service
from core.skills.base import Skill
from core.skills.intents import Intent


class WebSearchSkill(Skill):

    @property
    def name(self) -> str:
        return "web_search"

    @property
    def description(self) -> str:
        return "Search the web for current or live information."

    @property
    def intent(self) -> Intent:
        return Intent.WEB_SEARCH

    def extract_query(self, prompt: str) -> str:
        """
        Extract normalized search query from prompt by stripping STT voice prefixes.
        """
        text = prompt.strip()

        patterns = [
            r"^(?:please\s+)?search\s+(?:now\s+web|the\s+web|online|web|google|youtube)\s+for\s+",
            r"^(?:please\s+)?search\s+for\s+",
            r"^(?:please\s+)?look\s+up\s+(?:the\s+)?",
            r"^(?:please\s+)?find\s+info(?:rmation)?\s+(?:about|on)\s+",
            r"^(?:please\s+)?what\s+is\s+the\s+latest\s+info(?:rmation)?\s+(?:about|on)\s+",
            r"^(?:please\s+)?what\s+is\s+the\s+latest\s+news\s+(?:about|on)\s+",
            r"^(?:please\s+)?what\s+happened\s+today\s+(?:with|on)\s+",
            r"^(?:please\s+)?what\s+is\s+the\s+current\s+price\s+of\s+",
            r"^(?:please\s+)?web\s+search\s+(?:for\s+)?",
            r"^(?:please\s+)?search\s+",
        ]

        query = text
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                extracted = text[match.end():].strip()
                if extracted:
                    query = extracted
                    break

        query = re.sub(r"^\s*:\s*", "", query)
        query = re.sub(r"\s+online\s*$", "", query, flags=re.IGNORECASE)
        if re.match(r"^the\s+latest\b", query, flags=re.IGNORECASE):
            query = query[4:].strip()

        return query.strip() or text

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        query = self.extract_query(prompt)
        logger.info(f"WebSearchSkill processing query: '{query}' from prompt: '{prompt}'")

        # -----------------------------
        # Perform Web Search
        # -----------------------------
        response = web_search_service.search(query)

        # -----------------------------
        # Handle Provider Failures vs Genuine Empty Results
        # -----------------------------
        if not response.success:
            logger.warning(
                f"Web search provider failed: {response.error_message}"
            )
            reply = "I couldn't access web search right now."
            context.add_user(prompt)
            context.add_assistant(reply)
            context.record_skill(Intent.WEB_SEARCH, "web_search", result=reply)
            return reply

        if not response.results:
            reply = f"I searched the web for '{query}', but couldn't find any relevant results."
            context.add_user(prompt)
            context.add_assistant(reply)
            context.record_skill(Intent.WEB_SEARCH, "web_search", result=reply)
            return reply

        results = response.results

        # -----------------------------
        # Format Structured Search Context (max 500 chars per result to keep prompt bounded)
        # -----------------------------
        formatted_results = []
        for r in results:
            snippet_trimmed = r.snippet[:500].strip() if r.snippet else "(no description)"
            title_trimmed = r.title[:120].strip()
            formatted_results.append(
                f"[Result]\nTitle: {title_trimmed}\nSource: {r.source}\nSummary: {snippet_trimmed}"
            )
        search_payload = "\n\n".join(formatted_results)

        # -----------------------------
        # Build Clean Synthesis Prompt
        # -----------------------------
        full_prompt = (
            f"Web search results for \"{query}\":\n\n"
            f"{search_payload}\n\n"
            f"---\n"
            f"User asked: \"{prompt}\"\n\n"
            f"Based only on the search results above, give a direct spoken answer in 1 to 2 sentences "
            f"(maximum 25 words). State only the most relevant current fact or headline. "
            f"If the search results do not contain relevant information to answer the question, "
            f"reply with exactly: 'I found search results but they didn't contain specific information on that.' "
            f"Do not invent facts. Do not use Markdown."
        )

        try:
            reply = ai_service.chat(full_prompt)
            if not reply or not reply.strip():
                reply = "I found web results, but couldn't summarize them right now."
            context.add_user(prompt)
            context.add_assistant(reply)
            context.record_skill(Intent.WEB_SEARCH, "web_search", result=reply)
            return reply
        except Exception as e:
            logger.exception(f"WebSearchSkill AI synthesis error: {e}")
            reply = "I found web results, but couldn't summarize them right now."
            context.add_user(prompt)
            context.add_assistant(reply)
            context.record_skill(Intent.WEB_SEARCH, "web_search", result=reply)
            return reply


web_search_skill = WebSearchSkill()
