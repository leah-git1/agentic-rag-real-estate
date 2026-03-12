import os
from importlib import import_module
from dotenv import load_dotenv

from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.core import Settings, VectorStoreIndex

data_loading = import_module("01_data_loading")
chunking = import_module("02_chunking")

load_dotenv()

def create_embeddings_with_cohere(nodes, cohere_api_key: str):
    print("\n--- Starting Step 3: Embeddings with Cohere ---")
    
    cohere_embed_model = CohereEmbedding(
        cohere_api_key=cohere_api_key,
        model_name="embed-english-v3.0",
        input_type="search_document"
    )
    
    Settings.embed_model = cohere_embed_model
    Settings.llm = None
    
    print("Connecting to Cohere API to embed chunks... (This might take a few seconds)")
    
    index = VectorStoreIndex(nodes)
    print("Success! All chunks have been embedded using Cohere.")
    
    persist_dir = "./storage"
    index.storage_context.persist(persist_dir=persist_dir)
    print(f"Index successfully saved locally to the '{persist_dir}' folder.")
    
    return index

if __name__ == "__main__":
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    
    if not COHERE_API_KEY:
        print("ERROR: Could not find COHERE_API_KEY in the .env file!")
    else:
        DOCS_FOLDER = "./docs"
        loaded_docs = data_loading.load_agentic_documents_llama(DOCS_FOLDER)
        
        chunked_nodes = chunking.create_chunks_from_documents(loaded_docs)
        
        vector_index = create_embeddings_with_cohere(chunked_nodes, COHERE_API_KEY)