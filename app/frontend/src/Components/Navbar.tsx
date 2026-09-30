import '../Styles/Navbar.css'
import { Link } from "react-router-dom";



function Navbar() {
  return (
    <nav className='Navigation'>
        <div className='LogoContainer'>
            <img className='NavLogo' src ='/ufpicon2.png'/>
        </div>
        
        <div className='Links'>
            <div className='LandingLink'><Link to="/">Home</Link></div>
            <div className='PredictLink'><Link to="/predictor">Predictor</Link></div>
            <div className='LeaderboardLink'><Link to="/leaderboard">LeaderBoard</Link></div>
        </div>
    </nav>
  )
}

export default Navbar