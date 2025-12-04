"""
RAG Engine Module
Handles document loading, chunking, indexing, and querying
"""

import glob
from pathlib import Path
from pptx import Presentation
from langchain_core.documents import Document
from sentence_transformers import SentenceTransformer
from chromadb import PersistentClient


# ---------------------------------------------------------
# 1. LOAD PPT/PPTX FILES
# ---------------------------------------------------------

def load_pptx(path):
    """Load text from a PowerPoint file"""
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
    """Split text into overlapping chunks"""
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


# ---------------------------------------------------------
# 3. CHECK IF INDEX EXISTS
# ---------------------------------------------------------

def check_index_exists():
    """Check if the vector database has been indexed"""
    vector_db_path = Path("vector_db")
    
    if not vector_db_path.exists():
        return False
    
    try:
        client = PersistentClient(path="vector_db")
        collection = client.get_collection(name="lecture_slides")
        return collection.count() > 0
    except:
        return False


# ---------------------------------------------------------
# 4. INDEX DOCUMENTS (Store embeddings)
# ---------------------------------------------------------

def index_documents(chunk_size=500, overlap=50):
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
        doc_chunks = chunk_text(doc.page_content, chunk_size=chunk_size, overlap=overlap)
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
    print(f"\nIndexed {len(chunks)} chunks from {len(all_docs)} slides")


# ---------------------------------------------------------
# 5. QUERY KNOWLEDGE BASE
# ---------------------------------------------------------

def query_documents(question, top_k=5):
    """Query the indexed documents and return results"""
    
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
        
        # Format results
        formatted_results = []
        documents = results['documents'][0]
        distances = results['distances'][0]
        ids = results['ids'][0]
        
        for doc, dist, doc_id in zip(documents, distances, ids):
            similarity = (1 - dist) * 100  # Convert to percentage
            formatted_results.append({
                'content': doc,
                'similarity': similarity,
                'id': doc_id
            })
        
        return formatted_results
        
    except Exception as e:
        print(f"Error querying database: {e}")
        raise


# ---------------------------------------------------------
# 6. INTERACTIVE MODE (for CLI)
# ---------------------------------------------------------

def interactive_mode():
    """Interactive query mode for CLI"""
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
            
            results = query_documents(question, top_k=3)
            
            print("\n" + "="*60)
            print("RESULTS")
            print("="*60 + "\n")
            
            for i, result in enumerate(results, 1):
                similarity = result['similarity']
                print(f"[Result {i}] Similarity: {similarity:.1f}%")
                print(f"Source: {result['id']}")
                print(f"\n{result['content'].strip()}\n")
                print("-" * 60 + "\n")
            
            # Generate simple answer
            print("="*60)
            print("SUMMARY")
            print("="*60)
            print(f"\nBased on your lectures about '{question}':\n")
            
            # Show top 3 most relevant chunks
            for i, result in enumerate(results[:3], 1):
                if result['content'].strip():
                    print(f"{i}. {result['content'].strip()}\n")
            
            print("\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"Error: {e}\n")
