import '../Styles/SimpleDropdown.css'
import Dropdown from 'react-bootstrap/Dropdown';
import DropdownButton from 'react-bootstrap/DropdownButton'
import React, { useState, useEffect } from "react";


/**Doesn't work right now need to tell backend frontend is allowed */
const testLink = "FindLater"
interface SimpleDropdownItems<T> {
  itemNamesFunc: String
  url: String
  onDataRec: (data: T) => void;
  currSelect: (select: string) => void;
  excludeStr: string
}

function SimpleDropdown<T>({ itemNamesFunc, url, onDataRec, currSelect, excludeStr }: SimpleDropdownItems<T>) {
  const defaultWords = "--No Selection--"
  const [itemNames, setItemNames] = useState([""])
  const [allItems, setAllItems] = useState([""])
  const [selectedValue, setSelectedValue] = useState(defaultWords);


  // const [data, setData] = useState(null);
  useEffect(() => {
    fetch(`${itemNamesFunc}`)
    .then(result => {
          console.log("RESULT:", result)
          return result.json()
        })
        .then(stringA => {
          setAllItems([defaultWords,...stringA]);
        })
        .catch(error => {
            console.error("ERROR:", error);
        });
  }, []);
  useEffect(() => {
    console.log("excludeString:", excludeStr)
    currSelect(selectedValue);
    const filtered_String = allItems.filter((item : string) => (!excludeStr.includes(item) || item == defaultWords) && (item != selectedValue));
    setItemNames(filtered_String);
  }, [selectedValue, excludeStr, allItems]);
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

