from pydantic import BaseModel  
  
class ClaudeChatReqDto(BaseModel):  
    prompt: str