import '../Styles/LeaderBoard.css'
import SimpleDropdown from "../Components/SimpleDropdown.tsx"


function LeaderBoard(){
    const itemList = ["Item5", "Item2", "Item3"]
    return(
        <div>
            <div className='TempNames'>
                <h1>Welcome to the Leaderboard</h1>
            </div>
            <div className='DropdownContainer'>
                <SimpleDropdown itemNames={itemList}>
        
                </SimpleDropdown>
                <h2 className='LeaderBoardTitle'>Leaderboard</h2>
            </div>
        </div>
        
    )
}
export default LeaderBoard