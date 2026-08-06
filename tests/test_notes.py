from core.notes.manager import notes_manager

print(notes_manager.create_note("Shopping"))

print(
    notes_manager.append_note(
        "Shopping",
        "Milk",
    )
)

print(
    notes_manager.read_note(
        "Shopping",
    )
)

print(
    notes_manager.delete_note(
        "Shopping",
    )
)

print(
    notes_manager.read_note(
        "Shopping",
    )
)