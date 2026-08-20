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
        if text in ["list notes", "list all notes", "show notes", "show all notes", "show my notes", "list files"]:
            result = notes_manager.list_notes()
            context.record_skill(Intent.NOTES, "notes", result)
            return result

        # -------------------------
        # 2. Create note / file
        # e.g., "create a note", "create a note called test", "create test 3.text", "make note shopping"
        # -------------------------
        create_match = re.search(
            r"^(?:please\s+)?(?:create|make|start)\s+(?:a\s+)?(?:note|file)(?:\s+(?:called|named|titled|for))?(?:\s+(.+))?$",
            text,
            flags=re.IGNORECASE,
        )
        if not create_match:
            create_match = re.search(
                r"^(?:please\s+)?(?:create|make|start)\s+(?:file\s+)?(.+?\.(?:text|txt|md))$",
                text,
                flags=re.IGNORECASE,
            )
        if not create_match:
            create_match = re.search(
                r"^(?:please\s+)?(?:note|file)\s+(?:called|named|titled)\s*(.+)$",
                text,
                flags=re.IGNORECASE,
            )
        if not create_match and text in ("create a note", "create note", "make a note", "make note", "start a note", "start note", "jarvis note", "note"):
            note_name = "note"
            result = notes_manager.create_note(note_name)
            context.record_skill(Intent.NOTES, "notes", result, target=note_name)
            return result

        if create_match:
            try:
                raw_name = create_match.group(1)
            except IndexError:
                raw_name = None
            note_name = (raw_name or "note").strip().strip("'\"")
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            if not note_name:
                note_name = "note"
            result = notes_manager.create_note(note_name)
            context.record_skill(Intent.NOTES, "notes", result, target=note_name)
            return result

        # -------------------------
        # 3. Open note / file (Action)
        # e.g., "open the note", "open test note", "open test 3.text", "open test, read.text"
        # -------------------------
        open_match = re.search(
            r"^(?:please\s+)?(?:open|launch|view)\s+(?:the\s+|my\s+)?(?:note|file)(?:\s+(?:called|named|titled))?(?:\s+(.+))?$",
            text,
            flags=re.IGNORECASE,
        )
        if not open_match:
            open_match = re.search(
                r"^(?:please\s+)?(?:open|launch|view)\s+(?:the\s+|my\s+)?(.+?)\s+(?:note|file)$",
                text,
                flags=re.IGNORECASE,
            )
        if not open_match:
            open_match = re.search(
                r"^(?:please\s+)?(?:open|launch|view)\s+(?:file\s+)?(.+?\.(?:text|txt|md))$",
                text,
                flags=re.IGNORECASE,
            )
        if not open_match and text in ("open the note", "open note", "open active note", "open my note", "open file", "open the file"):
            note_name = notes_manager.get_active_note() or "note"
            result = notes_manager.open_note(note_name)
            context.record_skill(Intent.NOTES, "notes", result, target=note_name)
            return result

        if open_match:
            try:
                raw_name = open_match.group(1)
            except IndexError:
                raw_name = None
            note_name = (raw_name or notes_manager.get_active_note() or "note").strip().strip("'\"")
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            result = notes_manager.open_note(note_name)
            context.record_skill(Intent.NOTES, "notes", result, target=note_name)
            return result

        # -------------------------
        # 4. Read note / file (Information)
        # e.g., "read test note", "what is in test note", "read test 3.text"
        # -------------------------
        read_match = re.search(
            r"^(?:please\s+)?(?:read|get)\s+(?:the\s+|my\s+)?(?:note|file)(?:\s+(?:called|named|titled))?(?:\s+(.+))?$",
            text,
            flags=re.IGNORECASE,
        )
        if not read_match:
            read_match = re.search(
                r"^(?:please\s+)?(?:read|get)\s+(?:the\s+|my\s+)?(.+?)\s+(?:note|file)$",
                text,
                flags=re.IGNORECASE,
            )
        if not read_match:
            read_match = re.search(
                r"^(?:please\s+)?(?:read|get)\s+(?:file\s+)?(.+?\.(?:text|txt|md))$",
                text,
                flags=re.IGNORECASE,
            )
        if not read_match:
            read_match = re.search(
                r"^(?:please\s+)?what\s+(?:is|are)\s+(?:in|inside)\s+(?:the\s+|my\s+)?(?:note\s+called\s+|note\s+named\s+|note\s+|file\s+)?(.+)$",
                text,
                flags=re.IGNORECASE,
            )
        if not read_match and text in ("read the note", "read note", "read active note", "read my note", "read file", "read the file"):
            note_name = notes_manager.get_active_note() or "note"
            result = notes_manager.read_note(note_name)
            context.record_skill(Intent.NOTES, "notes", result, target=note_name)
            return result

        if read_match:
            try:
                raw_name = read_match.group(1)
            except IndexError:
                raw_name = None
            note_name = (raw_name or notes_manager.get_active_note() or "note").strip().strip("'\"")
            note_name = re.sub(r"\s+(?:note|file)$", "", note_name, flags=re.IGNORECASE).strip()
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            result = notes_manager.read_note(note_name)
            context.record_skill(Intent.NOTES, "notes", result, target=note_name)
            return result

        # -------------------------
        # 5. Write / Append to note (Contextual vs Explicit)
        # e.g., "write my name on it", "write my name inside it", "add milk to shopping note", "put eggs in the note"
        # -------------------------
        # 5a. Contextual append ("inside it", "to it", "on it", "in the note", "on the note")
        contextual_write_match = re.search(
            r"^(?:please\s+)?(?:write|add|put|append|type)[,\s]+\s*(.+?)\s+(?:inside|into|to|in|on|onto|and\s+sign|to\s+sign)?\s+(?:it|that|the\s+note|this\s+note|the\s+file|this\s+file)$",
            text,
            flags=re.IGNORECASE,
        )
        if contextual_write_match:
            raw_content = contextual_write_match.group(1).strip()
            raw_content = re.sub(r"^[,\s:]+", "", raw_content)
            raw_content = re.sub(r"\s+and\s+sign$", "", raw_content, flags=re.IGNORECASE).strip()
            content = self._resolve_user_name_if_requested(raw_content)

            active_note = notes_manager.get_active_note()
            if not active_note:
                return "No active note is selected. Please specify which note to write to."

            result = notes_manager.append_note(active_note, content)
            context.record_skill(Intent.NOTES, "notes", result, target=active_note)
            return result

        # 5b. Explicit note append ("write milk to shopping", "add eggs in note shopping")
        explicit_write_match = re.search(
            r"^(?:please\s+)?(?:write|add|put|append|type)\s+(.+?)\s+(?:inside|into|to|in|on|onto)\s+(?:the\s+note\s+|note\s+|the\s+file\s+|file\s+)?(.+)$",
            text,
            flags=re.IGNORECASE,
        )
        if explicit_write_match:
            raw_content = explicit_write_match.group(1).strip()
            note_name = explicit_write_match.group(2).strip().strip("'\"")
            note_name = re.sub(r"\s+(?:note|file)$", "", note_name, flags=re.IGNORECASE).strip()
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()

            content = self._resolve_user_name_if_requested(raw_content)
            if note_name and content:
                result = notes_manager.append_note(note_name, content)
                context.record_skill(Intent.NOTES, "notes", result, target=note_name)
                return result

        # -------------------------
        # 6. Delete note / file
        # e.g., "delete note test", "remove the test note"
        # -------------------------
        delete_match = re.search(
            r"^(?:please\s+)?(?:delete|remove)\s+(?:the\s+|my\s+)?(?:note|file)(?:\s+(?:called|named|titled))?(?:\s+(.+))?$",
            text,
            flags=re.IGNORECASE,
        )
        if not delete_match:
            delete_match = re.search(
                r"^(?:please\s+)?(?:delete|remove)\s+(?:the\s+|my\s+)?(.+?)\s+(?:note|file)$",
                text,
                flags=re.IGNORECASE,
            )

        if delete_match:
            try:
                raw_name = delete_match.group(1)
            except IndexError:
                raw_name = None
            note_name = (raw_name or notes_manager.get_active_note() or "").strip().strip("'\"")
            note_name = re.sub(r"^(?:called|named|titled|for)\s+", "", note_name, flags=re.IGNORECASE).strip()
            if note_name:
                result = notes_manager.delete_note(note_name)
                context.record_skill(Intent.NOTES, "notes", result, target=note_name)
                return result

        return None


notes_skill = NotesSkill()