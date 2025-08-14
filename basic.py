from langchain_core.prompts import ChatPromptTemplate

# typing
from pydantic import BaseModel, Field
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables.base import RunnableSequence

class DEFAULT_PROCESS_DESCRIPTION(BaseModel):
    """basic structure for documenting a process, its steps, and its prerequisites"""
    process: str = Field(description="name of the process we are trying to complete")    
    description_of_steps: list[str] = Field(description="ordered list of steps to complete process")    
    list_of_prerequisites: list[str] = Field(description="list of prerequisite steps that must be completed before this process can be completed")
    comments: str = Field(description="requests for additional information")

DEFAULT_PROMPT_TEMPLATE = ChatPromptTemplate([
    ("system", "You are tasked with extracting the steps to complete a process described in the given document(s). You should first give a summarize the document and then list out steps to complete the task and any other tasks that must be completed before this one. Output your response according to your given structure"),
    ("human", "look through the document(s) and tell me about the following process {process}"),
    ("human", "Documents: {documents}")
])

class Extractor():
    def __init__(self,  model: BaseChatModel, structure: BaseModel | None = None, prompt_template: ChatPromptTemplate | None = None):
        self.model: BaseChatModel
        self.model = model

        self.structure: BaseModel
        if structure: 
            self.structure = structure
        else: 
            self.structure = DEFAULT_PROCESS_DESCRIPTION
        
        self.prompt_template: ChatPromptTemplate
        if prompt_template:
            self.prompt_template = prompt_template
        else: 
            self.prompt_template = DEFAULT_PROMPT_TEMPLATE
        

    def get_chain(self) -> RunnableSequence:
        return self.prompt_template | self.model.with_structured_output(self.structure)
    
