import '../Styles/SimpleDropdown.css'
import Dropdown from 'react-bootstrap/Dropdown';
import DropdownButton from 'react-bootstrap/DropdownButton'
import React, { useState, useEffect } from "react";

/**Doesn't work right now need to tell backend frontend is allowed */
const testLink = "FindLater"
interface SimpleDropdownItems {
  itemNames: string[]
}

function SimpleDropdown({ itemNames }: SimpleDropdownItems) {
  
  const [selectedValue, setSelectedValue] = useState("Select a division");
  const [data, setData] = useState(null);

  const handleSelect = (eventKey: string | null) => {
      if (eventKey){setSelectedValue(eventKey);}
    };

  // useEffect(() => {
  //   if (!selectedValue) return;
  //   const fetchData = async () => {
  //     try {
  //       const response = await fetch(testLink);
  //       const result = await response.json();
  //       console.log(result)
  //       setData(result);
  //     } catch (error) {
  //       console.error("Error: ", error)
  //     }
  //   };
  //   fetchData();
  // }, [selectedValue]);

  return (
    <Dropdown className='BasicDropdown' onSelect={handleSelect}>
        <Dropdown.Toggle id="dropdown-autoclose-true" variant='outline-dark'>
          {selectedValue || 'Select an option'}
        </Dropdown.Toggle>
      <Dropdown.Menu>
          {
            itemNames.map((text, index) => (
              <Dropdown.Item key={index} eventKey={text}>
                {text}
              </Dropdown.Item>
            ))
          }

      </Dropdown.Menu>
    </Dropdown>
      
  )
}



export default SimpleDropdown;

