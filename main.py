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


import glob
import sys
from pptx import Presentation
from langchain_core.documents import Document
from sentence_transformers import SentenceTransformer
from chromadb import PersistentClient

# ---------------------------------------------------------
# 1. LOAD PPT/PPTX FILES
# ---------------------------------------------------------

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


# ---------------------------------------------------------
# 2. CHUNK THE TEXT
# ---------------------------------------------------------

def chunk_text(text, chunk_size=500, overlap=50):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


# ---------------------------------------------------------
# 3. INDEX DOCUMENTS (Store embeddings)
# ---------------------------------------------------------

def index_documents():
    """Load and index all PowerPoint documents"""
    print("\n" + "="*60)
    print("INDEXING MODE - Loading documents...")
    print("="*60 + "\n")
    
    all_docs = []
    ppt_files = glob.glob("lectures/*.pptx") + glob.glob("lectures/*.ppt")
    print(f"Found {len(ppt_files)} PPT files")

    for ppt_path in ppt_files:
        slides_text = load_pptx(ppt_path)
        for slide_text in slides_text:
            all_docs.append(Document(page_content=slide_text))

    print(f"Total slides loaded: {len(all_docs)}")

    # Create chunks
    chunks = []
    ids = []

    for idx, doc in enumerate(all_docs):
        doc_chunks = chunk_text(doc.page_content)
        for i, chunk in enumerate(doc_chunks):
            chunks.append(chunk)
            ids.append(f"doc{idx}_chunk{i}")

    print(f"Total text chunks: {len(chunks)}")

    # Store embeddings
    client = PersistentClient(path="vector_db")
    collection = client.get_or_create_collection(
        name="lecture_slides",
        metadata={"hnsw:space": "cosine"}
    )

    model = SentenceTransformer("all-MiniLM-L6-v2")
    print("\nGenerating embeddings...")
    embeds = model.encode(chunks, show_progress_bar=True)

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeds.tolist()
    )

    print("\n" + "="*60)
    print("✓ Embeddings stored successfully in ChromaDB!")
    print("="*60)
    print("\nTo query, run: python main.py query 'your question'")


# ---------------------------------------------------------
# 4. QUERY KNOWLEDGE BASE
# ---------------------------------------------------------

def query_documents(question, top_k=5):
    """Query the indexed documents"""
    print("\n" + "="*60)
    print("QUERY MODE")
    print("="*60)
    print(f"\nQuestion: {question}\n")
    
    try:
        # Load ChromaDB
        client = PersistentClient(path="vector_db")
        collection = client.get_collection(name="lecture_slides")
        
        # Load model and encode question
        model = SentenceTransformer("all-MiniLM-L6-v2")
        query_embedding = model.encode([question])
        
        # Search
        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=top_k
        )
        
        # Display results
        print("-" * 60)
        print("RELEVANT CONTENT FROM LECTURES:")
        print("-" * 60 + "\n")
        
        documents = results['documents'][0]
        distances = results['distances'][0]
        ids = results['ids'][0]
        
        for i, (doc, dist, doc_id) in enumerate(zip(documents, distances, ids), 1):
            similarity = (1 - dist) * 100  # Convert to percentage
            print(f"[Result {i}] Similarity: {similarity:.1f}%")
            print(f"Source: {doc_id}")
            print(f"\n{doc.strip()}\n")
            print("-" * 60 + "\n")
        
        # Generate simple answer
        print("="*60)
        print("SUMMARY")
        print("="*60)
        print(f"\nBased on your lectures about '{question}':\n")
        
        # Show top 3 most relevant chunks
        for i, doc in enumerate(documents[:3], 1):
            if doc.strip():
                print(f"{i}. {doc.strip()}\n")
        
    except Exception as e:
        print(f"Error querying database: {e}")
        print("\nMake sure you've indexed the documents first:")
        print("  python main.py index")


# ---------------------------------------------------------
# 5. INTERACTIVE MODE
# ---------------------------------------------------------

def interactive_mode():
    """Interactive query mode"""
    print("\n" + "="*60)
    print("INTERACTIVE MODE")
    print("="*60)
    print("\nAsk questions about your lectures!")
    print("Type 'quit' or 'exit' to stop\n")
    
    while True:
        try:
            question = input("Your question: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye! 👋")
                break
            
            if not question:
                continue
            
            query_documents(question, top_k=3)
            print("\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"Error: {e}\n")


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