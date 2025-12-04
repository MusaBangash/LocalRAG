# UI Setup & Usage Guide

## 🚀 Quick Start

### Option 1: Using the Batch Script (Easiest)
Double-click `run_ui.bat` to launch the Streamlit UI automatically.

### Option 2: Using Command Line
```bash
streamlit run app.py
```

The UI will open in your default browser at `http://localhost:8501`

---

## 📋 Installation

If you haven't already, install Streamlit:

```bash
pip install streamlit==1.41.1
```

Or install all dependencies:

```bash
pip install -r requirements.txt
```

---

## 🎯 Features

### 1. **Query Tab** 🔍
- Ask questions about your lectures
- Get results ranked by similarity
- View detailed content from relevant sections
- Configurable number of results (1-10)

### 2. **Index Tab** 📑
- Index all PowerPoint files in `lectures/` folder
- Visual progress indicator
- View indexing statistics
- Check index status

### 3. **Info Tab** ℹ️
- Project structure overview
- How the system works (step-by-step)
- Configuration details
- Feature list

---

## ⚙️ Configuration (in Sidebar)

### Query Settings
- **Number of results**: How many document chunks to retrieve (default: 5)

### Indexing Settings
- **Chunk size**: Characters per chunk (default: 500)
- **Chunk overlap**: Character overlap between chunks (default: 50)

---

## 📖 Usage Workflow

### First Time Setup

1. **Place lectures in `lectures/` folder**
   - Supported formats: `.pptx`, `.ppt`

2. **Index documents**
   - Go to **Index** tab
   - Click **Index Documents** button
   - Wait for completion (progress bar will show)

3. **Query your lectures**
   - Go to **Query** tab
   - Enter your question
   - Click **Search** or press Enter
   - View results with similarity scores

### Asking Questions

Examples of questions you can ask:
- "What is Flask framework?"
- "Explain file handling in Python"
- "How do decorators work?"
- "What is a REST API?"

Each result shows:
- **Similarity Score**: How relevant the content is (0-100%)
- **Source ID**: Which slide chunk it came from
- **Content**: The relevant text excerpt
- **Summary**: Top 3 most relevant results combined

---

## 📂 File Structure

```
LocalRag/
├── main.py           # CLI interface (command-line)
├── app.py            # Streamlit UI (web interface) ← You are here
├── rag_engine.py     # Core RAG logic
├── requirements.txt  # Dependencies
├── README.md         # Main documentation
├── UI_GUIDE.md       # This file
├── run_ui.bat        # Windows batch launcher
├── lectures/         # Your PowerPoint files
└── vector_db/        # ChromaDB storage (auto-created)
```

---

## 🔄 Interfaces

You can use Local RAG in three ways:

### 1. **Web UI (Streamlit)** - Recommended for most users
```bash
streamlit run app.py
```
- User-friendly graphical interface
- Visual feedback and progress indicators
- Easy configuration in sidebar
- Best for casual queries

### 2. **Command Line (CLI)**
```bash
python main.py index              # Index documents
python main.py query "question"   # Single query
python main.py interactive        # Interactive mode
```
- Better for automation/scripting
- No overhead of UI rendering
- Good for batch operations

### 3. **Python Module**
```python
from rag_engine import index_documents, query_documents

index_documents()
results = query_documents("Your question here")
for result in results:
    print(result['content'], result['similarity'])
```
- For integration into other Python projects
- Programmatic access to RAG functions

---

## 🐛 Troubleshooting

### "No indexed documents found"
**Solution**: Go to the **Index** tab and click **Index Documents** button first.

### Streamlit doesn't start
**Solution**: 
- Check if Streamlit is installed: `pip install streamlit`
- Try running directly: `streamlit run app.py`

### Slow indexing
**Solution**: This is normal for first run. Subsequent queries are cached.

### Memory issues
**Solution**: 
- Reduce chunk size in sidebar settings
- Process presentations separately
- Close other applications

### No results found
**Solution**: 
- Make sure you've indexed the documents
- Try a different question with simpler keywords
- Check that lectures folder contains PowerPoint files

---

## 💡 Tips & Tricks

### Getting Better Results

1. **Use specific keywords**
   - ❌ "Tell me about the thing"
   - ✅ "What is Flask framework?"

2. **Ask complete questions**
   - ❌ "Flask?"
   - ✅ "How does Flask handle routing?"

3. **Try different phrasings**
   - If one question returns no results, try rewording it

4. **Adjust top-k results**
   - More results = more comprehensive but might include less relevant items
   - Fewer results = focused but might miss relevant content

### Performance Tips

- **First query takes longer** (model loading), subsequent queries are fast
- **Indexing only needed once** after adding new lectures
- **Vector DB is persistent** - your index is saved in `vector_db/` folder

---

## 🔧 Advanced Configuration

### Change Embedding Model
Edit `rag_engine.py` and look for:
```python
model = SentenceTransformer("all-MiniLM-L6-v2")
```

Available models:
- `all-MiniLM-L6-v2` (current) - Fast, good quality
- `all-mpnet-base-v2` - Slower, better quality
- `sentence-t5-base` - Even better but slower

### Adjust Chunking Strategy
The defaults work well for most cases:
- **Chunk size 500**: Good balance between context and overlap
- **Overlap 50**: Prevents losing context at boundaries

Smaller chunks = faster queries but less context
Larger chunks = more context but slower queries

---

## 📊 System Requirements

- **RAM**: 2GB minimum (4GB recommended)
- **Disk**: 500MB free (for vector database)
- **Python**: 3.8+
- **GPU**: Optional (will use CPU if not available)

---

## 🎓 How It Works Behind the Scenes

### Indexing Process
1. Load PowerPoint files
2. Extract text from all slides
3. Split into chunks (overlap prevents missed content)
4. Generate embeddings (convert text to vectors)
5. Store in ChromaDB (fast vector search)

### Query Process
1. Convert your question to embeddings
2. Find similar chunks using vector similarity
3. Return ranked results (best matches first)
4. Display with similarity scores

---

## 📞 Need Help?

1. Check the **Info** tab in the app
2. Review the main **README.md**
3. Check the console output for error messages
4. Try the CLI version: `python main.py`

---

## 🚀 Next Steps

- Experiment with different questions
- Adjust chunk size for better results
- Add more lectures to `lectures/` folder
- Re-index when you add new lectures

**Enjoy exploring your lectures!** 📚
