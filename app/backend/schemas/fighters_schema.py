from typing import List
from pydantic import BaseModel 


# Returns the id and name of all fighters
class FighterInfo(BaseModel):
    id: int
    name: str 
    
    class fromConfig:
        from_attributes = True

class FighterGender(BaseModel):
    name: str
    womens: bool

class RankingInfo(BaseModel):
    rank: int 
    name: str
    record: str
    
    class fromConfig:
        from_attributes = True


class PastFight(BaseModel):
    date: str
    bout: str 
    outcome: str
        
    class fromConfig:
        from_attributes = True


class ProfileInfo(BaseModel):
    nickname: str | None
    record: str
        
    height: str | None
    weight: str | None
    reach: int  | None
    stance: str | None
    dob: str | None 
    
    
    
    
    pastFightData: List[PastFight]
    
    class fromConfig:
        from_attributes = True