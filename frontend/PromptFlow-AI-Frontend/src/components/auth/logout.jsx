import { button } from 'framer-motion/client'
import React from 'react'

function Logout() {
  return (
    <button className='bg-red-500 hover:bg-red-600 text-white font-semibold py-2 px-4 rounded-lg transition-colors duration-200 float-right mt-2' onClick={() => {
      localStorage.removeItem('authToken');
      localStorage.removeItem('refreshToken');
      window.location.href = '/';
    }}>Logout</button>
  )
}

export default Logout
