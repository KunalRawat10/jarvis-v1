from core.memory.vector_index import vector_index

vector_index.build()

queries = [
    "When is my birthday?",
    "What editor do I use?",
    "What do I like?",
    "What am I learning?",
]

for query in queries:

    print("=" * 60)
    print(query)
    print()

    results = vector_index.search(query)

    for score, fact in results:

        print(f"Score: {score:.3f}")
        print(f"Category: {fact['category']}")
        print(f"Field: {fact['field']}")
        print(f"Value: {fact['value']}")
        print()