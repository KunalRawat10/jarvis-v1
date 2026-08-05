from core.memory.extractor import extractor

examples = [

    "My favorite editor is VS Code",

    "Favorite programming language is Python",

    "Programming language is Python",

    "I'm learning C++",

    "Working on Jarvis",

]

for sentence in examples:

    print(sentence)
    print(extractor.extract(sentence))
    print()