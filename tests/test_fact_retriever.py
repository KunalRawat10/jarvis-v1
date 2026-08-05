from core.memory.vector_index import vector_index
from core.memory.fact_retriever import fact_retriever

vector_index.build()

questions = [

    "When is my birthday?",

    "What editor do I use?",

    "What do I like?",

    "What am I learning?",

    "What project am I building?",

]

for question in questions:

    print("=" * 60)

    print(question)

    print()

    print(
        fact_retriever.retrieve(question)
    )

    print()