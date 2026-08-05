from core.memory.fact_parser import fact_parser

facts = fact_parser.parse_memory()

for fact in facts:

    print(fact)