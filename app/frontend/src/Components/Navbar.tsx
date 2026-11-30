import { Nav } from 'react-bootstrap';
import '../Styles/Navbar.css'
import { NavLink } from "react-router-dom";



function Navbar() {
  
  return (
    <nav className='Navigation'>
        <div className='TopPart'>
          {/* <div className='LogoContainer'>
              <img className='NavLogo' src ='/ufpicon2.png'/>
          </div> */}
          
          <div className='Links'>
            
              <div className='LandingLink'>
                <NavLink to="/" className={({ isActive }) => isActive ? "app-nav-link selected" : "app-nav-link"} >
                  UFP
                </NavLink>
              </div>

              <div className='PredictLink'>
                <NavLink to="/predictor" className={({ isActive }) => isActive ? "app-nav-link selected" : "app-nav-link"} >
                  Predict
                </NavLink>
              </div>

              <div className='LeaderboardLink'>
                <NavLink to="/leaderboard" className={({ isActive }) => isActive ? "app-nav-link selected" : "app-nav-link"} >
                  Leaderboard
                </NavLink>
              </div>

              <div className='FighterProfiles'>
                <NavLink to='/fighterprofiles' className={({ isActive }) => isActive ? "app-nav-link selected" : "app-nav-link"} >
                Fighter Profiles
                </NavLink>
              </div>

              <div className='FighterCreator'>
                <NavLink to='/fightercreator' className={({ isActive }) => isActive ? "app-nav-link selected" : "app-nav-link"}>
                  Fighter Creator
                </NavLink>
              </div>

          </div>
        </div>

        <div className='SelectorBar'></div>
        <div className='BufferDiv'></div>
    </nav>
  )
}

export default Navbar