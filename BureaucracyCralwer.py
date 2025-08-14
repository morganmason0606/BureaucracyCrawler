from typing import Self, Optional, List
from pydantic import BaseModel

import langchain
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.runnables.base import Runnable
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents.base import Document

import asyncio
import json

class BureaucracyCrawler:
    def __init__(
        self,
        structure: BaseModel,
        model: BaseChatModel,
        extraction_prompt: ChatPromptTemplate | None = None,
    ):
        self.structure: BaseModel = structure
        self.model: BaseChatModel = model

        self.extraction_prompt: ChatPromptTemplate
        if extraction_prompt:
            self.extraction_prompt = extraction_prompt
        else:
            self.extraction_prompt = extraction_prompt = (
                ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            "You are an expert in policy analysis. Your task is to identify and extract prerequisite relationships described in the provided policy documents.",
                        ),
                        (
                            "human",
                            "Extract all prerequisite relations from the following text:\n\n{text}\n\nReturn the information as a list of PrerequisiteRelation objects.",
                        ),
                    ]
                )
            )

    def process_documents(self, documents: list[Document]) -> List[BaseModel]:

        structured_llm = self.model.with_structured_output(schema=self.structure)
        extraction_chain = self.extraction_prompt | structured_llm
        data = asyncio.run(self._make_requests(extraction_chain, documents))
        return data
    
    async def _make_requests(self, extraction_chain:Runnable, documents: list[Document]) -> list[BaseModel]: 
        tasks = [
            extraction_chain.ainvoke({"text": doc.page_content})
            for doc in documents
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True) # return_exceptions=True to catch errors per task

        prerequisite_data = []  

        for i, extracted_info_or_exception in enumerate(results):
            if isinstance(extracted_info_or_exception, Exception):
                # doc = documents[i] # Get the original document for context
                print(f"Error extracting from document chunk (index {i}): {extracted_info_or_exception}")
            else:
                # The LLM might return a single object or a list depending on its understanding and your prompt
                if isinstance(extracted_info_or_exception, list):
                    prerequisite_data.extend(extracted_info_or_exception)
                else:
                    prerequisite_data.append(extracted_info_or_exception)
                    
        return prerequisite_data

    @classmethod
    def write_to_json(cls, prereq_data: list[BaseModel], name:str = "out"):
        res = json.dumps([d.__dict__ for d in prereq_data])
        with open(name+".json", "w") as f:
            f.write(res)
