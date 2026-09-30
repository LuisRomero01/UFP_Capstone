import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './Styles/App.css'
import App from './App.tsx'
import 'bootstrap/dist/css/bootstrap.min.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
