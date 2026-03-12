import os
import json
from dotenv import load_dotenv
from typing import List
from pydantic import BaseModel, Field

from llama_index.core import SimpleDirectoryReader, Settings
from llama_index.core import PromptTemplate 
from llama_index.llms.openai import OpenAI


class SourceInfo(BaseModel):
    tool: str = Field(description="The AI tool used (e.g., cursor, amazon_q, chatgpt), if unknown put 'general'")
    file_name: str = Field(description="The name of the file where the info was found")

class DecisionItem(BaseModel):
    id: str = Field(description="A unique ID, e.g., dec-001")
    title: str = Field(description="Short title of the decision")
    summary: str = Field(description="What was decided and why")
    tags: List[str] = Field(description="Tags like 'db', 'architecture', 'api'")
    source: SourceInfo

class RuleItem(BaseModel):
    id: str = Field(description="A unique ID, e.g., rule-001")
    rule: str = Field(description="The actual rule or guideline")
    scope: str = Field(description="Where this rule applies (e.g., 'ui', 'backend', 'auth')")
    source: SourceInfo

class WarningItem(BaseModel):
    id: str = Field(description="A unique ID, e.g., warn-001")
    area: str = Field(description="The area of the system this warning relates to")
    message: str = Field(description="The warning message")
    severity: str = Field(description="Severity: 'low', 'medium', or 'high'")
    source: SourceInfo

class ExtractedData(BaseModel):
    decisions: List[DecisionItem] = Field(default_factory=list)
    rules: List[RuleItem] = Field(default_factory=list)
    warnings: List[WarningItem] = Field(default_factory=list)



def extract_structured_data(docs_folder: str, output_json: str):
    print("--- Starting Part 3: Structured Data Extraction ---")
    
    llm = OpenAI(model="gpt-4o-mini", temperature=0.1)
    
    print(f"Loading documents from {docs_folder}...")
    documents = SimpleDirectoryReader(docs_folder, recursive=True).load_data()
    print(f"Loaded {len(documents)} document chunks.")
    
    master_data = ExtractedData(decisions=[], rules=[], warnings=[])
    
    extraction_prompt = PromptTemplate(
        "Please read the following text from a software project documentation.\n"
        "Extract any technical DECISIONS, development RULES, or WARNINGS you can find.\n"
        "If none are found, return empty lists. Do not invent information.\n\n"
        "File metadata: {metadata}\n"
        "Text to analyze:\n"
        "-----------------\n"
        "{text}\n"
        "-----------------\n"
    )
    
    print("Extracting data using LLM... This may take a minute.")
    
    for idx, doc in enumerate(documents):
        if len(doc.text) < 150:
            continue
            
        try:
            result: ExtractedData = llm.structured_predict(
                ExtractedData, 
                extraction_prompt, 
                metadata=str(doc.metadata), 
                text=doc.text
            )
            
            master_data.decisions.extend(result.decisions)
            master_data.rules.extend(result.rules)
            master_data.warnings.extend(result.warnings)
            
            print(f"Processed chunk {idx+1}/{len(documents)} - Found: {len(result.decisions)} decisions, {len(result.rules)} rules, {len(result.warnings)} warnings.")
            
        except Exception as e:
            print(f"Skipping chunk {idx+1} due to error: {e}")

    print(f"\nExtraction complete! Total extracted:")
    print(f"Decisions: {len(master_data.decisions)}")
    print(f"Rules: {len(master_data.rules)}")
    print(f"Warnings: {len(master_data.warnings)}")
    
    json_data = master_data.model_dump()
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
        
    print(f"Success! Data saved to {output_json}.")

if __name__ == "__main__":
    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("Please set OPENAI_API_KEY in your .env file")
        
    DOCS_FOLDER = "./docs"
    OUTPUT_FILE = "extracted_data.json"
    
    extract_structured_data(DOCS_FOLDER, OUTPUT_FILE)