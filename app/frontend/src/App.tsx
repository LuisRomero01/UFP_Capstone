//App.tsx is a container for shared aspects across the pages
//things such as the navbar


//import { useState } from 'react'
import { BrowserRouter, Routes, Route } from "react-router-dom";

import './Styles/App.css'
import Navbar from './Components/Navbar.tsx'
import Predictor from './Pages/Predictor.tsx'
import LandingPage from './Pages/LandingPage.tsx'
import LeaderBoard from "./Pages/LeaderBoard.tsx";
import FighterProfiles from './Pages/FighterProfiles.tsx'
import FighterCreator from './Pages/FighterCreator.tsx'



function App() {
  //const [count, setCount] = useState(0)
return(
  <BrowserRouter>
      <Navbar />

      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/predictor" element={<Predictor />} />
        <Route path="/leaderboard" element={<LeaderBoard />} />
         <Route path="/fighterprofiles" element={<FighterProfiles />} />
        <Route path="/fightercreator" element={<FighterCreator />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App
