from backend.db.database import SessionLocal
from backend.services.predict_service import get_ids, get_fighter_stats, fighter_vals, winner_build_features, predict_fight

db = SessionLocal()  

jones_id = get_ids(db, 'Jon Jones')[0][0]
aspinall_id = get_ids(db, 'Tom Aspinall')[0][0]
print(get_ids(db, 'Jon Jones'))

# fighter_a = get_fighter_stats(db, jones_id)
# fighter_b = get_fighter_stats(db, aspinall_id)




db.close()