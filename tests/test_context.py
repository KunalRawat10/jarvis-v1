from core.ai.context import context

context.clear()

context.add_user("Hello")
context.add_assistant("Hi!")

context.add_user("My name is Kunal.")

print("----- Prompt -----")
print(context.build_prompt())

print("\n----- History -----")
print(context.get_history())