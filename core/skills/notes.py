"""
Notes Skill

Handles natural language note creation, reading, contextual writing/appending,
opening, listing, and deletion.
"""

import re
from typing import Optional

from core.ai.context import context
from core.notes.manager import notes_manager
from core.skills.base import Skill
from core.skills.intents import Intent


class NotesSkill(Skill):

    @property
    def name(self) -> str:
        return "notes"

    @property
    def description(self) -> str:
        return (
            "Create, read, write, open, delete, "
            "and list notes."
        )

    @property
    def intent(self) -> Intent:
        return Intent.NOTES

    def _resolve_user_name_if_requested(self, text: str) -> str:
        """
        If text asks to write 'my name', resolve the user's name from profile memory
        or default to 'Kunal'.
        """
        if re.search(r"\bmy\s+name\b", text, flags=re.IGNORECASE):
            try:
                from core.memory.fact_retriever import FactRetriever
                retriever = FactRetriever()
                name_fact = retriever.get_fact("name") or retriever.get_fact("user_name")
                if name_fact:
                    return re.sub(r"\bmy\s+name\b", name_fact, text, flags=re.IGNORECASE)
            except Exception:
                pass
        return text

    def handle(
        self,
        prompt: str,
    ) -> str | None:
        raw_text = prompt.strip()
        text = raw_text.lower().rstrip(".?!")

        # -------------------------
        # 1. List notes
        # -------------------------
        if text in ["list notes", "list all notes", "show notes", "show all notes", "show my notes"]:
            result = notes_manager.list_notes()
            context.record_skill(Intent.NOTES, "notes", result)
            return result

        # -------------------------
        # 2. Create note
        # e.g., "create a note called test", "make note shopping", "create note named test"
        # -------------------------
        create_match = re.search(
            r"^(?:please\s+)?(?:create|make|start)\s+(?:a\s+)?note(?:\s+(?:called|named|titled|for))?\s*(.+)$",
            text,
            flags=re.IGNORECASE,
        )
        if not create_match:
            create_match = re.search(
                r"^(?:please\s+)?note\s+(?:called|named|titled)\s*(.+)$",
                text,
                flags=re.IGNORECASE,
            )

        if create_match:
            note_name = create_match.group(1).strip().strip("'\"")
            # If user said "called test" or "named test" and regex didn't strip it
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            if note_name:
                result = notes_manager.create_note(note_name)
                context.record_skill(Intent.NOTES, "notes", result, target=note_name)
                return result

        # -------------------------
        # 3. Open note (Action)
        # e.g., "open test note", "open the test note", "open note called test"
        # -------------------------
        open_match = re.search(
            r"^(?:please\s+)?(?:open|launch|view)\s+(?:the\s+|my\s+)?note(?:\s+(?:called|named|titled))?\s*(.+)$",
            text,
            flags=re.IGNORECASE,
        )
        if not open_match:
            open_match = re.search(
                r"^(?:please\s+)?(?:open|launch|view)\s+(?:the\s+|my\s+)?(.+?)\s+note$",
                text,
                flags=re.IGNORECASE,
            )

        if open_match:
            note_name = open_match.group(1).strip().strip("'\"")
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            if note_name:
                result = notes_manager.open_note(note_name)
                context.record_skill(Intent.NOTES, "notes", result, target=note_name)
                return result

        # -------------------------
        # 4. Read note (Information)
        # e.g., "read test note", "what is in test note", "show test note"
        # -------------------------
        read_match = re.search(
            r"^(?:please\s+)?(?:read|get)\s+(?:the\s+|my\s+)?note(?:\s+(?:called|named|titled))?\s*(.+)$",
            text,
            flags=re.IGNORECASE,
        )
        if not read_match:
            read_match = re.search(
                r"^(?:please\s+)?(?:read|get)\s+(?:the\s+|my\s+)?(.+?)\s+note$",
                text,
                flags=re.IGNORECASE,
            )
        if not read_match:
            read_match = re.search(
                r"^(?:please\s+)?what\s+(?:is|are)\s+(?:in|inside)\s+(?:the\s+|my\s+)?(?:note\s+called\s+|note\s+named\s+|note\s+)?(.+)$",
                text,
                flags=re.IGNORECASE,
            )

        if read_match:
            note_name = read_match.group(1).strip().strip("'\"")
            note_name = re.sub(r"\s+note$", "", note_name, flags=re.IGNORECASE).strip()
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            if note_name:
                result = notes_manager.read_note(note_name)
                context.record_skill(Intent.NOTES, "notes", result, target=note_name)
                return result

        # -------------------------
        # 5. Write / Append to note (Contextual vs Explicit)
        # e.g., "write my name inside it", "add milk to shopping note", "put eggs in the note"
        # -------------------------
        # 5a. Contextual append ("inside it", "to it", "in the note")
        contextual_write_match = re.search(
            r"^(?:please\s+)?(?:write|add|put|append|type)\s+(.+?)\s+(?:inside|into|to|in)\s+(?:it|that|the\s+note|this\s+note)$",
            text,
            flags=re.IGNORECASE,
        )
        if contextual_write_match:
            raw_content = contextual_write_match.group(1).strip()
            content = self._resolve_user_name_if_requested(raw_content)

            active_note = notes_manager.get_active_note()
            if not active_note:
                return "No active note is selected. Please specify which note to write to."

            result = notes_manager.append_note(active_note, content)
            context.record_skill(Intent.NOTES, "notes", result, target=active_note)
            return result

        # 5b. Explicit note append ("write milk to shopping", "add eggs in note shopping")
        explicit_write_match = re.search(
            r"^(?:please\s+)?(?:write|add|put|append|type)\s+(.+?)\s+(?:inside|into|to|in)\s+(?:the\s+note\s+|note\s+)?(.+)$",
            text,
            flags=re.IGNORECASE,
        )
        if explicit_write_match:
            raw_content = explicit_write_match.group(1).strip()
            note_name = explicit_write_match.group(2).strip().strip("'\"")
            note_name = re.sub(r"\s+note$", "", note_name, flags=re.IGNORECASE).strip()
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()

            content = self._resolve_user_name_if_requested(raw_content)
            if note_name and content:
                result = notes_manager.append_note(note_name, content)
                context.record_skill(Intent.NOTES, "notes", result, target=note_name)
                return result

        # -------------------------
        # 6. Delete note
        # e.g., "delete note test", "remove the test note"
        # -------------------------
        delete_match = re.search(
            r"^(?:please\s+)?(?:delete|remove)\s+(?:the\s+|my\s+)?note(?:\s+(?:called|named|titled))?\s*(.+)$",
            text,
            flags=re.IGNORECASE,
        )
        if not delete_match:
            delete_match = re.search(
                r"^(?:please\s+)?(?:delete|remove)\s+(?:the\s+|my\s+)?(.+?)\s+note$",
                text,
                flags=re.IGNORECASE,
            )

        if delete_match:
            note_name = delete_match.group(1).strip().strip("'\"")
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            if note_name:
                result = notes_manager.delete_note(note_name)
                context.record_skill(Intent.NOTES, "notes", result, target=note_name)
                return result

        return None


notes_skill = NotesSkill()