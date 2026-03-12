import os
from dotenv import load_dotenv
from llama_index.core import StorageContext, load_index_from_storage, Settings
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.core.postprocessor import SimilarityPostprocessor

from llama_index.llms.openai import OpenAI
from llama_index.core.response_synthesizers import get_response_synthesizer
from llama_index.core.query_engine import RetrieverQueryEngine

def create_rag_pipeline(storage_dir: str, cohere_api_key: str, openai_api_key: str):
    print("\n--- Starting Step 8: Complete RAG Pipeline (Synthesizer) ---")
    
    Settings.embed_model = CohereEmbedding(
        cohere_api_key=cohere_api_key,
        model_name="embed-english-v3.0",
        input_type="search_query"
    )
    
    print("Setting up OpenAI LLM...")
    Settings.llm = OpenAI(model="gpt-4o-mini", api_key=openai_api_key)
    
    print("Loading local Index and configuring Retriever...")
    storage_context = StorageContext.from_defaults(persist_dir=storage_dir)
    index = load_index_from_storage(storage_context)
    retriever = index.as_retriever(similarity_top_k=5)
    
    node_postprocessor = SimilarityPostprocessor(similarity_cutoff=0.40)
    
    print("Configuring Response Synthesizer...")
    
    synth = get_response_synthesizer(response_mode="compact")
    
    query_engine = RetrieverQueryEngine(
        retriever=retriever,
        node_postprocessors=[node_postprocessor],
        response_synthesizer=synth
    )
    
    print("Success! RAG Engine is ready to answer questions.\n")
    return query_engine

if __name__ == "__main__":
    load_dotenv()
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    STORAGE_FOLDER = "./storage"
    
    if not COHERE_API_KEY or not OPENAI_API_KEY:
        print("ERROR: Please make sure both COHERE_API_KEY and OPENAI_API_KEY are in your .env file!")
    else:
        rag_engine = create_rag_pipeline(STORAGE_FOLDER, COHERE_API_KEY, OPENAI_API_KEY)
        
        test_question = "What tools or AI agents were used in this project? Please answer in a short bulleted list."
        print(f"User: {test_question}\n")
        
        print("Thinking... (Searching vectors -> Filtering -> Sending to LLM)\n")
        
        response = rag_engine.query(test_question)
        
        print("--- AI Response ---")
        print(response)