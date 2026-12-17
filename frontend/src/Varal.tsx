import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from 'react'
import { criarApi, ErroApi, FILTROS_INICIAIS, lerTags, type Filtros, type Pagina, type Tarefa } from './api'
import { Folheto } from './Folheto'

const ABAS = [['', 'Todas'], ['false', 'A fazer'], ['true', 'Feitas']] as const

function lerDados(form: HTMLFormElement) {
  const dados = new FormData(form)
  return {
    titulo: String(dados.get('titulo')),
    descricao: String(dados.get('descricao')),
    tags: lerTags(String(dados.get('tags'))),
  }
}

export function Varal({ token, sair }: { token: string; sair: () => void }) {
  const api = useMemo(() => criarApi(token), [token])
  const [nome, setNome] = useState('')
  const [filtros, setFiltros] = useState<Filtros>(FILTROS_INICIAIS)
  const [pagina, setPagina] = useState<Pagina | null>(null)
  const [placar, setPlacar] = useState({ feitas: 0, total: 0 })
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState({ texto: '', vez: 0 })
  const [editando, setEditando] = useState<Tarefa | null>(null)
  const ultimoPedido = useRef(0)
  const titulo = useRef<HTMLInputElement>(null)
  const busca = useRef<HTMLInputElement>(null)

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

  useEffect(() => {
    function atalho(e: KeyboardEvent) {
      if (e.ctrlKey || e.metaKey || e.altKey) return
      if ((e.target as HTMLElement).closest('input, textarea, select, dialog')) return
      const alvo = e.key === 'n' ? titulo : e.key === '/' ? busca : null
      if (!alvo) return
      e.preventDefault()
      alvo.current?.focus()
    }
    window.addEventListener('keydown', atalho)
    return () => window.removeEventListener('keydown', atalho)
  }, [])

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

  async function pendurar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    const form = evento.currentTarget
    if (await agir(() => api.criar(lerDados(form)), 'Tarefa pendurada')) {
      form.reset()
      titulo.current?.focus()
    }
  }

  async function salvar(evento: FormEvent<HTMLFormElement>, id: number) {
    evento.preventDefault()
    const dados = lerDados(evento.currentTarget)
    if (await agir(() => api.alterar(id, dados), 'Tarefa salva')) setEditando(null)
  }

  const paginas = pagina ? Math.max(1, Math.ceil(pagina.total / pagina.limite)) : 1
  const filtrando = Boolean(
    filtros.concluida || filtros.titulo || filtros.tag || filtros.data_inicio || filtros.data_fim,
  )

  return (
    <main>
      <header className="topo">
        <h1>Varal de tarefas</h1>
        <div>
          <span>{nome}</span>
          <button type="button" onClick={sair}>Sair</button>
        </div>
        <label className="placar">
          {placar.total === 0 ? 'Nada no varal ainda' : `${placar.feitas} de ${placar.total} carimbadas`}
          <progress value={placar.feitas} max={placar.total || 1} />
        </label>
      </header>

      <form className="compor" onSubmit={pendurar} aria-label="Nova tarefa">
        <label>Título<input ref={titulo} name="titulo" required maxLength={120} /></label>
        <label>Descrição<input name="descricao" required maxLength={500} /></label>
        <label>Tags, separadas por vírgula<input name="tags" /></label>
        <button type="submit" className="principal">Pendurar tarefa</button>
      </form>

      <section className="filtros" aria-label="Filtros">
        <div className="abas">
          {ABAS.map(([valor, rotulo]) => (
            <button key={valor} type="button" aria-pressed={filtros.concluida === valor} onClick={() => filtrar({ concluida: valor })}>
              {rotulo}
            </button>
          ))}
        </div>
        <label>
          Buscar no título
          <input ref={busca} type="search" value={filtros.titulo} onChange={(e) => filtrar({ titulo: e.target.value })} />
        </label>
        <label>Tag<input value={filtros.tag} maxLength={30} onChange={(e) => filtrar({ tag: e.target.value })} /></label>
        <label>
          Ordenar
          <select value={filtros.ordem} onChange={(e) => filtrar({ ordem: e.target.value as Filtros['ordem'] })}>
            <option value="data_criacao:desc">Mais novas</option>
            <option value="data_criacao:asc">Mais antigas</option>
            <option value="titulo:asc">Título, de A a Z</option>
            <option value="data_atualizacao:desc">Mexidas há pouco</option>
          </select>
        </label>
        <label>
          De
          <input type="date" value={filtros.data_inicio} max={filtros.data_fim || undefined} onChange={(e) => filtrar({ data_inicio: e.target.value })} />
        </label>
        <label>
          Até
          <input type="date" value={filtros.data_fim} min={filtros.data_inicio || undefined} onChange={(e) => filtrar({ data_fim: e.target.value })} />
        </label>
        {filtrando && <button type="button" onClick={() => setFiltros(FILTROS_INICIAIS)}>Limpar filtros</button>}
      </section>

      {erro && !editando && (
        <p className="erro" role="alert">
          {erro} <button type="button" onClick={() => { setErro(''); void carregar() }}>Tentar de novo</button>
        </p>
      )}
      <p className="aviso" role="status">{aviso.texto && <span key={aviso.vez}>{aviso.texto}</span>}</p>

      {pagina === null ? (
        !erro && <p className="vazio">Buscando seus folhetos…</p>
      ) : pagina.tarefas.length === 0 ? (
        <p className="vazio">
          {filtrando ? 'Nenhuma tarefa com esses filtros.' : 'O varal está vazio. Aperte N e pendure a primeira.'}
        </p>
      ) : (
        <ul className="varal">
          {pagina.tarefas.map((t, i) => (
            <Folheto
              key={t.id}
              tarefa={t}
              ordem={i}
              aoCarimbar={() => agir(() => api.alterar(t.id, { concluida: !t.concluida }), t.concluida ? 'Tarefa reaberta' : 'Tarefa carimbada')}
              aoEditar={() => setEditando(t)}
              aoExcluir={() => agir(() => api.excluir(t.id), 'Tarefa excluída')}
              aoFiltrarTag={(tag) => filtrar({ tag })}
            />
          ))}
        </ul>
      )}

      {paginas > 1 && (
        <nav className="paginas" aria-label="Páginas">
          <button type="button" disabled={filtros.pagina <= 1} onClick={() => filtrar({ pagina: filtros.pagina - 1 })}>Anterior</button>
          <span>Página {filtros.pagina} de {paginas}</span>
          <button type="button" disabled={filtros.pagina >= paginas} onClick={() => filtrar({ pagina: filtros.pagina + 1 })}>Próxima</button>
        </nav>
      )}

      {editando && (
        <dialog ref={(d) => { if (d && !d.open) d.showModal() }} onClose={() => { setEditando(null); setErro('') }}>
          <form className="caderneta" onSubmit={(e) => salvar(e, editando.id)}>
            <h2>Editar tarefa</h2>
            <label>Título<input name="titulo" required maxLength={120} defaultValue={editando.titulo} /></label>
            <label>Descrição<textarea name="descricao" required maxLength={500} rows={4} defaultValue={editando.descricao} /></label>
            <label>Tags, separadas por vírgula<input name="tags" defaultValue={editando.tags.join(', ')} /></label>
            {erro && <p className="erro" role="alert">{erro}</p>}
            <button type="submit" className="principal">Salvar tarefa</button>
            <button type="button" className="elo" onClick={() => { setEditando(null); setErro('') }}>Cancelar</button>
          </form>
        </dialog>
      )}
    </main>
  )
}
