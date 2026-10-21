import '../Styles/SimpleDropdown.css'
import Dropdown from 'react-bootstrap/Dropdown';
import React, { useState, useEffect } from "react";

interface SimpleDropdownItems<T> {
  itemNamesFunc: String
  url: String
  onDataRec: (data: T) => void;
  currSelect: (select: string) => void;
  excludeStr: string
  
}

/** SimpleDropdown
 * 
 * @itemNamesFunc - Gives the url for a function that gives the items
 * @url - Gives the first part of the url for the data collection function we want to use
 * @onDataRec - Gives the useState variable that will get filled with the data from the previous url
 * @currSelect - UseState variable that will hold the dropdowns current selection 
 * @excludeStr - A string to exclude from the dropdown selection
 * @returns 
 */
function SimpleDropdown<T>({ itemNamesFunc, url, onDataRec, currSelect, excludeStr }: SimpleDropdownItems<T>) {
  const defaultWords = "--No Selection--"
  const [itemNames, setItemNames] = useState([""])
  const [allItems, setAllItems] = useState([""])
  const [selectedValue, setSelectedValue] = useState(defaultWords);
  const [filteredItems, setFilteredItems] = useState([""])

  // Updates once at the creation of the dropdown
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
  //Updates everytime selectedValue, excludeStr, or allItems changes
  useEffect(() => {
    console.log("excludeString:", excludeStr)
    currSelect(selectedValue);
    const filtered_String = allItems.filter((item : string) => (!excludeStr.includes(item) || item == defaultWords) && (item != selectedValue) && !filteredItems.includes(item));
    setItemNames(filtered_String);
  }, [selectedValue, excludeStr, allItems, filteredItems]);
  // Sets selectedValue and calls function(if applicable) whenever something is selected for the dropdown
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
      <Dropdown.Menu className='dropdownMenu'>
          
            <input type='text' placeholder='Search...' 
            onChange={(e) => setFilteredItems(allItems.filter((item : string) => !item.includes(e.target.value.charAt(0).toUpperCase() + e.target.value.slice(1))))}>
            </input>

            {itemNames.map((text, index) => (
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

