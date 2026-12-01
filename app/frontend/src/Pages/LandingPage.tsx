import '../Styles/LandingPage.css'
import giphyImg from '/UFCfunny.gif'
import Footer from '../Components/Footer.tsx'
import rocCurve from '/lstm3ROCcurve.png'

function LandingPage(){

    return(
    <div className='LandingPageMain'>

            <div className='WelcomeMessage'>
                <h1>Welcome to the UFC Fight Predictor</h1>
            </div>

            <div className='LandingBufferDiv'></div>

            <div className='DescriptionContainer'>
                    <div className='DescriptionText'>
                        <h1 className='DescriptionHeader'>This is a capstone project created by Luis Romero and Patrick Smith</h1>

                        <p className='TextBox1'>Click on 'Predict' to see predictions on fights between fighters</p>
                        <p className='TextBox1.1'> The predictions are made using a LSTM model. It looks at fighters stats, past fight history, and stat differences to make a prediction. </p>
                        <p className='TextBox1.2'>Our model was trained to increase roc-score. It has an accuracy score of 0.632, and an ROC-AUC score of 0.70</p>
                        <div className='ROCGraphContainer'>
                            <img className='ROCGraph' src={rocCurve}></img>
                        </div>
                        
                        <p className='TextBox2'>Click on 'Leaderboard' to see rankings of fighter by weight division</p>
                        <p className='TextBox3'>Click on 'Fighter Profiles' to see fighters stats and history</p>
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