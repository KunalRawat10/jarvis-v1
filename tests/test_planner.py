from core.skills.planner import skill_planner


examples = [

    "Open Chrome",

    "Launch VS Code",

    "Search Python tutorials",

    "Calculate 25 * 42",

    "Open GitHub",

]


for prompt in examples:

    skill, score = skill_planner.plan(
        prompt
    )

    print("=" * 50)

    print(prompt)

    print()

    print("Skill :", skill.name)

    print("Score :", round(score, 3))