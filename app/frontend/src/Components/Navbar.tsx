import '../Styles/Navbar.css'
import { NavLink } from "react-router-dom";



function Navbar() {
  
  return (
    <nav className='Navigation'>
        <div className='TopPart'>
          <div className='LogoContainer'>
              <img className='NavLogo' src ='/ufpicon2.png'/>
          </div>
          
          <div className='Links'>
            
              <div className='LandingLink'>
                <NavLink to="/" className={({ isActive }) => isActive ? "nav-link selected" : "nav-link"} >
                  <b>Home</b>
                </NavLink>
              </div>

              <div className='PredictLink'>
                <NavLink to="/predictor" className={({ isActive }) => isActive ? "nav-link selected" : "nav-link"} >
                  <b>Predict</b>
                </NavLink>
              </div>

              <div className='LeaderboardLink'>
                <NavLink to="/leaderboard" className={({ isActive }) => isActive ? "nav-link selected" : "nav-link"} >
                  <b>Leaderboard</b>
                </NavLink>
              </div>
          </div>
        </div>

        <div className='SelectorBar'></div>
    </nav>
  )
}

export default Navbar