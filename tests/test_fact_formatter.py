from core.memory.vector_index import vector_index
from core.memory.fact_retriever import fact_retriever
from core.memory.fact_formatter import fact_formatter

vector_index.build()

questions = [

    "When is my birthday?",

    "What editor do I use?",

    "What do I like?",

    "What am I learning?",

]

for question in questions:

    print("=" * 60)

    print(question)

    print()

    fact = fact_retriever.retrieve(question)

    print(

        fact_formatter.format(fact)

    )

    print()