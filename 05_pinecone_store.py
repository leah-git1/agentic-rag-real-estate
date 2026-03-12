import os
from pinecone import Pinecone
from importlib import import_module
from llama_index.core import Settings, VectorStoreIndex, StorageContext
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.vector_stores.pinecone import PineconeVectorStore

data_loading = import_module("01_data_loading")
chunking = import_module("02_chunking")

def upload_to_pinecone(nodes, pinecone_api_key: str, pinecone_index_name: str, cohere_api_key: str):
    print("\n--- Starting Step 5: Uploading Vectors & Metadata to Pinecone ---")
    
    Settings.embed_model = CohereEmbedding(
        cohere_api_key=cohere_api_key,
        model_name="embed-english-v3.0",
        input_type="search_document"
    )
    Settings.llm = None
    
    print("Connecting to Pinecone...")
    pc = Pinecone(api_key=pinecone_api_key)
    
    pinecone_index = pc.Index(pinecone_index_name)
    
    vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    print("Generating embeddings and uploading to Pinecone... (This will take a minute)")
    
    index = VectorStoreIndex(
        nodes, 
        storage_context=storage_context,
        show_progress=True
    )
    
    print("\nSuccess! All chunks and metadata are securely stored in Pinecone.")
    return index

if __name__ == "__main__":
    COHERE_API_KEY = ""
    PINECONE_API_KEY = ""
    PINECONE_INDEX_NAME = "agentic-rag"
    
    if COHERE_API_KEY == "המפתח_של_COHERE" or PINECONE_API_KEY == "המפתח_של_PINECONE":
        print("ERROR: Please insert both your Cohere and Pinecone API keys!")
    else:
        DOCS_FOLDER = "./docs"
        loaded_docs = data_loading.load_agentic_documents_llama(DOCS_FOLDER)
        
        chunked_nodes = chunking.create_chunks_from_documents(loaded_docs)
        
        upload_to_pinecone(chunked_nodes, PINECONE_API_KEY, PINECONE_INDEX_NAME, COHERE_API_KEY)