import '../Styles/Predictor.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"

function Predictor(){
    const itemList = ['--No-Selection--','Fighter1','Fighter2','Fighter3']

    return(
        
        <div className='MainContainer'>
            {/*<p>Main container</p>*/}

             <div className='PredictorBuffer'> </div>

            <div className='FightersMain'>
                <div className='FightersContainer'>
                    {/* <p>FightersContainer</p> */}

                    <div className='FighterBoxA'>
                        {/* <p>fighterBoxA</p> */}
                        <div className='FighterAImageContainer'>
                            <img className='FighterImage' src='deathSentence.jpeg'></img>
                        </div>    
                        
                        <div className='SelectorContainer'>
                            {/* <p>Selector goes here</p> */}
                            <div className = 'DropDownSelector'>
                                <SimpleDropdown itemNames={itemList}></SimpleDropdown>
                            </div>
                        </div>
                    </div>

                    <div className='VersusBox'>
                        
                        <div className='VersusIconContainer'>
                            <img className='VersusIcon' src='VersusIcon.png'></img>
                        </div>

                        <div className='PredictButtonContainer'>
                            <button className='PredictButton'>PREDICT</button>
                        </div>
                    </div>

                    <div className='FighterBoxB'>
                        {/*<p>fighterBoxB</p>*/}
                        <div className='FighterBImageContainer'>
                            <img className='FighterImage' src='SeanStrickland.jpeg'></img>
                        </div>

                        <div className='SelectorContainer'>
                            {/* <p>Selector goes here</p> */}
                            <div className = 'DropDownSelector'>
                                <SimpleDropdown itemNames={itemList}></SimpleDropdown>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div className='PredictionsContainer'>
                <div className='ResultsContainer'>
                    <div className='NamesContainer'></div>
                    <div className='GraphContainer'></div>
                    <div className='StatSummaryContainer'></div>
                </div>

            </div>

            <div className='BufferDiv'></div>

            <div className='StatsPredictionContainer'>
                <div className='TopRowStats'>
                    <div className='Box1'></div>
                    <div className='Box2'></div>
                    <div className='Box3'></div>
                    <div className='Box4'></div>
                    <div className='Box5'></div>
                    
                </div>


                <div className='ContentRow'>
                    <div className='GraphOneContainer'></div>
                    <div className='GraphTwoContainer'></div>
                </div>

            </div>

        </div>
    )
}
export default Predictor