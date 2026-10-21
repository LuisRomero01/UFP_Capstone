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
    const [inFight, setInFight] = useState<Fighter>()
    const fighterData = inFight



    const [selectedValue, setSelectedValue] = useState("");
    return (
        <div className='FighterProfilesMain'>
            <div className='ProfileBackground'>
                <div className='FighterSearch'>
                    {<SimpleDropdown itemNamesFunc="http://localhost:8000/fighters/names" url="http://localhost:8000/fighters/profiles" onDataRec={setInFight} currSelect={setSelectedValue} excludeStr={""}></SimpleDropdown>}
                </div>
                <div className='FighterInfo'>
                    <div className='ImageNicknameContainer'>
                        <p>{fighterData?.nickname || "Funny Name"}</p>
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