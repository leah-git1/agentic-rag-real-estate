# 🏢 Real Estate AI Assistant (Agentic-RAG)

## 📌 Project Overview
This project is an advanced **Agentic-RAG (Retrieval-Augmented Generation)** system designed to answer technical queries about a software project's documentation. 
Instead of a simple semantic search, this assistant utilizes an **Event-Driven Workflow** and a **Smart Router** to autonomously decide the best way to retrieve information.

### 🧠 Core Features:
1. **Event-Driven Architecture**: Validates user inputs before processing to save API costs and prevent hallucinations.
2. **Data Extraction (Structured Data)**: Extracts specific entities (Decisions, Rules, Warnings) from raw Markdown files into a structured JSON format using Pydantic.
3. **Agentic Router**: Dynamically routes user queries to either:
   - **Vector Search Engine** (for general logic and architecture questions).
   - **Structured JSON Engine** (for specific lists, rules, or warnings).
4. **Gradio UI**: A user-friendly web interface for chatting with the agent.

---

## 🚀 How to Run the Project

### Prerequisites
1. Clone this repository.
2. Install the required Python packages:
   ```bash
   pip install llama-index llama-index-llms-openai llama-index-embeddings-cohere python-dotenv gradio pydantic
3. Create a .env file in the root directory and add your API keys:
    OPENAI_API_KEY=your_openai_api_key_here
    COHERE_API_KEY=your_cohere_api_key_here

### Execution Steps
To run the final application with the Gradio UI, execute:
python 13_final_app.py

**Note:** The system relies on pre-built Vector Storage (./storage) and Structured Data (extracted_data.json). If the documentation changes, re-run the extraction scripts (11_data_extraction.py).


## 🗣️ Example Questions
Here are some questions the Agent knows how to handle correctly based on its routing logic:

**➡ Routed to Vector Search (Semantic RAG):**
* "What tools or AI agents were used in this project?"
* "What is the general purpose of this real estate backend project?"
* "How should I configure the database connection?"

**➡ Routed to Structured JSON (Data Extraction):**
* "Please give me a list of warnings or sensitive areas in the system."
* "Can you provide a general list of the technical decisions made in this project?"
* "Are there any warnings regarding authentication or passwords?"
* "Please list some of the general development rules for this project."
