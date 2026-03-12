import os
from llama_index.core import SimpleDirectoryReader
from llama_index.core.schema import Document

def load_agentic_documents_llama(docs_dir: str):
    print(f"Starting to load documents from: {docs_dir} using LlamaIndex...\n")
    
    reader = SimpleDirectoryReader(
        input_dir=docs_dir,
        required_exts=[".md"],
        recursive=True
    )
    
    documents = reader.load_data()
    
    for doc in documents:
        source_path = doc.metadata.get("file_path", "")
        
        if source_path:
            path_parts = os.path.normpath(source_path).split(os.sep)
            
            tool_name = "unknown"
            if len(path_parts) >= 2:
                tool_name = path_parts[-2]
                
            doc.metadata["agent_tool"] = tool_name
            
            doc.excluded_embed_metadata_keys = ["file_path", "file_name", "file_size", "creation_date", "last_modified_date", "agent_tool"]
            doc.excluded_llm_metadata_keys = ["file_size", "creation_date", "last_modified_date"]

    print(f"\nSuccessfully loaded {len(documents)} documents using LlamaIndex.")
    return documents

if __name__ == "__main__":
    DOCS_FOLDER = "./docs"
    
    try:
        loaded_docs = load_agentic_documents_llama(DOCS_FOLDER)
        
        if loaded_docs:
            first_doc = loaded_docs[0]
            print("\n--- Example: First Document Metadata ---")
            print(first_doc.metadata)
            
            print(f"\n--- Example: First Document Content (preview, {len(first_doc.text)} chars) ---")
            print(first_doc.text[:150] + "...")
            
    except Exception as e:
        print(f"Error loading documents: {e}")