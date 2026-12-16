import Footer from '../Components/Footer.tsx'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"
import FighterImage from '../Components/FighterImage.tsx'
import '../Styles/FighterProfiles.css'
import { useState } from "react"

interface PastFights{
    date: string;
    bout: string;
    outcome: string;
    method: string;
}
interface Fighter{
    nickname: string | null;
    record: string | null;
        
    height: string | null;
    weight: string | null;
    reach: string | null;
    stance: string | null;
    dob: string | null; 

    slpm: string | null;
    strAcc: string | null;
    tdAcc: string | null;
    subAvg: string | null;
    

    pastFightData: PastFights[];
}

function FighterProfiles(){
    const [selectedValue, setSelectedValue] = useState("");

    const cutoff = 3
    const [inFight, setInFight] = useState<Fighter>()
    
    const fighterNick = inFight?.nickname
    const fighterRec = inFight?.record

    if(inFight){
        const fighterValues = Object.values(inFight);
        const fighterKeys = Object.keys(inFight) as (keyof Fighter)[];
        
    }
    const fighterValues = Object.values(inFight ?? {});
    const fighterKeys = Object.keys(inFight ?? {}) as (keyof Fighter)[];
    const fighterArray = Object.entries(inFight ?? {}).slice(2,-1);
    



    const pastFight = inFight?.pastFightData.slice(0,cutoff)
    
    
    
    return (
        <div className='FighterProfilesMain'>
            <div className='ProfileBackground'>
                <div className='FighterSearch'>
                    <SimpleDropdown itemNamesFunc="http://localhost:8000/fighters/names" url="http://localhost:8000/fighters/profiles" onDataRec={setInFight} currSelect={setSelectedValue} excludeStr={""}></SimpleDropdown>
                </div>
                <div className='FighterInfo'>

                    <div className='ImageNicknameContainer'>
                        <div className='fighterImageContainer'>
                            {/* <img className='fighterImage' src={ `NoFighter.png`}></img> */}
                            {/* <img className='fighterImage' src={ selectedValue && (selectedValue !== "--No Selection--") ? `DownloadedImages/${selectedValue}.png` : "NoFighter.png"} alt={"NoFighter.png"}></img> */}
                            {<FighterImage name={selectedValue}></FighterImage>}
                        </div>
                        <div className='nicknameContainer'>
                            <p>{fighterNick ?? "Funny Name"}&emsp;&emsp;{fighterRec?.split(" ")[0]}</p>
                        </div>
                    </div>
                    <div className='ContentContainer'>
                        <div className='StatsContainer'>
                            {fighterArray?.map(([key, value]) => (
                                <div className='SingularStat'>
                                    <p><b>{key.toUpperCase()}{":"}</b></p>
                                    <p>{value || "None"}</p>
                                </div>
                            ))}
                        </div>
                        <div className='PastFightContainer'>
                            <div className='HeaderContainer'>
                                <div className='DateHeader'>
                                    <p>Date</p>
                                </div>
                                <div className='BoutHeader'>
                                    <p>Bout</p>
                                </div>
                                <div className='OutcomeHeader'>
                                    <p>Outcome</p>
                                </div>
                            </div>
                            <div className='DataContainer'>
                                {pastFight?.map((item) => (
                                    <div className='SingleFightContainer' style={{backgroundColor: (item.outcome == 'W') ? 'green' : 'red', opacity: 0.5}}>
                                        <div className='DateData'>
                                            <p>{item.date}</p>
                                        </div>
                                        <div className='BoutData'>

                                            <p>{item.bout}</p>
                                        </div>
                                    <div className='OutcomeData'>
                                            <p>{item.outcome +'\n'+ item.method}</p>
                                    </div>
                                </div>
                                ))}
                            </div>
                            
                
                        </div>
                    </div>
                </div>


            </div>
            <Footer />
        </div>
    )
}

export default FighterProfiles