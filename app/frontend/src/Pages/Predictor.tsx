import '../Styles/Predictor.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"

function Predictor(){
    const itemList = ['Fighter1','Fighter2','Fighter3']

    return(
        <div className='MainContainer'>
            {/*<p>Main container</p>*/}

            <div className='FightersContainer'>
                {/* <p>FightersContainer</p> */}

                <div className='FighterBoxA'>
                    {/* <p>fighterBoxA</p> */}
                    <div className='FighterAImageContainer'>
                        <img className='FighterImage' src='deathSentence.jpeg'></img>
                    </div>    
                    <div className='SelectorContainer'>
                        {/* <p>Selector goes here</p> */}
                        <SimpleDropdown itemNames={itemList}></SimpleDropdown>
                    </div>
                </div>

                <div className='VersusBox'>
                    
                    <div className='VersusIconContainer'>
                        <img className='VersusIcon' src='VersusIcon.png'></img>
                    </div>
                </div>

                <div className='FighterBoxB'>
                    {/*<p>fighterBoxB</p>*/}
                    <div className='FighterBImageContainer'>
                        <img className='FighterImage' src='SeanStrickland.jpeg'></img>
                    </div>

                    <div className='SelectorContainer'>
                        {/* <p>Selector goes here</p> */}
                         <SimpleDropdown itemNames={itemList}></SimpleDropdown>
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

        </div>
    )
}
export default Predictor