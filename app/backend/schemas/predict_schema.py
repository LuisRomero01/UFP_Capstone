from pydantic import BaseModel



class PredictRequest(BaseModel):
    fighter_a: str
    fighter_b: str


class PredictResponse(BaseModel):
        winner: str
        fighter_a_prob: float
        fighter_b_prob: float
        method: str
        winner_slpm: float #used to be fighter_a_slpm
        # fighter_b_slpm: float
        # fighter_a_slpm: float
        share: list[float]
        winner_tottstr: float #used to be fighter_a_slpm
        fighter_b_tottstr: float
        fighter_a_tottstr: float

