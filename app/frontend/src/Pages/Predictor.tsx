import '../Styles/Predictor.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"
import PredictButton from "../Components/SimpleButton.tsx"
import Footer from '../Components/Footer.tsx'
import { useState, useEffect, useMemo } from "react"
import SLPMHistChart from '../Components/SLPM_histChart.tsx'
import ShareHeatMap from '../Components/Share_heatmap.tsx'



function Predictor(){
    // Contains the currently selected fighterA & B
    const [fighterA, setFighterA] = useState("");
    const [fighterB, setFighterB] = useState("");





    //Doesnt current do anything will need to make its use state an interface that gets queries
    const [inFight, setInFight] = useState<void>()


    const noSelection = "--No Selection--"

    // All fighter names + whether they're a women's fighter, fetched once
    const [fighterGenders, setFighterGenders] = useState<{name: string, womens: boolean}[]>([])
    useEffect(() => {
        fetch("http://localhost:8000/fighters/names_gender")
        .then(res => res.json())
        .then(data => setFighterGenders(data))
        .catch(error => console.error("ERROR:", error))
    }, [])

    // Splits the names into women's / men's lists (memoized so the dropdowns don't re-filter every render)
    const { allNames, womensNames, mensNames, womensSet } = useMemo(() => ({
        allNames: fighterGenders.map(f => f.name),
        womensNames: fighterGenders.filter(f => f.womens).map(f => f.name),
        mensNames: fighterGenders.filter(f => !f.womens).map(f => f.name),
        womensSet: new Set(fighterGenders.filter(f => f.womens).map(f => f.name)),
    }), [fighterGenders])

    // Each dropdown only shows fighters of the same gender as the fighter picked in the OTHER dropdown
    const namesMatching = (other: string) => {
        if (!other || other === noSelection) return allNames
        return womensSet.has(other) ? womensNames : mensNames
    }
    const fighterAOptions = namesMatching(fighterB)
    const fighterBOptions = namesMatching(fighterA)
    const bothSelected = (fighterA !== noSelection) && (fighterB !== noSelection)

    interface PredictionResult { 
        winner: string
        fighter_a_prob: number
        fighter_b_prob: number
        method: string
        winner_tottstr: number
        fighter_a_tottstr: number
        fighter_b_tottstr: number
        share: number[]
        winner_slpm: number
        // fighter_a_slpm: number
        // fighter_b_slpm: number
    }

    const [prediction, setPrediction] = useState<PredictionResult | null>(null)

    //When predict is clicked, will get a POST Response from the backend routers
    const handelPredict = () => {
        // console.log("Predicting:", fighterA, "vs", fighterB)
      fetch("http://localhost:8000/predict", {
            method:"POST", //defines the type of request method
            body:JSON.stringify({fighter_a: fighterA, fighter_b:fighterB}), //what the client(browser) is sending to the server(backend)
            headers: {"Content-Type": "application/json"} //give the server info about the type of request, in this case the request is of a json type
        })
        .then(res => res.json())
        .then(data => setPrediction(data))

    }

    return(
        
        <div className='PredictMainContainer'>
            {/*<p>Main container</p>*/}

             <div className='PredictorBuffer'> </div>

            <div className='FightersMain'>
                <div className='FightersContainer'>
                    {/* <p>FightersContainer</p> */}

                    <div className='FighterBoxA'>
                        {/* <p>fighterBoxA</p> */}
                        <div className='FighterAImageContainer'>
                            <img className='FighterImageA' src={ fighterA !== noSelection  ?  `DownloadedImages/${fighterA}.png` : 'NoFighter.png'}></img> 
                            {/* src='JonJones.jpeg' */}
                            
                        </div>    
                        
                        <div className='SelectorContainer'>
                            {/* <p>Selector goes here</p> */}
                            <div className = 'DropDownSelector'>
                                {<SimpleDropdown items={fighterAOptions} url="http://localhost:8000/fighters/rankings" onDataRec={setInFight} currSelect={setFighterA} excludeStr={fighterB}></SimpleDropdown>}
                            </div>
                        </div>
                    </div>

                    <div className='VersusBox'>
                        
                        <div className='VersusIconContainer'>
                            <img className='VersusIcon' src='VersusIcon.png'></img>
                        </div>

                        <div className='PredictButtonContainer'>
                            {/* <button className='PredictButton'>PREDICT</button> */}
                            <PredictButton onClick={handelPredict} disabled={!bothSelected}/>
                        </div>
                    </div>

                    <div className='FighterBoxB'>
                        {/*<p>fighterBoxB</p>*/}
                        <div className='FighterBImageContainer'>
                            <img className='FighterImageB' src={ fighterB !== noSelection ? `DownloadedImages/${fighterB}.png` : 'NoFighter.png'}></img>
                        </div>

                        <div className='SelectorContainer'>
                            {/* <p>Selector goes here</p> */}
                            <div className = 'DropDownSelector'>
                                {/* <SimpleDropdown itemNames={itemList}></SimpleDropdown> */}
                                {<SimpleDropdown items={fighterBOptions} url="http://localhost:8000/fighters/rankings" onDataRec={setInFight} currSelect={setFighterB} excludeStr={fighterA}></SimpleDropdown>}
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div className='PredictionsContainer'>
                <div className='ResultsContainer'>
                    <div className='NamesandVersusContainer'>
                        <div className='science-gothic-FighterAName'><h1>{fighterA}</h1></div>
                        <div className='PredictVersusIcon'><img className='VsIcon' src='VersusIcon3.png'></img></div>
                        <div className='science-gothic-FighterBName'><h1>{fighterB}</h1></div>
                    </div>
                
                    <div className='GraphContainer'>
                        <div className='PercentContainters'>
                            <div className='FighterAPercentContainer'><h1>{prediction ? `${(prediction.fighter_a_prob * 100).toFixed(2)}%`: noSelection}</h1></div>

                            <div className='FighterBPercentContainer'><h1>{prediction ? `${(prediction.fighter_b_prob * 100).toFixed(2)}%`: noSelection}</h1></div>
                        </div>
                        <div className='GraphImage'>
                            <div className = 'ResultsBar'>
                                <div className='FighterABar' 
                                    style={{
                                        width : `${prediction ? `${(prediction.fighter_a_prob * 100)}%` : "50%"}`
                                        }}></div> 
                                <div className='FighterBBar'
                                    style={{
                                        width : `${prediction ? `${(prediction.fighter_b_prob * 100)}%` : "50%"}`
                                    }}></div>
                            </div>
                        </div>

                    </div>
                    <div className='StatSummaryContainer'>
                        <div className='PredictedWinnerContainer'><h1>{prediction ? prediction.winner: "---"}</h1></div>
                        <div className='MethodContainer'><h1>{prediction ? prediction.method : "---"}</h1></div>
                    </div>
                </div>

            </div>

            <div className='BufferDiv'></div>

            <div className='StatsPredictionContainer'>
                <div className='TopRowStats'>
                    <div className='Box1'>
                     <div className='SLPM-title'>
                        <h1 className='title'>Winner SLPM</h1>
                     </div>
                     <div className='SLPM-value'>
                        <h1 className='value'>{prediction ? (prediction.winner_slpm).toFixed(2)  : "0"}</h1>
                     </div>
                    </div>
                    <div className='Box2'>
                        <div className = 'TotalStrikes-title'>
                            <h1 className = 'title'>Winner TSL</h1>
                        </div>
                        <div className='TotStr-Value'>
                            <h1 className='value'>{prediction ? (prediction.winner_tottstr).toFixed(2): '0'}</h1>
                        </div>
                    </div>
                    <div className='Box3'>
                        <div className='HeadShare-title'>
                            <h1 className='title'>Head Share</h1>
                        </div>
                        <div className='HeadShare-value'>
                            <h1 className='value'>{prediction ? (prediction.share[0] * 100).toFixed(0) + "%"  : "0"}</h1>
                        </div>
                    </div>
                    <div className='Box4'>
                        <div className='BodyShare-title'>
                            <h1 className='title'>Body Share</h1>
                        </div>
                        <div className='BodyShare-value'>
                            <h1 className='value'>{prediction ? (prediction.share[1] * 100).toFixed(0) + '%'  : "0"}</h1>
                        </div>
                    </div>
                    <div className='Box5'>
                        <div className='LegShare-title'>
                            <h1 className='title'>Leg Share</h1>
                        </div>
                        <div className='LegShare-value'>
                            <h1 className='value'>{prediction ? (prediction.share[2] * 100).toFixed(0) + '%'  : "0"}</h1>
                        </div>
                    </div>
                    
                </div>


                <div className='ContentRow'>
                    <div className='GraphOneContainer'>
                        <div className='GraphOneImage'>
                            <SLPMHistChart 
                                title="Predicted Total Strikes"
                                fighterA_name={fighterA}
                                fighterB_name={fighterB}
                                valueA={prediction ? prediction.fighter_a_tottstr : null}
                                valueB={prediction ? prediction.fighter_b_tottstr : null}
                            />      
                        </div>
                    </div>
                    <div className='GraphTwoContainer'>
                        <div className='GraphTwoImage'>
                            {/* <img className='G2I' src='FOut.jpg'></img> */}
                            <ShareHeatMap
                                title="Winner Share"
                                headShare={prediction ? prediction.share[0] : null}
                                bodyShare={prediction ? prediction.share[1] : null}
                                legShare={prediction ? prediction.share[2] : null}
                            />
                        </div>
                    </div>
                </div>

            </div>
            <Footer />
        </div>
    )
}
export default Predictor