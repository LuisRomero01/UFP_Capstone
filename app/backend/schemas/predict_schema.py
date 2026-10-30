from pydantic import BaseModel



class PredictRequest(BaseModel):
    fighter_a: str
    fighter_b: str


class PredictResponse(BaseModel):
        winner: str
        fighter_a_prob: float
        fighter_b_prob: float
        method: str

