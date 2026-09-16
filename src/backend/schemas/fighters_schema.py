from pydantic import BaseModel 

# Returns the id and name of all fighters
class FighterInfo(BaseModel):
    id: int
    name: str 
    
    class fromConfig:
        from_attributes = True