import React, { useState } from 'react'
import { dropDownItems } from './DropdownData'
import { Link } from 'react-router'
const Dropdown = () => {


    const handleHiddenDropDown = () => {
        showDropDown(false)
    }
    const [dropdown, showDropDown] = useState(false)

    return (
        <>
            <ul
                className={dropdown ? "dropdownmenu-clicked" : "dropdown-menu"}
            >
                {dropDownItems.map((item) => (
                    <li key={item.id}>
                        <Link to={item.path} className={item.cName} onMouseLeave={handleHiddenDropDown}  >
                            {item.title}
                        </Link>
                    </li>
                ))}

            </ul>

        </>
    )
}

export default Dropdown
