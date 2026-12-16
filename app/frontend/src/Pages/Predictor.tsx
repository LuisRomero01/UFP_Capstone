import '../Styles/Predictor.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"
import PredictButton from "../Components/SimpleButton.tsx"
import Footer from '../Components/Footer.tsx'
import { useState, useEffect, useMemo } from "react"
import SLPMHistChart from '../Components/SLPM_histChart.tsx'
import ShareHeatMap from '../Components/Share_heatmap.tsx'
import modalTest from '../Components/CustomFighterPopup.tsx'
import Modal from 'react-bootstrap/Modal'
import Form from 'react-bootstrap/Form';
import Dropdown from 'react-bootstrap/Dropdown';

import FighterImage from '../Components/FighterImage.tsx'





function Predictor(){
    // Contains the currently selected fighterA & B
    const [fighterA, setFighterA] = useState("");
    const [fighterB, setFighterB] = useState("");
    const [show, setShow] = useState(false);
    const setClose = () => setShow(false);



    const [fighterAHeight, setFighterAHeight] = useState(70);
    const [fighterAReach, setFighterAReach] = useState(70);
    const [fighterAWeight, setFighterAWeight] = useState(145);
    const [fighterAAge, setFighterAAge] = useState(20);
    const [isTitleFight, setIsTitleFight] = useState(false);
    const [gender, setGender] = useState(false)
    const [fighterAWins, setFighterAWins] = useState(12)
    const [fighterALosses, setFighterALosses] = useState(4)
    const [fighterADraws, setFighterADraws] = useState(0)
    const [fighterAStance, setFighterAStance] = useState("Orthodox")
    const [fighterAKOWins, setFighterAKOWins] = useState(8)
    const [fighterASubWins, setFighterASubWins] = useState(2)
    const [fighterADecWins, setFighterADecWins] = useState(2)
    const [fighterAKOLosses, setFighterAKOLosses] = useState(4)
    const [fighterASubLosses, setFighterASubLosses] = useState(0)
    const [fighterADecLosses, setFighterADecLosses] = useState(0)
    const [fighterAStreak, setFighterAStreak] = useState(-1);
    const [fighterALast3, setFighterALast3] = useState(2);
    const [fighterAAvgRoundTime, setFighterAAvgRoundTime] = useState(5);
    const [fighterASLPM, setFighterASLPM] = useState(4.3);
    const [fighterASAPM, setFighterASAPM] = useState(4.3);
    const [fighterAStrAcc, setFighterAStrAcc] = useState(0.65);
    const [fighterAStrDef, setFighterAStrDef] = useState(0.65);
    const [fighterAKdAvg, setFighterAKdAvg] = useState(2);
    const [fighterAHeadPct, setFighterAHeadPct] = useState(80);
    const [fighterABodyPct, setFighterABodyPct] = useState(10);
    const [fighterADistanceStrPct, setFighterADistanceStrPct] = useState(80);
    const [fighterAClinchPct, setFighterAClinchPct] = useState(10);
    const [fighterATDAvg, setFighterATDAvg] = useState(1);
    const [fighterATDACC, setFighterATDAcc] = useState(0.4);
    const [fighterATDDef, setFighterATDDef] = useState(0.8);
    const [fighterASubAvg, setFighterASubAvg] = useState(0.3);
    const [fighterACntrlPct, setFighterACntrlPct] = useState(0.8);
    const opponent = fighterA === 'Custom Fighter' ? fighterB : fighterA;

    const values = [fighterAHeight, fighterAReach, fighterAWeight, fighterAAge, 
                    isTitleFight, gender, fighterAWins, fighterALosses, fighterADraws, 
                    fighterAStance, fighterAKOWins, fighterASubWins, fighterADecWins, 
                    fighterAKOLosses, fighterASubLosses, fighterADecLosses, fighterAStreak, 
                    fighterALast3, fighterAAvgRoundTime, fighterASLPM, fighterASAPM, fighterAStrAcc, 
                    fighterAStrDef, fighterAKdAvg, fighterAHeadPct, fighterABodyPct, fighterADistanceStrPct, 
                    fighterAClinchPct, fighterATDAvg, fighterATDACC, fighterATDDef,fighterASubAvg ,
                    fighterACntrlPct, opponent]

    



    
    const handleSelect = (eventKey : string | null) => {
        
        if (eventKey != null) {
            setFighterAStance(eventKey);
        }
    };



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
        if(other === 'Custom Fighter') return gender ? womensNames : mensNames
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
        if(fighterA === 'Custom Fighter' || fighterB === 'Custom Fighter'){
                //new custom fighter endpoint
                // console.log('Custom Fightr Selected')
                setShow(true);
                // modalTest(show);
                

                
        }
        else {

            fetch("http://localhost:8000/predict", {
                        method:"POST", //defines the type of request method
                        body:JSON.stringify({fighter_a: fighterA, fighter_b:fighterB}), //what the client(browser) is sending to the server(backend)
                        headers: {"Content-Type": "application/json"} //give the server info about the type of request, in this case the request is of a json type
                    })
                    .then(res => res.json())
                    .then(data => setPrediction(data))

            
        }

    }

    const handelCustomPredict = () =>
        {
            // if (values.some( v => isNaN(v))) {
            //     alert("Fill in every feild!"); 
            //     return;
            // }

            if (fighterAKOWins + fighterASubWins + fighterADecWins > fighterAWins) { 
                    alert("Win methods add up to more than total wins!"); 
                    return;
                }

            setShow(false);

            fetch("http://localhost:8000/predict_custom", {
                    method:"POST", //defines the type of request method
                    body:JSON.stringify({
                        a_reach: fighterAReach,
                        a_height: fighterAHeight, 
                        a_weight:  fighterAWeight,
                        a_age: fighterAAge,
                        title_fight: isTitleFight,
                        a_gender: gender,
                        a_total_wins: fighterAWins,
                        a_total_losses: fighterALosses,
                        a_draws: fighterADraws,
                        a_stance: fighterAStance,
                        a_KO_wins: fighterAKOWins,
                        a_Sub_wins: fighterASubWins,
                        a_Dec_wins: fighterADecWins,
                        a_KO_losses: fighterAKOLosses,
                        a_Sub_losses: fighterASubLosses,
                        a_Dec_losses: fighterADecLosses,
                        a_streak: fighterAStreak,
                        a_winsLast3 : fighterALast3,
                        a_avgTime : fighterAAvgRoundTime,
                        a_slpm : fighterASLPM,
                        a_sapm : fighterASAPM,
                        a_str_acc: fighterAStrAcc,
                        a_str_def: fighterAStrDef,
                        a_kd_avg: fighterAKdAvg,
                        a_head_share: fighterAHeadPct,
                        a_body_share: fighterABodyPct,
                        a_distance_share: fighterADistanceStrPct,
                        a_clinch_share: fighterAClinchPct,
                        a_td_avg: fighterATDAvg,
                        a_td_acc: fighterATDACC,
                        a_td_def: fighterATDDef,
                        a_sub_avg: fighterASubAvg,
                        a_cntrl_time_pct: fighterACntrlPct,
                        fighter_b:opponent
                    }), //what the client(browser) is sending to the server(backend)
                    headers: {"Content-Type": "application/json"} //give the server info about the type of request, in this case the request is of a json type
                })
                .then(res => res.json())
                .then(data =>  {if (fighterB === 'Custom Fighter') {
                        data = {...data, fighter_a_prob: data.fighter_b_prob, fighter_b_prob: data.fighter_a_prob}
                        }
                    setPrediction(data)}
                )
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
                            {/* <img className='FighterImageA' src={ fighterA !== noSelection  ?  `DownloadedImages/${fighterA}.png` : 'NoFighter.png'}></img>  */}
                            {/* src='JonJones.jpeg' */}
                            {<FighterImage name={fighterA}></FighterImage>}
                            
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

                            <Modal className='CustomFighterPopUp' show={show} onHide={setClose}>
                                    <Modal.Title>
                                        Custom Fighter
                                    </Modal.Title>

                                    <Modal.Body>
                                        <div className='heightQ'>
                                            <label htmlFor="height-input">Height:</label>
                                            <input
                                                id="height-input"
                                                type="number"
                                                value={fighterAHeight}
                                                onChange={(e) => setFighterAHeight(e.target.valueAsNumber)}
                                                placeholder="Enter height (in inches)"
                                                min= "60"
                                            />
                                        </div>

                                        <div className='reachQ'>
                                            <label htmlFor="reach-input">Reach:</label>
                                                <input
                                                    id="reach-input"
                                                    type="number"
                                                    value={fighterAReach}
                                                    onChange={(e) => setFighterAReach(e.target.valueAsNumber)}
                                                    placeholder="Enter Reach (in inches)"
                                                    min="58"
                                                    
                                                />
                                        </div>

                                        <div className='weightQ'>
                                            <label htmlFor="weigh-input">Weight:</label>
                                            <input
                                                id="weight-input"
                                                type="number"
                                                value={fighterAWeight}
                                                onChange={(e) => setFighterAWeight(e.target.valueAsNumber)}
                                                placeholder="Enter Weight (in lbs)"
                                                min="80"
                                                
                                            />
                                        </div>
                                        
                                        <div className='ageQ'>
                                            <label htmlFor="age-input">Age:</label>
                                            <input
                                                id="age-input"
                                                type="number"
                                                value={fighterAAge}
                                                onChange={(e) => setFighterAAge(e.target.valueAsNumber)}
                                                placeholder="Enter Age"
                                                min="18"
                                                
                                            />
                                        </div>
                                        <div className='titlefightQ'>
                                            <Form.Check 
                                                type="switch"
                                                id="TitleFight-switch"
                                                label={isTitleFight ? "Title Fight" : "Not a Title Fight"}
                                                checked={isTitleFight}
                                                onChange={(e) => setIsTitleFight(e.target.checked)}
                                            />
                                        </div>
                                        <div className='genderQ'>
                                            <Form.Check 
                                                type="switch"
                                                id="Gender-switch"
                                                label={gender ? "Female" : "Male"}
                                                checked={gender}
                                                onChange={(e) => setGender(e.target.checked)}
                                            />
                                        </div>


                                        <div className='histQ'>Enter fight history:  
                                            <br></br>
                                            <label htmlFor="wins-input">Wins:</label>
                                            <input
                                                id="wins-input"
                                                type="number"
                                                value={fighterAWins}
                                                onChange={(e) => setFighterAWins(e.target.valueAsNumber)}
                                                placeholder="Enter Total Wins"
                                                min="0"
                                                
                                            />
                                            <br></br>
                                            <label htmlFor="losses-input">Losses:</label>
                                            <input
                                                id="losses-input"
                                                type="number"
                                                value={fighterALosses}
                                                onChange={(e) => setFighterALosses(e.target.valueAsNumber)}
                                                placeholder="Enter Total Losses"
                                                min="0"
                                                
                                            />
                                            <br />
                                            <label htmlFor="draws-input">Draws: </label>
                                            <input
                                                id="draws-input"
                                                type="number"
                                                value={fighterADraws}
                                                onChange={(e) => setFighterADraws(e.target.valueAsNumber)}
                                                placeholder="Enter Total Draws"
                                                min="0"
                                                
                                            />
                                        </div>

                                        <div className='StanceQ'>Select Stance: 
                                            <Dropdown onSelect={handleSelect}>
                                            <Dropdown.Toggle variant="primary" id="dropdown-basic">
                                                {fighterAStance}
                                            </Dropdown.Toggle>

                                            <Dropdown.Menu>
                                                <Dropdown.Item eventKey="Orthodox">Orthodox</Dropdown.Item>
                                                <Dropdown.Item eventKey="Southpaw">Southpaw</Dropdown.Item>
                                                <Dropdown.Item eventKey="Switch">Switch</Dropdown.Item>
                                                <Dropdown.Item eventKey="Other">Other</Dropdown.Item>
                                            </Dropdown.Menu>
                                            </Dropdown>
                                        </div>
                                        
                                        {/* <div className='winsQ'> Total wins</div>
                                        <div className='lossesQ'> Total Losses</div> */}
                                        <div className='kowinsQ'> KO wins :
                                            <input
                                                id="koWins-input"
                                                type="number"
                                                value={fighterAKOWins} 
                                                onChange={(e) => setFighterAKOWins(e.target.valueAsNumber)}
                                                placeholder="Enter number of KO wins"
                                                min="0"
                                                max={fighterAWins - fighterASubWins - fighterADecWins}
                                                
                                            />
                                        </div>
                                        <div className='subwinsQ'>Sub wins : 
                                            <input
                                                id="subWins-input"
                                                type="number"
                                                value={fighterASubWins} 
                                                onChange={(e) => setFighterASubWins(e.target.valueAsNumber)}
                                                placeholder="Enter number of Sub wins"
                                                min="0"
                                                max={fighterAWins - fighterAKOWins - fighterADecWins}
                                                
                                            />
                                        </div>
                                        <div className='decwinsQ'> Dec wins : 
                                            <input
                                                id="decWins-input"
                                                type="number"
                                                value={fighterADecWins} 
                                                onChange={(e) => setFighterADecWins(e.target.valueAsNumber)}
                                                placeholder="Enter number of Dec wins"
                                                min="0"
                                                max={fighterAWins - fighterAKOWins - fighterASubWins}
                                                
                                            />
                                        </div>
                                        <div className='kolossesQ'>KO Losses : 
                                            <input
                                                id="koLosses-input"
                                                type="number"
                                                value={fighterAKOLosses} 
                                                onChange={(e) => setFighterAKOLosses(e.target.valueAsNumber)}
                                                placeholder="Enter number of KO Losses"
                                                min="0"
                                                max={fighterALosses - fighterASubLosses - fighterADecLosses}
                                                
                                            />
                                        </div>
                                        <div className='sublossesQ'>Sub Losses : 
                                            <input
                                                id="subLosses-input"
                                                type="number"
                                                value={fighterASubLosses} 
                                                onChange={(e) => setFighterASubLosses(e.target.valueAsNumber)}
                                                placeholder="Enter number of Sub Losses"
                                                min="0"
                                                max={fighterALosses - fighterAKOLosses - fighterADecLosses}
                                                
                                            />
                                        </div>
                                        <div className='declossesQ'> Dec Losses : 
                                            <input
                                                id="decLosses-input"
                                                type="number"
                                                value={fighterADecLosses} 
                                                onChange={(e) => setFighterADecLosses(e.target.valueAsNumber)}
                                                placeholder="Enter number of Dec Losses"
                                                min="0"
                                                max={fighterALosses - fighterAKOLosses - fighterASubLosses}
                                                
                                            />
                                        </div>

                                        <div className='currentstreakQ'>Current Streak : 
                                            <input
                                                id="streak-input"
                                                type="number"
                                                value={fighterAStreak} 
                                                onChange={(e) => setFighterAStreak(e.target.valueAsNumber)}
                                                placeholder="Enter Streak"
                                                min={-fighterALosses}
                                                max={fighterAWins}
                                                
                                            />
                                        </div>
                                        
                                         <div className='last3Wins'> How many wins in last fights? 
                                            <input
                                                id="last3-input"
                                                type="number"
                                                value={fighterALast3} 
                                                onChange={(e) => setFighterALast3(e.target.valueAsNumber)}
                                                // placeholder="Enter Streak"
                                                min="0"
                                                max="3"
                                            />
                                         </div>

                                         <div className='avgRoundTimeQ'>
                                            Average Round Time (in min): 
                                            <input
                                                id="avgRoundTime-input"
                                                type="number"
                                                value={fighterAAvgRoundTime} 
                                                onChange={(e) => setFighterAAvgRoundTime(e.target.valueAsNumber)}
                                                // placeholder="Enter Streak"
                                                min="1"
                                                max="25"
                                            />
                                         </div>

                                         <div className='aSlpmQ'> SLPM: 
                                            <input
                                                id="slpm-input"
                                                type="number"
                                                value={fighterASLPM} 
                                                onChange={(e) => setFighterASLPM(e.target.valueAsNumber)}
                                                // placeholder="Enter Streak"
                                                min="0"
        
                                            />
                                         </div>

                                         <div className='aSAPMQ'> SAPM: 
                                            <input
                                                id="sapm-input"
                                                type="number"
                                                value={fighterASAPM} 
                                                onChange={(e) => setFighterASAPM(e.target.valueAsNumber)}
                                                // placeholder="Enter Streak"
                                                min="0"
                                            />

                                         </div>

                                            <div className='aStrAcc'> Strike Accuracy: 
                                                <input
                                                id="strAcc-input"
                                                type="number"
                                                value={fighterAStrAcc} 
                                                onChange={(e) => setFighterAStrAcc(e.target.valueAsNumber)}
                                                // placeholder="Enter Streak"
                                                min="0"
                                                max="1"
                                              
                                            />
                                            </div>

                                            <div className='aStrDef'> Strike Defense: 
                                                <input
                                                id="strDef-input"
                                                type="number"
                                                value={fighterAStrDef} 
                                                onChange={(e) => setFighterAStrDef(e.target.valueAsNumber)}
                                                min="0"
                                                max="1"
                                            />
                                            </div>

                                            <div className='kdAvg'>
                                                KnockDown average:
                                                <input
                                                id="kdAvg-input"
                                                type="number"
                                                value={fighterAKdAvg} 
                                                onChange={(e) => setFighterAKdAvg(e.target.valueAsNumber)}
                                                min="0"
                                            />

                                            <div className=''>

                                            </div>

                                            </div>

                                            <div className='head_shareQ'>
                                                Head Pct:
                                                <input
                                                id="headShare-input"
                                                type="number"
                                                value={fighterAHeadPct} 
                                                onChange={(e) => setFighterAHeadPct(e.target.valueAsNumber)}
                                                min="0"
                                                max='1'
                                            />
                                            </div>

                                            <div className='bodyshareQ'>
                                                Body Pct: 
                                                <input
                                                id="bodyShare-input"
                                                type="number"
                                                value={fighterABodyPct} 
                                                onChange={(e) => setFighterABodyPct(e.target.valueAsNumber)}
                                                min="0"
                                                max='1'
                                            />
                                            </div>

                                            <div className='ditanceStrikeQ'>
                                                Distance Strike pct: 
                                                <input
                                                id="distanceShare-input"
                                                type="number"
                                                value={fighterADistanceStrPct} 
                                                onChange={(e) => setFighterADistanceStrPct(e.target.valueAsNumber)}
                                                min="0"
                                                max='1'
                                            />
                                            </div>

                                            <div className='clinchShareQ'>
                                                Clinch Pct: 
                                                <input
                                                id="clinchShare-input"
                                                type="number"
                                                value={fighterAClinchPct} 
                                                onChange={(e) => setFighterAClinchPct(e.target.valueAsNumber)}
                                                min="0"
                                                max='1'
                                            />
                                            </div>

                                            <div className='aTDAvgQ'>
                                                TakeDown Avg: 
                                                <input
                                                id="tdAvgQ-input"
                                                type="number"
                                                value={fighterATDAvg} 
                                                onChange={(e) => setFighterATDAvg(e.target.valueAsNumber)}
                                                min="0"
                                            />
                                            </div>

                                            <div className='aTDAcc'> 
                                                TakeDown Acc: 
                                                <input
                                                id="tdAcc-input"
                                                type="number"
                                                value={fighterATDACC} 
                                                onChange={(e) => setFighterATDAcc(e.target.valueAsNumber)}
                                                min="0"
                                                max="1"
                                            />
                                            </div>

                                            <div className='aTdDef'>
                                                TakeDown def: 
                                                <input
                                                id="tdDef-input"
                                                type="number"
                                                value={fighterATDDef} 
                                                onChange={(e) => setFighterATDDef(e.target.valueAsNumber)}
                                                min="0"
                                                max="1"
                                            />
                                            </div>

                                            <div className='aSubAvg'>
                                                Submission Avg:
                                                <input
                                                id="subAvg-input"
                                                type="number"
                                                value={fighterASubAvg} 
                                                onChange={(e) => setFighterASubAvg(e.target.valueAsNumber)}
                                                min="0"
                                            />
                                            </div>

                                            <div className='aCntrlPctQ'>
                                                Control Pct:
                                                <input
                                                id="cntrlPct-input"
                                                type="number"
                                                value={fighterACntrlPct} 
                                                onChange={(e) => setFighterACntrlPct(e.target.valueAsNumber)}
                                                min="0"
                                                max='1'
                                            />
                                            </div>

                                    </Modal.Body>

                                    <Modal.Footer>
                                        <PredictButton onClick={handelCustomPredict} disabled={!bothSelected} />
                                    </Modal.Footer>
                            </Modal>





                        </div>
                    </div>

                    <div className='FighterBoxB'>
                        {/*<p>fighterBoxB</p>*/}
                        <div className='FighterBImageContainer'>
                            {/* <img className='FighterImageB' src={ fighterB !== noSelection ? `DownloadedImages/${fighterB}.png` : 'NoFighter.png'}></img> */}
                            {<FighterImage name={fighterB}></FighterImage>}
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