import '@fontsource/alfa-slab-one'
import '@fontsource/atkinson-hyperlegible/400.css'
import '@fontsource/atkinson-hyperlegible/700.css'
import { StrictMode, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Entrada } from './Entrada'
import { Varal } from './Varal'
import './estilos.css'

const CHAVE = 'varal.token'

function App() {
  const [token, setToken] = useState(() => localStorage.getItem(CHAVE))

  function trocar(novo: string | null) {
    if (novo) localStorage.setItem(CHAVE, novo)
    else localStorage.removeItem(CHAVE)
    setToken(novo)
  }

  return token ? <Varal token={token} sair={() => trocar(null)} /> : <Entrada aoEntrar={trocar} />
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
