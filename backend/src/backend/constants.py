from pathlib import Path

SRC_PATH = Path(__file__).parents[1]

DATA_PATH = SRC_PATH / "data"
MD_PATH = DATA_PATH / "brottsbalken.md"

VECTOR_DATABASE_PATH = SRC_PATH / "knowledge_base"
TABLE_NAME = "brottsbalken"

if __name__ == "__main__":
    print(DATA_PATH, VECTOR_DATABASE_PATH, sep="\n")
