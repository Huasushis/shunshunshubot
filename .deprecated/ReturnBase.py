from pydantic import BaseModel  
from typing import Optional  
  
  
class ReturnBase(BaseModel):  
    msg: Optional[str] = "ok"  
    msgCode: Optional[str] = "10000"  
    data: Optional[object] = None