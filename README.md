Authors: [Luis Romero](https://github.com/LuisRomero01),[Patrick Smith](https://github.com/SmithPatrick6000)


This is a capstone project that is meant to predict a winner between a match up between two selected fighters. Its inside webapp with the ability to predict, show leaderboards per weight division, fighter profiles. The prediction is made using a LSTM model, found in the LSTM3.ipynb in 'ML_Process/LSTM/'. Post fight stats are also predicted, SLPM is predicted using a Random-Forest Regressor, TSL is predicited using XGBoost Regressor, and Strike shares is predicited using Random-Forest Regressor, all of which are found in 'ML_Process/'. 










To run this project: type in "npm run:start dev ", in the root directory of project.      
        If backend fails to startup:         
            run "npm run dev" in "./app/frontend"         
            then run "fastapi run" in "./app/backend"