from typing import TypedDict,List,Optional
from pydantic import BaseModel


class email(TypedDict): # For extracting the info from each message
    subject:str
    recieved_date:str
    Sender:str
    body:List[dict]
    links:List[str]


    
class Memory(TypedDict):
    last_user_query:str
    last_intent:str 
    last_selected_emails:List[dict] # selected emails and their complete information
    last_filters:List[str] # Used filters in the last query '''

class send_tool_(BaseModel):
    email_info:dict
    email_draft:dict

class State(TypedDict):                                                                                                                                                                                                                                                                                                                                                                                                                    
    query:str
    count:Optional[int]
    task:str
    intent:str
    filters:Optional[str]
    emails:List[email]
    read_answer:str
    answer:str
    filters:Optional[str]
    # Memory
    memory:Memory
    memory_manager_response:str
    send_tool_info:send_tool_
    approval:str
    
    
    
    
    
  
class task(BaseModel):
    task:str
class intent(BaseModel):
    intent:str
class filters(BaseModel):
    filters:str
class counts(BaseModel):
    count:int
    
class email_info(BaseModel):
    to:Optional[str]=None
    subject:Optional[str]=None
    body_instruction:Optional[str]=None
    tone:Optional[str]=None
    
class emaildraft(BaseModel):
    recipient:Optional[str]=None
    subject:Optional[str]=None
    body:Optional[str]=None
    