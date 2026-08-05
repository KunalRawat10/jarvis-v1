from core.ai.service import ai_service

reply = ai_service.chat(
    "Say hello in one sentence."
)

print(reply)