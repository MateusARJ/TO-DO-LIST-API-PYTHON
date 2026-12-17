import { Entrada } from './components/Entrada'
import { Varal } from './components/Varal'
import { useAuth } from './hooks/useAuth'

export function App() {
  const { token, entrar, sair } = useAuth()
  return token ? <Varal token={token} sair={sair} /> : <Entrada aoEntrar={entrar} />
}
