from pydantic import BaseModel


class PredictRequest(BaseModel):
    fighter_a_id: int
    fighter_b_id: int


class PredictResponse(BaseModel):
        winner: str
        fighter_a_prob: float
        fighter_b_prob: float

