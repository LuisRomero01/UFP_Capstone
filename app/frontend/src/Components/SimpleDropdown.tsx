import '../Styles/SimpleDropdown.css'
import Dropdown from 'react-bootstrap/Dropdown';
import DropdownButton from 'react-bootstrap/DropdownButton'



interface SimpleDropdownItems {
  itemNames: string[]
}

function SimpleDropdown({ itemNames }: SimpleDropdownItems) {
  return (
      <DropdownButton id="dropdown-basic-button" title="Dropdown Button" className="BasicDropdown">
          {
            itemNames.map((text, index) => (
              <Dropdown.Item key={index} eventKey={text}>
                {text}
              </Dropdown.Item>
            ))
          }
      </DropdownButton>
  )
}



export default SimpleDropdown;

