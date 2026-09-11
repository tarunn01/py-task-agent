import re 
from datetime import datetime
from typing import Optional,Literal
from pydantic import BaseModel,Field,field_validator,EmailStr
from uuid import UUID

class ChatRequest(BaseModel):
    """request schema for chat route"""
    message:str = Field(...,min_length=1,max_length=1000,description="user's natural language instruction.")
    session_id:UUID = Field(...)

class ChatResponse(BaseModel):
    """response to the user request """
    reply:str = Field(...,description="this is the resp of user input. ")
