import '../Styles/Predictor.css'

function Predictor(){
    return(
        <div className='MainContainer'>
            {/*<p>Main container</p>*/}

            <div className='FightersContainer'>
                {/* <p>FightersContainer</p> */}

                <div className='FighterBoxA'>
                    {/* <p>fighterBoxA</p> */}
                    <img className='FighterImage' src='deathSentence.jpeg'></img>
                    <div className='SelectorContainer'><p>Selector goes here</p></div>
                </div>

                <div className='VersusBox'>
                    
                    <div className='VersusIconContainer'>
                        <img className='VersusIcon' src='VersusIcon.png'></img>
                    </div>
                </div>

                <div className='FighterBoxB'>
                    {/*<p>fighterBoxB</p>*/}
                    <img className='FighterImage' src='SeanStrickland.jpeg'></img>
                    <div className='SelectorContainer'><p>Selector goes here</p></div>

                </div>

            </div>

        </div>
    )
}
export default Predictor