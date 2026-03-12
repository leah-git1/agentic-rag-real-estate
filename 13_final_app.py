import os
import json
import gradio as gr
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from llama_index.core import StorageContext, load_index_from_storage, Settings, PromptTemplate
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.openai import OpenAI
from llama_index.core.query_engine import CustomQueryEngine, RouterQueryEngine
from llama_index.core.selectors import LLMSingleSelector
from llama_index.core.tools import QueryEngineTool
from llama_index.utils.workflow import draw_all_possible_flows

from pinecone import Pinecone
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.core import VectorStoreIndex

from llama_index.core.workflow import Event, StartEvent, StopEvent, Workflow, step, Context

class JSONSearchQuery(BaseModel):
    category: str = Field(description="Must be exactly one of: 'decisions', 'rules', 'warnings', or 'all'")
    search_term: str = Field(description="A specific keyword to search for, or empty string to get everything")

class StructuredJSONQueryEngine(CustomQueryEngine):
    llm: OpenAI = Field(description="The LLM to use")
    json_path: str = Field(description="Path to the JSON data file")

    def custom_query(self, query_str: str):
        query_prompt = PromptTemplate("Extract database search parameters from the user question: {user_query}")
        search_params = self.llm.structured_predict(JSONSearchQuery, query_prompt, user_query=query_str)
        
        with open(self.json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        results = []
        target_categories = ["decisions", "rules", "warnings"] if search_params.category == "all" else [search_params.category]
        for cat in target_categories:
            if cat in data:
                for item in data[cat]:
                    if search_params.search_term.lower() in str(item).lower():
                        results.append(item)
                        
        results_text = json.dumps(results[:15], ensure_ascii=False, indent=2)
        prompt = (
            f"You are a precise assistant. Answer the user's question based ONLY on the following structured data.\n"
            f"Structured Data:\n{results_text}\n\n"
            f"User Question: {query_str}\n"
            f"Answer:"
        )
        return str(self.llm.complete(prompt))


class QueryValidatedEvent(Event):
    query: str

class AgenticRAGSystem(Workflow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        

        Settings.embed_model = CohereEmbedding(
            cohere_api_key=os.getenv("COHERE_API_KEY"),
            model_name="embed-english-v3.0",
            input_type="search_query"
        )
        self.llm = OpenAI(model="gpt-4o-mini")
        Settings.llm = self.llm

        print("Connecting to Pinecone...")
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        
        pinecone_index = pc.Index("agentic-rag") 
        
        vector_store = PineconeVectorStore(pinecone_index=pinecone_index)

        vector_index = VectorStoreIndex.from_vector_store(vector_store=vector_store)
        vector_engine = vector_index.as_query_engine(similarity_top_k=3)
        print("Pinecone connected successfully!")

        json_engine = StructuredJSONQueryEngine(llm=self.llm, json_path="extracted_data.json")

        vector_tool = QueryEngineTool.from_defaults(
            query_engine=vector_engine,
            description="Useful for general questions about system architecture, code logic, or setup.",
        )
        json_tool = QueryEngineTool.from_defaults(
            query_engine=json_engine,
            description="Useful ONLY when the user asks for a specific list of DECISIONS, RULES, or WARNINGS.",
        )
        self.router = RouterQueryEngine(
            selector=LLMSingleSelector.from_defaults(),
            query_engine_tools=[vector_tool, json_tool],
            verbose=True
        )


    @step
    async def validate_input(self, ctx: Context, ev: StartEvent) -> QueryValidatedEvent | StopEvent:
        user_query = ev.get("query", "").strip()
        if not user_query:
            return StopEvent(result="⚠️ Please enter a question.")
        if len(user_query) < 5:
            return StopEvent(result="⚠️ Your question is too short. Please provide more context.")
        return QueryValidatedEvent(query=user_query)


    @step
    async def route_and_execute(self, ctx: Context, ev: QueryValidatedEvent) -> StopEvent:
        try:

            response = await self.router.aquery(ev.query)
            return StopEvent(result=str(response))
        except Exception as e:
            return StopEvent(result=f"❌ An error occurred: {str(e)}")


load_dotenv()
rag_workflow = AgenticRAGSystem(timeout=60.0)

async def chat_interface(message, history):
    """הפונקציה שנקראת בכל פעם שהמשתמש לוחץ על 'שלח' בצ'אט"""
    response = await rag_workflow.run(query=message)
    return str(response)


demo = gr.ChatInterface(
    fn=chat_interface,
    title="🤖 Agentic-RAG Architect Assistant",
    description="Ask me anything! I use a smart Router to search either Semantic Vectors or Structured JSON.",
    examples=[
        "What tools or AI agents were used in this project?", 
        "Please give me a list of warnings or sensitive areas in the system.", 
        "What are the main technical decisions made?",
        "abc" 
    ]
)

if __name__ == "__main__":
    print("\n🎨 Generating Workflow HTML Diagram...")
    draw_all_possible_flows(rag_workflow, filename="workflow_diagram.html")
    print("✅ workflow_diagram.html created successfully!") 

    print("\n🚀 Starting Final Agentic-RAG App...")
    demo.launch(inbrowser=True)