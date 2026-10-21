import Footer from '../Components/Footer.tsx'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"
import '../Styles/FighterProfiles.css'
import { useState } from "react"

interface PastFights{
    date: string;
    fighters: string;
    winner: string;
}
interface Fighter{
    nickname: string;
    height: number;
    reach: number;
    //More info

    pastFightData: PastFights[];
}

function FighterProfiles(){
    const [inFight, setInFight] = useState<Fighter>()



    const [selectedValue, setSelectedValue] = useState("");
    return (
        <div className='FighterProfilesMain'>
            <div className='ProfileBackground'>
                <div className='FighterSearch'>
                    {<SimpleDropdown itemNamesFunc="http://localhost:8000/fighters/names" url="http://localhost:8000/fighters/rankings" onDataRec={setInFight} currSelect={setSelectedValue} excludeStr={""}></SimpleDropdown>}
                </div>
                <div className='FighterInfo'>
                    <div className='ImageNicknameContainer'>
                    </div>
                    <div className='ContentContainer'>
                    </div>
                </div>


            </div>
            <Footer />
        </div>
    )
}

export default FighterProfiles