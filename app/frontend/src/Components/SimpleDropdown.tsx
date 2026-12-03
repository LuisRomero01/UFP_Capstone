import '../Styles/SimpleDropdown.css'
import Dropdown from 'react-bootstrap/Dropdown';
import { useState, useEffect } from "react";

interface SimpleDropdownItems<T> {
  itemNamesFunc?: String
  items?: string[]
  url: String
  onDataRec: (data: T) => void;
  currSelect: (select: string) => void;
  excludeStr: string
  
}

/** SimpleDropdown
 * 
 * @itemNamesFunc - Gives the url for a function that gives the items (ignored if items is given)
 * @items - Optional list of items passed in directly by the parent instead of being fetched
 * @url - Gives the first part of the url for the data collection function we want to use
 * @onDataRec - Gives the useState variable that will get filled with the data from the previous url
 * @currSelect - UseState variable that will hold the dropdowns current selection 
 * @excludeStr - A string to exclude from the dropdown selection
 * @returns 
 */
function SimpleDropdown<T>({ itemNamesFunc, items, url, onDataRec, currSelect, excludeStr }: SimpleDropdownItems<T>) {
  const defaultWords = "--No Selection--"
  const [itemNames, setItemNames] = useState([""])
  const [allItems, setAllItems] = useState(["Custom Fighter"])
  const [selectedValue, setSelectedValue] = useState(defaultWords);
  const [filteredItems, setFilteredItems] = useState([""])

  // If the parent passes items directly, use those (updates whenever the list changes)
  useEffect(() => {
    if (items) setAllItems([defaultWords, ...items, 'Custom Fighter']);
  }, [items]);

  // Otherwise fetch the items once at the creation of the dropdown
  useEffect(() => {
    if (items || !itemNamesFunc) return;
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
    // console.log("selected : ", selectedValue)

    const filtered_String = allItems.filter((item : string) => (item !== excludeStr || item == defaultWords) && (item != selectedValue) && !filteredItems.includes(item));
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
            onChange={(e) => setFilteredItems(allItems.filter((item : string) => !item.toLowerCase().includes(e.target.value.toLowerCase())))}>
            </input>

            {itemNames.map((text, index) => (
              <Dropdown.Item key={index} eventKey={text}>
                {text}
              </Dropdown.Item>
              
              
            ))

            
          
          }
          {/* <Dropdown.Item key='CustomFighter' eventKey='Custom Fighter'>
            Custom Fighter
          </Dropdown.Item> */}

      </Dropdown.Menu>
    </Dropdown>
      
  )
}




export default SimpleDropdown;

