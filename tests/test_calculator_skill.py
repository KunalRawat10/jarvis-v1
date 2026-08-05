from core.skills.calculator import calculator_skill

examples = [

    "12 + 8",

    "25 * 4",

    "100 / 5",

    "50 minus 18",

    "7 times 9",

    "calculate 83 + 29",

]

for example in examples:

    print(example)

    print(
        calculator_skill.handle(example)
    )

    print()