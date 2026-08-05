from core.skills.browser import browser_skill

examples = [

    "Open Google",

    "Open YouTube",

    "Open GitHub",

    "Open ChatGPT",

    "Search Python decorators",

]

for example in examples:

    print(example)

    print(
        browser_skill.handle(example)
    )

    print()