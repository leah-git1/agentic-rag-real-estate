import os
import json
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from llama_index.core import StorageContext, load_index_from_storage, Settings, PromptTemplate
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.openai import OpenAI

from llama_index.core.query_engine import CustomQueryEngine, RouterQueryEngine
from llama_index.core.selectors import LLMSingleSelector
from llama_index.core.tools import QueryEngineTool


class JSONSearchQuery(BaseModel):
    category: str = Field(description="Must be exactly one of: 'decisions', 'rules', 'warnings', or 'all'")
    search_term: str = Field(description="A specific keyword to search for, or empty string to get everything")


class StructuredJSONQueryEngine(CustomQueryEngine):
    llm: OpenAI = Field(description="The LLM to use")
    json_path: str = Field(description="Path to the JSON data file")

    def custom_query(self, query_str: str):
        print(f"\n[Structured Engine] Active! Processing: '{query_str}'")
        
        query_prompt = PromptTemplate("Extract database search parameters from the user question: {user_query}")
        
        search_params = self.llm.structured_predict(
            JSONSearchQuery, 
            query_prompt,
            user_query=query_str
        )
        print(f"  -> Generated Query Plan: Search in '{search_params.category}' for keyword: '{search_params.search_term}'")
        
        with open(self.json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        results = []
        target_categories = ["decisions", "rules", "warnings"] if search_params.category == "all" else [search_params.category]
        
        for cat in target_categories:
            if cat in data:
                for item in data[cat]:
                    if search_params.search_term.lower() in str(item).lower():
                        results.append(item)
                        
        print(f"  -> Found {len(results)} exact matches in the JSON file.")
        
        results_text = json.dumps(results[:15], ensure_ascii=False, indent=2)
        

        prompt = (
            f"You are a precise assistant. Answer the user's question based ONLY on the following structured data.\n"
            f"Structured Data:\n{results_text}\n\n"
            f"User Question: {query_str}\n"
            f"Answer:"
        )
        final_answer = self.llm.complete(prompt)
        return str(final_answer)


def setup_router():
    print("--- Setting up RAG Router ---")
    

    Settings.embed_model = CohereEmbedding(
        cohere_api_key=os.getenv("COHERE_API_KEY"),
        model_name="embed-english-v3.0",
        input_type="search_query"
    )
    shared_llm = OpenAI(model="gpt-4o-mini")
    Settings.llm = shared_llm


    print("Loading Vector Engine...")
    storage_context = StorageContext.from_defaults(persist_dir="./storage")
    vector_index = load_index_from_storage(storage_context)
    vector_query_engine = vector_index.as_query_engine(similarity_top_k=3)

    print("Loading Structured JSON Engine...")
    json_query_engine = StructuredJSONQueryEngine(llm=shared_llm, json_path="extracted_data.json")

    vector_tool = QueryEngineTool.from_defaults(
        query_engine=vector_query_engine,
        description="Useful for general questions about the system architecture, setup instructions, and code logic.",
    )
    
    json_tool = QueryEngineTool.from_defaults(
        query_engine=json_query_engine,
        description="Useful ONLY when the user asks for a specific list of DECISIONS, development RULES, or WARNINGS.",
    )

    print("Creating Router...\n")
    router_engine = RouterQueryEngine(
        selector=LLMSingleSelector.from_defaults(),
        query_engine_tools=[vector_tool, json_tool],
        verbose=True 
    )
    
    return router_engine

if __name__ == "__main__":
    load_dotenv()
    router = setup_router()
    
    print("\n" + "="*50)
    print("TEST 1: Vector Search Question")
    print("="*50)
    q1 = "What tools or AI agents were used in this project?"
    print(f"User: {q1}\n")
    response1 = router.query(q1)
    print(f"\nFinal Answer:\n{response1}")
    
    print("\n" + "="*50)
    print("TEST 2: Structured Data Question")
    print("="*50)
    q2 = "Please give me a list of warnings or sensitive areas in the system."
    print(f"User: {q2}\n")
    response2 = router.query(q2)
    print(f"\nFinal Answer:\n{response2}")