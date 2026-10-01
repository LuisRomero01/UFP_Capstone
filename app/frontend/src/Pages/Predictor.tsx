import '../Styles/Predictor.css'

function Predictor(){
    return(
        <div className='MainContainer'>
            <p>Main container</p>

            <div className='FightersContainer'>
                {/* <p>FightersContainer</p> */}

                <div className='FighterBoxA'>
                    <p>fighterBoxA</p>

                    <div className='SelectorContainer'></div>
                </div>

                <div className='VersusBox'>
                    <p>versusBox</p>
                    <div className='VersusIcon'></div>
                </div>

                <div className='FighterBoxB'>
                    <p>fighterBoxB</p>

                    <div className='SelectorContainer'></div>

                </div>

            </div>

        </div>
    )
}
export default Predictor