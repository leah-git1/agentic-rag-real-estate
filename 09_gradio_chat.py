import os
import gradio as gr
from dotenv import load_dotenv
from llama_index.core import StorageContext, load_index_from_storage, Settings
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.core.postprocessor import SimilarityPostprocessor
from llama_index.llms.openai import OpenAI
from llama_index.core.response_synthesizers import get_response_synthesizer
from llama_index.core.query_engine import RetrieverQueryEngine

load_dotenv()
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
STORAGE_FOLDER = "./storage"

if not COHERE_API_KEY or not OPENAI_API_KEY:
    raise ValueError("Missing API Keys! Please check your .env file.")

def initialize_rag_engine():
    print("Initializing AI Brain (Embeddings, LLM, Vector Store)...")
    
    Settings.embed_model = CohereEmbedding(
        cohere_api_key=COHERE_API_KEY, 
        model_name="embed-english-v3.0", 
        input_type="search_query"
    )
    Settings.llm = OpenAI(model="gpt-4o-mini", api_key=OPENAI_API_KEY)
    
    storage_context = StorageContext.from_defaults(persist_dir=STORAGE_FOLDER)
    index = load_index_from_storage(storage_context)
    
    retriever = index.as_retriever(similarity_top_k=5)
    node_postprocessor = SimilarityPostprocessor(similarity_cutoff=0.25)
    synth = get_response_synthesizer(response_mode="compact")
    
    engine = RetrieverQueryEngine(
        retriever=retriever,
        node_postprocessors=[node_postprocessor],
        response_synthesizer=synth
    )
    print("AI Brain is ready!")
    return engine

rag_engine = initialize_rag_engine()

def chat_with_data(message, history):
    try:
        response = rag_engine.query(message)
        return str(response)
    except Exception as e:
        return f"Oops! Something went wrong: {str(e)}"

demo = gr.ChatInterface(
    fn=chat_with_data,
    title="🏢 Real Estate AI Assistant (Agentic-RAG)",
    description="Ask me anything about the project's documentation, API routes, or the AI tools used!",
    examples=[
        "What tools or AI agents were used in this project?",
        "Explain the main API endpoints.",
        "How is the database structured?"
    ]
)

if __name__ == "__main__":
    print("\nStarting the Gradio Server... Click the local link below to open the chat!")
    demo.launch(inbrowser=True)