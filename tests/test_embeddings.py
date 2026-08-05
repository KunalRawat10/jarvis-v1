from core.memory.embeddings import embedding_engine

v1 = embedding_engine.encode("favorite editor")
v2 = embedding_engine.encode("IDE")
v3 = embedding_engine.encode("birthday")

print("Editor ↔ IDE:", v1 @ v2)
print("Editor ↔ Birthday:", v1 @ v3)