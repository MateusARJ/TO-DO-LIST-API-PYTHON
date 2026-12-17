import { useCallback, useState } from 'react'

const CHAVE = 'varal.token'

export function useAuth() {
  const [token, setToken] = useState(() => localStorage.getItem(CHAVE))

  const trocar = useCallback((novo: string | null) => {
    if (novo) localStorage.setItem(CHAVE, novo)
    else localStorage.removeItem(CHAVE)
    setToken(novo)
  }, [])

  const sair = useCallback(() => trocar(null), [trocar])

  return { token, entrar: trocar, sair }
}
