import '../Styles/LeaderBoard.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"


function LeaderBoard(){
    // Can hard code for now may be able to fetch from db but prob not worth it
    const itemList = ["Item5", "Item2", "Item3"]
    return(
        <div className='LeaderBoardMain'>
            <div className='TempNames'>
                <h1>Welcome to the Leaderboard</h1>
            </div>
            <div className='LeaderBoardSeleactContainer'>
                <div className='DropdownContainer'>
                    <SimpleDropdown itemNames={itemList}></SimpleDropdown>
                </div>
                <h2 className='LeaderBoardTitle'>Leaderboard</h2>
            </div>
        </div>
        
    )
}
export default LeaderBoard