from core.memory.storage import storage

storage.write(
    "profile",
    "user",
    "# User\n\nName: Kunal"
)

print(storage.exists("profile", "user"))

print(storage.read("profile", "user"))