import '../Styles/LeaderBoard.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"
import Footer from '../Components/Footer.tsx'
import FighterImage from '../Components/FighterImage.tsx'
import { useState } from "react"


interface Ranking { 
    name: string;
    rank: number;
    record: string;
    url: string;
}

function LeaderBoard(){ 
    // Allows dropdown to pass query info to this page
    const [inFight, setInFight] = useState<Ranking[]>([]);
    const champFighter = inFight[0];
    const tempFighters = inFight.slice(1);

    //Not Really needed for leaderboard but good to have
    const [selectedValue, setSelectedValue] = useState("");
    const rankNumbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    
    return(
        
        <div className='LeaderBoardMain'>
            <div className='LBSelectContainer'>
                <div className='DropdownContainer'>
                    <SimpleDropdown itemNamesFunc="http://localhost:8000/rankings/divisions" url="http://localhost:8000/fighters/rankings" onDataRec={setInFight} currSelect={setSelectedValue} excludeStr={""}></SimpleDropdown>
                </div>
                <h2>Leaderboard</h2>
            </div>

            <div className='HotbarContainer'>
                <div className='ChampHotbar'>
                    <h3>Champion</h3>
                </div>
                <div className='RankHotbar'>
                    
                    <p>Rank</p>
                </div>
                <div className='NameHotbar'>
                    <p>Name</p>
                </div>
                <div className='RecordHotbar'>
                    <p>Record</p>
                </div>
            </div>
            <div className='LBContainer'>
                <div className='champSide'>
                    <div className='champImageContainer'>
                        {/* <img className='champImage' src={ champFighter?.name ? `DownloadedImages/${champFighter.name}.png` : "NoFighter.png"}></img> */}
                        {<FighterImage name={champFighter?.name}></FighterImage>}
                    </div>
                    <div className='champStatsContainer'>
                        <p>{champFighter?.name}{'\t'}{champFighter?.record.split(" ")[0]}</p>
                    </div>
                </div>
                <div className='restSide'>
                    {tempFighters.map((item) => (
                        <div className='SingleRow'>
                            <div className='RankSide'>
                                <p>{item.rank}</p>
                            </div>
                            <div className='NameSide'>
                                <p>{item.name}</p>
                            </div>
                            <div className='RecordSide'>
                                <p>{item.record.split(" ")[0]}</p>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
            <Footer />
        </div>
        
    )
}
export default LeaderBoard