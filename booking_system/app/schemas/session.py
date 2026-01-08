from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class SessionBase(BaseModel):
    subject: str
    grade: str
    session_type: str
    tutor_name: str = "Amanda Motaung"
    start_time: datetime
    duration_minutes: int = 60
    price: float
    max_students: int = 1
    is_active: bool = True
    is_bookable: bool = True

class SessionCreate(SessionBase):
    pass

class SessionUpdate(BaseModel):
    is_active: Optional[bool] = None
    is_bookable: Optional[bool] = None
    current_students: Optional[int] = None
    price: Optional[float] = None

class SessionResponse(SessionBase):
    id: int
    end_time: datetime
    current_students: int
    spots_left: int
    is_available: bool
    
    model_config = ConfigDict(from_attributes=True)
