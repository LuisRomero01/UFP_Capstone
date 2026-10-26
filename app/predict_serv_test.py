from backend.db.database import SessionLocal
from backend.services.predict_service import get_ids, get_fighter_stats, fighter_vals, build_features, predict_fight

db = SessionLocal()


# jones = get_fighter_stats(db, 1965)      
# print(jones.pre_wins)  


# a = fighter_vals(jones)                
# print(a["age"], a["days_since_last"], a["Ape_index"])

# b = fighter_vals(get_fighter_stats(db, 220))
# X = build_features(a, b)                  
# print(X.shape, X.isna().sum().sum())
# print(X.T)                                

# print(predict_fight(jones, get_fighter_stats(db, 220)))   
# print(get_fighter_stats(db, 999999))     

jones = get_ids(db, 'Tom Aspinall')
print(jones[0][0])


db.close()