import os
import asyncio
from dotenv import load_dotenv

from llama_index.core import StorageContext, load_index_from_storage, Settings
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.openai import OpenAI

from llama_index.core.workflow import (
    Event,
    StartEvent,
    StopEvent,
    Workflow,
    step,
    Context,
)
from llama_index.core.schema import NodeWithScore

class QueryValidatedEvent(Event):
    query: str

class NodesRetrievedEvent(Event):
    nodes: list[NodeWithScore]
    query: str

class EventDrivenRAG(Workflow):
    def __init__(self, index, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.index = index
        self.retriever = index.as_retriever(similarity_top_k=5)
        self.llm = OpenAI(model="gpt-4o-mini")

    @step
    @step
    async def validate_input(self, ctx: Context, ev: StartEvent) -> QueryValidatedEvent | StopEvent:
        print("\n[Step 1] Validating Input...")
        user_query = ev.get("query", "").strip()
        
        if not user_query:
            return StopEvent(result="Error: The search query cannot be empty. Please ask a valid question.")
            
        if len(user_query) < 5:
            return StopEvent(result="Error: The query is too short to understand. Please provide more context.")

        print(f" -> Query is valid: '{user_query}'")
        return QueryValidatedEvent(query=user_query)

    @step
    async def retrieve_and_filter(self, ctx: Context, ev: QueryValidatedEvent) -> NodesRetrievedEvent | StopEvent:
        print("[Step 2] Retrieving and Filtering vectors...")
        
        raw_nodes = await self.retriever.aretrieve(ev.query)
        
        if not raw_nodes:
            return StopEvent(result="I'm sorry, I couldn't find any relevant documents in the database.")

        MIN_SCORE_THRESHOLD = 0.25
        filtered_nodes = [node for node in raw_nodes if node.score >= MIN_SCORE_THRESHOLD]
        
        print(f" -> Found {len(raw_nodes)} chunks. {len(filtered_nodes)} passed the confidence filter (>{MIN_SCORE_THRESHOLD}).")

        if not filtered_nodes:
            return StopEvent(result="I found some documents, but their relevance score is too low. Try asking the question differently or providing more context.")

        return NodesRetrievedEvent(nodes=filtered_nodes, query=ev.query)

    @step
    async def synthesize_response(self, ctx: Context, ev: NodesRetrievedEvent) -> StopEvent:
        print("[Step 3] Synthesizing final response with LLM...")
        
        context_str = "\n\n".join([n.node.get_content() for n in ev.nodes])
        
        prompt = (
            f"Context information is below.\n"
            f"---------------------\n"
            f"{context_str}\n"
            f"---------------------\n"
            f"Given the context information and not prior knowledge, "
            f"answer the query.\n"
            f"Query: {ev.query}\n"
            f"Answer: "
        )
        
        response = await self.llm.acomplete(prompt)
        
        print(" -> Response generated successfully!")
        return StopEvent(result=str(response))


async def main():
    load_dotenv()
    Settings.embed_model = CohereEmbedding(
        cohere_api_key=os.getenv("COHERE_API_KEY"),
        model_name="embed-english-v3.0",
        input_type="search_query"
    )
    
    print("Loading Index from storage...")
    storage_context = StorageContext.from_defaults(persist_dir="./storage")
    index = load_index_from_storage(storage_context)
    
    rag_workflow = EventDrivenRAG(index=index, timeout=30.0)

    print("\n\n--- Test 1: Empty Query Validation ---")
    res1 = await rag_workflow.run(query="")
    print(f"Final Output: {res1}")

    print("\n\n--- Test 2: Low Confidence / Unrelated Query ---")
    res2 = await rag_workflow.run(query="How to bake a chocolate cake?")
    print(f"Final Output: {res2}")

    print("\n\n--- Test 3: Valid and Accurate Query ---")
    res3 = await rag_workflow.run(query="What tools or AI agents were used in this project?")
    print(f"Final Output: {res3}")


if __name__ == "__main__":
    asyncio.run(main())