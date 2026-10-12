from pydantic import BaseModel 

# Returns the id and name of all fighters
class FighterInfo(BaseModel):
    id: int
    name: str 
    
    class fromConfig:
        from_attributes = True

class RankingInfo(BaseModel):
    rank: int 
    name: str
    record: str
    
    class fromConfig:
        from_attributes = True

class FighterNames(BaseModel):
    name: str 
    
    class fromConfig:
        from_attributes = True