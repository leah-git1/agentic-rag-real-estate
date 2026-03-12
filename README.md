# 🏢 Real Estate AI Assistant (Agentic-RAG)

## 📌 Project Overview

This project is an advanced **Agentic-RAG (Retrieval-Augmented Generation)** system designed to intelligently answer technical queries about software project documentation. Unlike traditional semantic search systems, this assistant leverages an **Event-Driven Workflow** and a **Smart Router** to autonomously determine the optimal information retrieval strategy.

---

## 🧠 Core Features

### 1. Event-Driven Architecture
- Validates user inputs before processing
- Reduces API costs by preventing unnecessary calls
- Minimizes hallucinations through input validation
- Implements multi-step workflow with error handling

### 2. Dual Query Engine System

#### Vector Search Engine
- Semantic search using Cohere embeddings
- Stored in Pinecone vector database
- Ideal for general architecture and logic questions
- Similarity-based retrieval with configurable thresholds

#### Structured JSON Engine
- Extracts specific entities (Decisions, Rules, Warnings)
- Converts raw Markdown documentation to structured JSON
- Uses Pydantic for schema validation
- Optimized for precise list-based queries

### 3. Intelligent Router
- Automatically selects the appropriate query engine
- LLM-powered routing decisions
- Optimizes response quality and speed

### 4. Interactive Web Interface
- Built with Gradio for ease of use
- Real-time chat interface
- Example queries for quick testing
- Workflow visualization diagram

---

## 🛠️ Technology Stack

- **LLM**: OpenAI GPT-4o-mini
- **Embeddings**: Cohere embed-english-v3.0
- **Vector Database**: Pinecone
- **Framework**: LlamaIndex
- **UI**: Gradio
- **Data Validation**: Pydantic
- **Language**: Python 3.8+

---

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- API keys for OpenAI, Cohere, and Pinecone

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd Agentic-RAG-Project
```

### Step 2: Install Dependencies

```bash
pip install llama-index llama-index-llms-openai llama-index-embeddings-cohere llama-index-vector-stores-pinecone python-dotenv gradio pydantic pinecone-client llama-index-utils-workflow pyvis networkx
```

### Step 3: Configure Environment Variables

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
COHERE_API_KEY=your_cohere_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
```

### Step 4: Prepare Data (First Time Only)

If you are running this for the first time, you need to upload the vectors to Pinecone and generate the structured JSON:

1. Upload documents to Pinecone (Vector Search):
```bash
python 05_pinecone_store.py
```
Extract structured rules/decisions (JSON Engine):
```bash
python 11_data_extraction.py
```

### Step 5: Run the Application

```bash
python 13_final_app.py
```

The Gradio interface will automatically open in your browser.

---

## 📁 Project Structure

```
Agentic-RAG-Project/
├── docs/                          # Documentation files (Markdown)
│   ├── amazon_q/
│   ├── chatgpt/
│   └── cursor/
├── storage/                       # Vector database storage
├── workflow/                      # Workflow diagrams
├── 01_data_loading.py            # Document loading with metadata
├── 02_chunking.py                # Text chunking logic
├── 03_04_embedding_and_vectorstore.py  # Local vector storage
├── 05_pinecone_store.py          # Pinecone cloud storage
├── 06_retriever.py               # Retrieval logic
├── 07_postprocessing.py          # Result filtering
├── 08_synthesizer.py             # Response generation
├── 09_gradio_chat.py             # Basic Gradio interface
├── 10_event_driven_rag.py        # Event-driven workflow
├── 11_data_extraction.py         # Structured data extraction
├── 12_router_engine.py           # Router implementation
├── 13_final_app.py               # Complete application
├── extracted_data.json           # Structured data output
├── .env                          # Environment variables
└── README.md                     # This file
```

---

## 🗣️ Example Queries

### Vector Search (Semantic RAG)

These queries are routed to the vector search engine for semantic understanding:

- "What tools or AI agents were used in this project?"
- "What is the general purpose of this real estate backend project?"
- "How should I configure the database connection?"
- "Explain the authentication flow in the system."
- "What are the main API endpoints?"

### Structured JSON (Data Extraction)

These queries are routed to the structured JSON engine for precise list retrieval:

- "Please give me a list of warnings or sensitive areas in the system."
- "Can you provide a general list of the technical decisions made in this project?"
- "Are there any warnings regarding authentication or passwords?"
- "Please list some of the general development rules for this project."
- "Show me all the architectural decisions."

---

## 🔄 Workflow Architecture

```
User Query
    ↓
[Input Validation]
    ↓
[Smart Router] → Decides between:
    ↓                    ↓
[Vector Search]    [JSON Search]
    ↓                    ↓
[Similarity Filter]  [Keyword Match]
    ↓                    ↓
    └──────→ [LLM Synthesizer] ←──────┘
                 ↓
            [Final Response]
```

---

## 🎯 Key Components

### Data Loading (01_data_loading.py)
- Loads Markdown files from documentation folders
- Adds metadata (agent_tool, file_name, etc.)
- Supports recursive directory traversal

### Chunking (02_chunking.py)
- Splits documents into manageable chunks
- Configurable chunk size (512 tokens)
- Overlap for context preservation (50 tokens)

### Embeddings (03_04_embedding_and_vectorstore.py)
- Generates embeddings using Cohere
- Stores vectors locally or in Pinecone
- Optimized for search queries

### Event-Driven Workflow (10_event_driven_rag.py)
- Validates queries before processing
- Filters low-confidence results
- Prevents hallucinations
- Reduces unnecessary API calls

### Router Engine (12_router_engine.py)
- LLM-based query classification
- Automatic engine selection
- Verbose logging for debugging

---

## 📊 Performance Considerations

- **Similarity Threshold**: 0.25 (adjustable in code)
- **Top-K Results**: 3-5 chunks per query
- **Response Mode**: Compact (optimized for token efficiency)
- **Timeout**: 60 seconds for workflow execution

---

## 🔧 Customization

### Adjusting Similarity Threshold

In `13_final_app.py`, modify:
```python
node_postprocessor = SimilarityPostprocessor(similarity_cutoff=0.25)
```

### Changing LLM Model

```python
Settings.llm = OpenAI(model="gpt-4", api_key=openai_api_key)
```

### Updating Embedding Model

```python
Settings.embed_model = CohereEmbedding(
    model_name="embed-english-v3.0",
    input_type="search_query"
)
```

---

## 🐛 Troubleshooting

### Issue: "Missing API Keys"
- Ensure `.env` file exists in the root directory
- Verify all three API keys are set correctly

### Issue: "No results found"
- Lower the similarity threshold in the code
- Check your Pinecone dashboard to ensure the vectors were uploaded successfully
- Verify that `extracted_data.json` exists in your local directory

### Issue: "Pinecone connection error"
- Verify Pinecone API key
- Ensure index name matches (default: "agentic-rag")
- Check Pinecone dashboard for index status

---

## 📝 Notes

- The system requires pre-built vector storage and structured data
- If documentation changes, re-run `11_data_extraction.py`
- Workflow diagram is auto-generated as `workflow_diagram.html`
- All API calls are logged for debugging purposes

---

## 🤝 Contributing

Contributions are welcome! Please ensure:
- Code follows existing style conventions
- All functions include docstrings
- Tests pass before submitting PRs

---

## 📄 License

This project is provided as-is for educational purposes.

---

## 🙏 Acknowledgments

- **LlamaIndex** for the RAG framework
- **OpenAI** for GPT models
- **Cohere** for embedding models
- **Pinecone** for vector database
- **Gradio** for the UI framework
