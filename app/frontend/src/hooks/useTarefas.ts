import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { criarApi, ErroApi, FILTROS_INICIAIS } from '../services/api'
import type { Filtros, Pagina } from '../types/domain'

/** Estado do varal: filtros, página, placar e as ações sobre as tarefas. */
export function useTarefas(token: string, sair: () => void) {
  const api = useMemo(() => criarApi(token), [token])
  const [nome, setNome] = useState('')
  const [filtros, setFiltros] = useState<Filtros>(FILTROS_INICIAIS)
  const [pagina, setPagina] = useState<Pagina | null>(null)
  const [placar, setPlacar] = useState({ feitas: 0, total: 0 })
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState({ texto: '', vez: 0 })
  const ultimoPedido = useRef(0)

  const falhou = useCallback((e: unknown) => {
    if (e instanceof ErroApi && e.status === 401) sair()
    else setErro((e as Error).message)
  }, [sair])

  // Sempre a versão mais nova: uma ação lenta não pode recarregar com filtros antigos.
  const filtrosAtuais = useRef(filtros)
  filtrosAtuais.current = filtros

  const carregar = useCallback(async () => {
    const pedido = ++ultimoPedido.current
    const atuais = filtrosAtuais.current
    try {
      const [lista, todas, feitas] = await Promise.all([
        api.listar(atuais),
        api.listar(FILTROS_INICIAIS, 1),
        api.listar({ ...FILTROS_INICIAIS, concluida: 'true' }, 1),
      ])
      if (pedido !== ultimoPedido.current) return // chegou uma busca mais nova
      setErro('')
      setPlacar({ feitas: feitas.total, total: todas.total })
      // A página ficou vazia (saiu o último folheto dela): volta uma.
      if (lista.tarefas.length === 0 && atuais.pagina > 1) setFiltros((f) => ({ ...f, pagina: f.pagina - 1 }))
      else setPagina(lista)
    } catch (e) {
      if (pedido === ultimoPedido.current) falhou(e)
    }
  }, [api, falhou])

  useEffect(() => {
    const espera = setTimeout(carregar, 200)
    return () => clearTimeout(espera)
  }, [carregar, filtros])

  useEffect(() => {
    api.perfil().then((u) => setNome(u.nome)).catch(falhou)
  }, [api, falhou])

  async function agir(acao: () => Promise<unknown>, feito: string) {
    try {
      await acao()
    } catch (e) {
      falhou(e)
      return false
    }
    setAviso((a) => ({ texto: feito, vez: a.vez + 1 }))
    await carregar()
    return true
  }

  const filtrar = (parte: Partial<Filtros>) => setFiltros((f) => ({ ...f, pagina: 1, ...parte }))
  const limparFiltros = () => setFiltros(FILTROS_INICIAIS)

  return { api, nome, filtros, filtrar, limparFiltros, pagina, placar, erro, setErro, aviso, carregar, agir }
}
