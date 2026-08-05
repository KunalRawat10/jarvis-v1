from core.memory.retriever import retriever

queries = [

    "python",

    "editor",

    "jarvis",

    "learning",

]

for query in queries:

    print("=" * 50)

    print(query)

    print()

    print(
        retriever.retrieve(query)
    )

    print()