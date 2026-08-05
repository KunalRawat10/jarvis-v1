from core.skills.classifier import classifier

examples = [

    "Open Chrome",
    "Open YouTube",
    "Open GitHub",
    "Search Python tutorials",
    "Launch VS Code",
    "Remember my birthday",
    "Who am I?",
    "Calculate 25 * 42",
    "Delete report.pdf",
    "Rename folder",
    "Tell me a joke",

]

for sentence in examples:

    print(sentence)
    print("->", classifier.classify(sentence))
    print()