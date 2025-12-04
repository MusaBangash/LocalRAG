"""import glob
from pptx import Presentation
from langchain_core.documents import Document   # correct import

# --------------------------
# 1. LOAD PPT FILES
# --------------------------

def load_pptx(path):
    prs = Presentation(path)
    slides_text = []
    
    for slide in prs.slides:
        text = ""
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
        slides_text.append(text)
    
    return slides_text

all_docs = []

ppt_files = glob.glob("lectures/*.pptx") + glob.glob("lectures/*.ppt")
print("Found PPT files:", ppt_files)

for ppt_path in ppt_files:
    slides_text = load_pptx(ppt_path)
    for slide_text in slides_text:
        all_docs.append(Document(page_content=slide_text))

print("Total slides loaded:", len(all_docs))

# --------------------------
# 2. CHUNK + EMBEDDINGS
# --------------------------

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

# Initialize ChromaDB
chroma_client = chromadb.Client(Settings(
    chroma_db_impl="duckdb+parquet",
    persist_directory="vector_db"
))

collection = chroma_client.get_or_create_collection(
    name="lecture_slides",
    metadata={"hnsw:space": "cosine"}
)

# chunking function
def chunk_text(text, chunk_size=500, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

chunks = []
ids = []

for idx, doc in enumerate(all_docs):
    for i, chunk in enumerate(chunk_text(doc.page_content)):
        chunks.append(chunk)
        ids.append(f"doc{idx}_chunk{i}")

print(f"Total text chunks: {len(chunks)}")

# embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

embeds = model.encode(chunks)

collection.add(
    documents=chunks,
    embeddings=embeds.tolist(),
    ids=ids
)

print("Embeddings stored successfully in ChromaDB!")
"""


import sys
from rag_engine import index_documents, query_documents, interactive_mode


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) == 1:
        # No arguments - show help
        print("\n" + "="*60)
        print("RAG SYSTEM - LECTURE KNOWLEDGE BASE")
        print("="*60)
        print("\nUsage:")
        print("  python main.py index              - Index all PowerPoint files")
        print("  python main.py query '<question>' - Ask a single question")
        print("  python main.py interactive        - Interactive Q&A mode")
        print("\nExamples:")
        print("  python main.py query 'What is Flask framework?'")
        print("  python main.py query 'Explain file handling in Python'")
        print("  python main.py interactive")
        print("\n" + "="*60 + "\n")
    
    elif sys.argv[1] == "index":
        # Index documents
        index_documents()
    
    elif sys.argv[1] == "query":
        # Query mode
        if len(sys.argv) < 3:
            print("Error: Please provide a question")
            print("Usage: python main.py query 'your question here'")
        else:
            question = " ".join(sys.argv[2:])
            query_documents(question)
    
    elif sys.argv[1] == "interactive":
        # Interactive mode
        interactive_mode()
    
    else:
        print(f"Unknown command: {sys.argv[1]}")
        print("Use: index, query, or interactive")