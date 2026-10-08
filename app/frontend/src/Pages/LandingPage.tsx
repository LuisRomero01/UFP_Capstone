import '../Styles/LandingPage.css'
import giphyImg from '/UFCfunny.gif'

function LandingPage(){

    return(
    <div className='LandingPageMain'>

            <div className='WelcomeMessage'>
                <h1>Welcome to the UFC Fight Predictor</h1>
            </div>

            <div className='LandingBufferDiv'></div>

            <div className='DescriptionContainer'>
                    <h1 className='DescriptionHeader'>This is a capstone project created by Luis Romero and Patrick Smith</h1>

                    <div className='DescriptionText'>
                        <p className='TextBox1'>Click on 'Predict' to see predictions on fights between fighters</p>
                        <p className='TextBox2'>Click on 'Leaderboard' to see rankings of fighter by weight division</p>
                        {/* <div className='AlexP'>
                            <img src={giphyImg}></img>
                        </div> */}

                    </div>
            </div>

            <div className='BottomContainer'>
                {/* <h1>This is the footer</h1> */}
                <a className='GithubLink' href='https://github.com/LuisRomero01/UFP_Capstone'>Github</a>
            </div>
    </div>

   
    )
}
export default LandingPage