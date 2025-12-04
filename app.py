import streamlit as st
import sys
from pathlib import Path
from rag_engine import index_documents, query_documents, check_index_exists

# Page configuration
st.set_page_config(
    page_title="Local RAG - Lecture Knowledge Base",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.2rem;
    }
    .result-box {
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        margin: 1rem 0;
        background-color: #f0f2f6;
        border-radius: 0.5rem;
    }
    .similarity-score {
        display: inline-block;
        background-color: #1f77b4;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 0.25rem;
        font-weight: bold;
        margin-right: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("📚 Local RAG - Lecture Knowledge Base")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    tab1, tab2 = st.tabs(["Configuration", "About"])
    
    with tab1:
        st.subheader("Query Settings")
        top_k = st.slider(
            "Number of results to return",
            min_value=1,
            max_value=10,
            value=5,
            help="How many relevant document chunks to retrieve"
        )
        
        st.subheader("Indexing")
        chunk_size = st.number_input(
            "Chunk size (characters)",
            min_value=100,
            max_value=2000,
            value=500,
            step=100
        )
        overlap = st.number_input(
            "Chunk overlap (characters)",
            min_value=0,
            max_value=500,
            value=50,
            step=10
        )
    
    with tab2:
        st.markdown("""
        ### About Local RAG
        
        A local Retrieval-Augmented Generation system that:
        - 📄 Processes PowerPoint lecture slides
        - 🔍 Creates semantic embeddings
        - 💾 Stores in vector database (ChromaDB)
        - ❓ Answers questions based on lectures
        
        **Model**: all-MiniLM-L6-v2
        
        **Storage**: vector_db/ directory
        """)

# Main tabs
main_tab1, main_tab2, main_tab3 = st.tabs(["🔍 Query", "📑 Index", "ℹ️ Info"])

with main_tab1:
    st.header("Query Your Lectures")
    
    # Check if index exists
    if not check_index_exists():
        st.warning("⚠️ No indexed documents found. Please index your lectures first using the 'Index' tab.")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        question = st.text_input(
            "Ask a question about your lectures:",
            placeholder="E.g., What is Flask framework?",
            help="Enter your question and press Enter or click the button below"
        )
    
    with col2:
        search_button = st.button("🔍 Search", use_container_width=True)
    
    # Handle query
    if search_button and question:
        with st.spinner("Searching through lectures..."):
            try:
                results = query_documents(question, top_k=top_k)
                
                if results:
                    st.success(f"Found {len(results)} relevant results")
                    
                    st.markdown("---")
                    st.subheader("📋 Results")
                    
                    for i, result in enumerate(results, 1):
                        with st.container():
                            col1, col2 = st.columns([1, 4])
                            
                            with col1:
                                similarity = result['similarity']
                                st.markdown(f"<span class='similarity-score'>{similarity:.1f}%</span>", 
                                          unsafe_allow_html=True)
                            
                            with col2:
                                st.caption(f"**Source**: {result['id']}")
                            
                            st.markdown(f"*Result {i}:*")
                            st.write(result['content'].strip())
                            st.markdown("---")
                    
                    # Summary
                    st.subheader("💡 Summary")
                    top_results = results[:3]
                    summary_text = "\n\n".join([f"• {r['content'].strip()}" for r in top_results])
                    st.info(summary_text)
                else:
                    st.warning("No results found. Try a different question.")
                    
            except Exception as e:
                st.error(f"Error querying database: {str(e)}")
    
    elif search_button and not question:
        st.warning("Please enter a question.")


with main_tab2:
    st.header("Index Your Lectures")
    
    st.markdown("""
    ### Instructions
    1. Place your PowerPoint files (`.pptx`, `.ppt`) in the `lectures/` folder
    2. Click the **Index Documents** button below
    3. Wait for the indexing to complete
    
    This will:
    - Extract text from all slides
    - Create text chunks for better retrieval
    - Generate embeddings using SentenceTransformer
    - Store in ChromaDB vector database
    """)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        index_button = st.button("📑 Index Documents", use_container_width=True, type="primary")
    
    if index_button:
        with st.spinner("Indexing documents... This may take a few minutes."):
            try:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("Loading PowerPoint files...")
                progress_bar.progress(20)
                
                status_text.text("Chunking text...")
                progress_bar.progress(40)
                
                status_text.text("Generating embeddings...")
                progress_bar.progress(60)
                
                index_documents()
                
                progress_bar.progress(100)
                status_text.text("✓ Indexing complete!")
                
                st.success("✓ Documents indexed successfully!")
                st.balloons()
                
                st.info("You can now use the Query tab to ask questions about your lectures.")
                
            except Exception as e:
                st.error(f"Error indexing documents: {str(e)}")
    
    # Show index status
    st.markdown("---")
    st.subheader("📊 Index Status")
    
    if check_index_exists():
        st.success("✓ Index exists and is ready to query")
        try:
            from chromadb import PersistentClient
            client = PersistentClient(path="vector_db")
            collection = client.get_collection(name="lecture_slides")
            count = collection.count()
            st.info(f"Indexed chunks: **{count}**")
        except:
            st.warning("Could not retrieve index information")
    else:
        st.error("✗ No index found. Please index documents first.")


with main_tab3:
    st.header("Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📂 Project Structure")
        st.code("""
.
├── main.py              # CLI interface
├── app.py               # Streamlit UI (this)
├── rag_engine.py        # RAG logic
├── requirements.txt     # Dependencies
├── README.md
├── lectures/            # PowerPoint files
└── vector_db/           # ChromaDB storage
        """, language="text")
    
    with col2:
        st.subheader("🔧 Features")
        st.markdown("""
        - **PowerPoint Processing**: Extract text from slides
        - **Smart Chunking**: Overlapping text segments
        - **Semantic Search**: Use embeddings for better retrieval
        - **Vector Database**: ChromaDB for fast similarity search
        - **Multiple Interfaces**:
          - CLI (`main.py`)
          - Web UI (Streamlit, this app)
        """)
    
    st.markdown("---")
    
    st.subheader("📚 How It Works")
    
    steps = [
        ("1️⃣ Load", "PowerPoint files are loaded from `lectures/` folder"),
        ("2️⃣ Extract", "Text is extracted from all slides"),
        ("3️⃣ Chunk", "Text is split into overlapping chunks"),
        ("4️⃣ Embed", "Each chunk is converted to embeddings"),
        ("5️⃣ Store", "Embeddings are stored in ChromaDB"),
        ("6️⃣ Query", "Questions are matched against stored embeddings"),
    ]
    
    for step, description in steps:
        st.markdown(f"**{step}**: {description}")
    
    st.markdown("---")
    
    st.subheader("⚙️ Configuration")
    st.markdown(f"""
    - **Model**: `all-MiniLM-L6-v2`
    - **Vector DB**: ChromaDB (persistent)
    - **Similarity Metric**: Cosine
    - **Default Chunk Size**: 500 characters
    - **Default Overlap**: 50 characters
    - **Top-K Results**: 5 (configurable in sidebar)
    """)
