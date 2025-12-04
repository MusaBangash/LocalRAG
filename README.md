# Local RAG - Lecture Knowledge Base

A local Retrieval-Augmented Generation (RAG) system that indexes PowerPoint lecture slides and enables intelligent querying using embeddings and ChromaDB.

## 📋 Features

- **PowerPoint Processing**: Automatically extract text from `.ppt` and `.pptx` files
- **Text Chunking**: Intelligent text segmentation with configurable chunk size and overlap
- **Semantic Search**: Uses sentence transformers for accurate embedding-based retrieval
- **Vector Storage**: Persistent storage with ChromaDB using cosine similarity
- **Multiple Query Modes**:
  - Single query via command line
  - Interactive Q&A mode
  - Batch indexing of documents

## 🚀 Quick Start

### Prerequisites

Install dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Setup

1. Place your PowerPoint lecture files in the `lectures/` directory
2. Index the documents:

```bash
python main.py index
```

3. Start querying!

## 📖 Usage

### Index Documents

Process all PowerPoint files in the `lectures/` folder and create embeddings:

```bash
python main.py index
```

This will:
- Load all `.ppt` and `.pptx` files
- Extract text from slides
- Create text chunks
- Generate embeddings using `all-MiniLM-L6-v2` model
- Store in ChromaDB vector database

### Single Query

Ask a one-off question:

```bash
python main.py query "What is Flask framework?"
python main.py query "Explain file handling in Python"
```

### Interactive Mode

Start an interactive Q&A session:

```bash
python main.py interactive
```

Type questions and get responses. Press `Ctrl+C` or type `quit`/`exit` to exit.

### Help

Display usage information:

```bash
python main.py
```

## 🏗️ Project Structure

```
.
├── main.py                 # Main application file
├── requirements.txt        # Project dependencies
├── lectures/              # Directory for PowerPoint files
├── vector_db/            # ChromaDB persistent storage
│   ├── chroma.sqlite3
│   └── [collection data]
└── README.md             # This file
```

## 🔧 How It Works

### 1. Document Loading
Extracts text from PowerPoint presentations by iterating through slides and shapes.

### 2. Text Chunking
Splits documents into overlapping chunks (default: 500 chars with 50 char overlap) to fit within embedding model limits.

### 3. Indexing
Processes all lectures:
- Loads PowerPoint files from `lectures/` directory
- Generates embeddings using SentenceTransformer
- Stores in ChromaDB with cosine similarity metric

### 4. Querying
Retrieves relevant content:
- Encodes the question
- Searches vector database for similar chunks
- Returns top-k results with similarity scores

### 5. Interactive Mode
Provides a conversational interface for continuous querying.

## ⚙️ Configuration

### Chunk Parameters
Edit chunk size and overlap in `main.py`:

```python
def chunk_text(text, chunk_size=500, overlap=50):
```

### Embedding Model
Change the model in `main.py`:

```python
model = SentenceTransformer("all-MiniLM-L6-v2")
```

## 🗄️ Dependencies

- **pptx**: PowerPoint file parsing
- **langchain-core**: Document handling
- **sentence-transformers**: Embedding generation
- **chromadb**: Vector database storage

See `requirements.txt` for complete list.

## 📊 Output Examples

### Query Results
Each result shows:
- Similarity score (0-100%)
- Document source ID
- Relevant text chunk

## 🐛 Troubleshooting

**"Collection not found" error**
- Run `python main.py index` first

**Slow indexing**
- Normal for first run; subsequent queries are cached

**Memory issues with large presentations**
- Reduce chunk size or process presentations separately

## 📝 License

[Add your license here]

## 🤝 Contributing

[Add contribution guidelines here]
