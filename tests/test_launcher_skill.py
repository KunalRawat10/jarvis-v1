"""
Launcher Router Test
"""

from core.router import handle_request


examples = [

    "Open Notepad",

    "Open Chrome",

    "Open Calculator",

    "Open Google",

]

for example in examples:

    print("=" * 50)

    print(example)

    print()

    handled, response = handle_request(example)

    print("Handled:", handled)

    print("Response:", response)

    print()