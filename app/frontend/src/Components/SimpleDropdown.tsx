import '../Styles/SimpleDropdown.css'
import Dropdown from 'react-bootstrap/Dropdown';
import DropdownButton from 'react-bootstrap/DropdownButton'
import React, { useState, useEffect } from "react";

/**Doesn't work right now need to tell backend frontend is allowed */
const testLink = "FindLater"
interface SimpleDropdownItems<T> {
  itemNames: string[]
  url: String
  onDataRec: (data: T) => void;
}

function SimpleDropdown<T>({ itemNames, url, onDataRec }: SimpleDropdownItems<T>) {
  
  const [selectedValue, setSelectedValue] = useState("Select a division");
  const [data, setData] = useState(null);

  const handleSelect = (eventKey: string | null) => {
      if (eventKey){
        setSelectedValue(eventKey);

        fetch(`${url}/${eventKey}`)
        .then(response => response.json())
        .then(result => {
          console.log("RESULT:", result)
            onDataRec(result);
        }).catch(error => {
            console.error("ERROR:", error);
        });
      }
    };


  return (
    <Dropdown className='BasicDropdown' onSelect={handleSelect}>
        <Dropdown.Toggle id="dropdown-autoclose-true" variant='success'>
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

