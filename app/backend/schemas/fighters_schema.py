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





class ProfileInfo(BaseModel):
    nickname: str
    height: int 
    reach: int 
    
    class PastFight(BaseModel):
        date: str
        fighters: str 
        winner: str
    
    pastFightData: PastFight
    
    class fromConfig:
        from_attributes = True