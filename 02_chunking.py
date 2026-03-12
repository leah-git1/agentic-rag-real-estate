from importlib import import_module
data_loading = import_module("01_data_loading")

from llama_index.core.node_parser import SentenceSplitter

def create_chunks_from_documents(documents):
    print(f"\n--- Starting Step 2: Chunking using LlamaIndex Node Parsers ---")
    
    parser = SentenceSplitter(
        chunk_size=512,
        chunk_overlap=50
    )
    
    nodes = parser.get_nodes_from_documents(documents)
    
    print(f"Success! Cut {len(documents)} large documents into {len(nodes)} smaller chunks (nodes).")
    return nodes

if __name__ == "__main__":
    DOCS_FOLDER = "./docs"
    loaded_docs = data_loading.load_agentic_documents_llama(DOCS_FOLDER)
    
    chunked_nodes = create_chunks_from_documents(loaded_docs)
    
    if chunked_nodes:
        first_chunk = chunked_nodes[0]
        
        print("\n--- Example: First Chunk (Node) Metadata ---")
        print(first_chunk.metadata)
        
        print(f"\n--- Example: First Chunk Text (Length: {len(first_chunk.text)} chars) ---")
        print(first_chunk.text[:300] + "...\n[CHUNK CONTINUES...]")