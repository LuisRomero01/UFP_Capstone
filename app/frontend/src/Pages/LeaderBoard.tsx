import '../Styles/LeaderBoard.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"
import Footer from '../Components/Footer.tsx'
import { useState } from "react"


interface Ranking { 
    name: string;
    rank: number;
    record: string;
}

function LeaderBoard(){
    // Can hard code for now may be able to fetch from db but prob not worth it
    const itemList = ["testweight", "Item2", "Item3"]
    // const inFight = [{rank: 'C', name: "fighterA", record: '20-0-0'},
    //                         {rank: '1', name: "fighterB", record: '2-0-0'},
    //                         {rank: '2', name: "fighterC", record: '0-3-0'}
    // ]
    
    const [inFight, setInFight] = useState<Ranking[]>([])
    const champFighter = inFight[0]
    const tempFighters = inFight.slice(1);
    return(
        
        <div className='LeaderBoardMain'>
            <div className='LBSelectContainer'>
                <div className='DropdownContainer'>
                    <SimpleDropdown itemNames={itemList} url="http://localhost:8000/fighters/rankings" onDataRec={setInFight}></SimpleDropdown>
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
                        <img className='champImage' src="SeanStrickland.jpeg"></img>
                    </div>
                    <div className='champStatsContainer'>
                        <p>{champFighter?.rank}{champFighter?.name}{champFighter?.record}</p>
                    </div>
                </div>
                <div className='restSide'>
                    <div className='RankSide'>
                        {tempFighters.map((item) => (
                            <p>{item.rank}</p>
                        ))}
                    </div>
                    <div className='NameSide'>
                        {tempFighters.map((item) => (
                            <p>{item.name}</p>
                        ))}
                    </div>
                    <div className='RecordSide'>
                        {tempFighters.map((item) => (
                            <p>{item.record}</p>
                        ))}
                    </div>
                </div>
            </div>
            <Footer />
        </div>
        
    )
}
export default LeaderBoard