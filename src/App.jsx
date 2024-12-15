import React from 'react'
import { Routes, Route, Link } from "react-router"
import Educations from './pages/Educations'
import HomePage from './pages/HomePage'
import Navbar from './Components/Navbar'

import { dropDownItems } from './Components/DropdownData'
import FloatingButtons from './Components/floatingButtons'
import Errorpage from './pages/Errorpage'


const App = () => {
  return (
    <div>
      <Navbar />
      <FloatingButtons />
      <Routes>
        <Route path="/" element={<HomePage />}></Route>


        <Route path="/educations" element={<Educations />} />
        {dropDownItems.map((item) => (
          <Route key={item.id} path={item.path} element={< Educations />} />
        ))}

        <Route path="*" element={<Errorpage />}></Route>
      </Routes>
    </div>
  )
}

export default App
