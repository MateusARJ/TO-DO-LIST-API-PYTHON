import { useEffect, type RefObject } from 'react'

/** Uma tecla leva o foco ao campo, fora de campos de texto e diálogos. */
export function useAtalhos(atalhos: Record<string, RefObject<HTMLInputElement | null>>) {
  useEffect(() => {
    function aoTeclar(e: KeyboardEvent) {
      if (e.ctrlKey || e.metaKey || e.altKey) return
      if ((e.target as HTMLElement).closest('input, textarea, select, dialog')) return
      const alvo = atalhos[e.key]
      if (!alvo) return
      e.preventDefault()
      alvo.current?.focus()
    }
    window.addEventListener('keydown', aoTeclar)
    return () => window.removeEventListener('keydown', aoTeclar)
  }, [atalhos])
}
