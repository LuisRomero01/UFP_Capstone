import '../Styles/Navbar.css'
import { Link } from "react-router-dom";



function Navbar() {
  return (
    <nav>
      <h2>UFC Predictor</h2>

      <div>
        <Link to="/">Home</Link>
        <Link to="/predictor">Predictor</Link>
        <Link to="/leaderboard">LeaderBoard</Link>
      </div>
    </nav>
  )
}

export default Navbar