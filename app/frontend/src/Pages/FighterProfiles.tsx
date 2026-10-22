import Footer from '../Components/Footer.tsx'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"
import '../Styles/FighterProfiles.css'
import { useState } from "react"

interface PastFights{
    date: string;
    bout: string;
    outcome: string;
}
interface Fighter{
    nickname: string | null;
    height: number | null;
    reach: number | null;
    //More info

    pastFightData: PastFights[];
}

function FighterProfiles(){
    const cutoff = 3
    const [inFight, setInFight] = useState<Fighter>()
    const fighterData = inFight
    const pastFight = inFight?.pastFightData.slice(0,cutoff)
    


    const [selectedValue, setSelectedValue] = useState("");
    return (
        <div className='FighterProfilesMain'>
            <div className='ProfileBackground'>
                <div className='FighterSearch'>
                    {<SimpleDropdown itemNamesFunc="http://localhost:8000/fighters/names" url="http://localhost:8000/fighters/profiles" onDataRec={setInFight} currSelect={setSelectedValue} excludeStr={""}></SimpleDropdown>}
                </div>
                <div className='FighterInfo'>

                    <div className='ImageNicknameContainer'>
                        <div className='fighterImageContainer'>
                            <img className='fighterImage' src={ `DownloadedImages/${selectedValue}.png` ? `DownloadedImages/${selectedValue}.png`: "NoFighter.png"}></img>
                        </div>
                        <div className='nicknameContainer'>
                            <p>{fighterData?.nickname || "Funny Name"}</p>
                        </div>
                    </div>
                    <div className='ContentContainer'>
                        <div className='StatsContainer'>
                            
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
                                    <div className='SingleFightContainer'>
                                        <div className='DateData'>
                                            <p>{item.date}</p>
                                        </div>
                                        <div className='BoutData'>

                                            <p>{item.bout}</p>
                                        </div>
                                    <div className='OutcomeData'>
                                            <p>{item.outcome}</p>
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