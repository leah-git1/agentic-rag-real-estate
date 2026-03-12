import os
from dotenv import load_dotenv
from llama_index.core import StorageContext, load_index_from_storage, Settings
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.core.llms import MockLLM

def setup_retriever(storage_dir: str, cohere_api_key: str):
    print(f"\n--- Starting Step 6 (Part 2): Setting up the Retriever ---")
    
    Settings.embed_model = CohereEmbedding(
        cohere_api_key=cohere_api_key,
        model_name="embed-english-v3.0",
        input_type="search_query" 
    )
    Settings.llm = MockLLM()
    
    print("Loading Index from local storage...")
    storage_context = StorageContext.from_defaults(persist_dir=storage_dir)
    index = load_index_from_storage(storage_context)
    
    retriever = index.as_retriever(similarity_top_k=3)
    
    print("Success! Retriever is ready.\n")
    return retriever

if __name__ == "__main__":
    load_dotenv()
    
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    STORAGE_FOLDER = "./storage"
    
    if not COHERE_API_KEY:
        print("ERROR: COHERE_API_KEY not found! Make sure it is in your .env file.")
    else:
        my_retriever = setup_retriever(STORAGE_FOLDER, COHERE_API_KEY)
        
        test_question = "What tools or AI agents were used in this project?"
        print(f"Question: '{test_question}'\n")
        
        retrieved_nodes = my_retriever.retrieve(test_question)
        
        print("--- Top 3 Retrieved Chunks ---")
        for i, node in enumerate(retrieved_nodes, 1):
            print(f"\nResult {i} (Score: {node.score:.4f}):")
            print(f"Source Tool: {node.metadata.get('agent_tool', 'Unknown')}")
            print(f"File: {node.metadata.get('file_name', 'Unknown')}")
            print(f"Text Snippet: {node.text[:150]}...")