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

class PredictCustomRequest(BaseModel):
      fighter_b: str

      a_height: float
      a_weight: float
      a_reach: float
      a_age: float
      title_fight: bool
      a_gender: bool
      a_total_wins: int
      a_total_losses: int 
      a_draws: int
      a_stance: str
      a_KO_wins: int
      a_Sub_wins: int
      a_Dec_wins: int
      a_KO_losses: int
      a_Sub_losses: int
      a_Dec_losses: int 
      a_streak: int
      a_winsLast3: int
      a_avgTime: float
      a_slpm: float
      a_sapm: float
      a_str_acc: float
      a_str_def: float
      a_kd_avg: float  #PER 15 min
      a_head_share: float
      a_body_share: float
      a_distance_share: float
      a_clinch_share: float
      a_td_avg: float
      a_td_acc: float
      a_td_def: float
      a_sub_avg: float
      a_cntrl_time_pct: float
      a_title_fights: int = 0  #past title fights (method model + LSTM use it), optional for now

      

