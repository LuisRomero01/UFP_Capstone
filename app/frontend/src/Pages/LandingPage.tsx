import '../Styles/LandingPage.css'
import giphyImg from '/UFCfunny.gif'
import Footer from '../Components/Footer.tsx'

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

            <Footer />
    </div>

   
    )
}
export default LandingPage