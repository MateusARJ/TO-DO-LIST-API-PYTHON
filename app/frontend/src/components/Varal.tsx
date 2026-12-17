import { useMemo, useRef, useState } from 'react'
import { useAtalhos } from '../hooks/useAtalhos'
import { useTarefas } from '../hooks/useTarefas'
import type { Dados, Tarefa } from '../types/domain'
import { BarraDeFiltros, temFiltro } from './BarraDeFiltros'
import { EditarDialog } from './EditarDialog'
import { Folheto } from './Folheto'
import { NovaTarefaForm } from './NovaTarefaForm'

export function Varal({ token, sair }: { token: string; sair: () => void }) {
  const { api, nome, filtros, filtrar, limparFiltros, pagina, placar, erro, setErro, aviso, carregar, agir } =
    useTarefas(token, sair)
  const [editando, setEditando] = useState<Tarefa | null>(null)
  const campoTitulo = useRef<HTMLInputElement>(null)
  const campoBusca = useRef<HTMLInputElement>(null)
  useAtalhos(useMemo(() => ({ n: campoTitulo, '/': campoBusca }), []))

  function fecharEdicao() {
    setEditando(null)
    setErro('')
  }

  async function salvar(id: number, dados: Dados) {
    if (await agir(() => api.alterar(id, dados), 'Tarefa salva')) setEditando(null)
  }

  const paginas = pagina ? Math.max(1, Math.ceil(pagina.total / pagina.limite)) : 1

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

      <NovaTarefaForm
        campoTitulo={campoTitulo}
        aoPendurar={(dados) => agir(() => api.criar(dados), 'Tarefa pendurada')}
      />
      <BarraDeFiltros filtros={filtros} campoBusca={campoBusca} filtrar={filtrar} aoLimpar={limparFiltros} />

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
          {temFiltro(filtros) ? 'Nenhuma tarefa com esses filtros.' : 'O varal está vazio. Aperte N e pendure a primeira.'}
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
        <EditarDialog
          tarefa={editando}
          erro={erro}
          aoSalvar={(dados) => void salvar(editando.id, dados)}
          aoFechar={fecharEdicao}
        />
      )}
    </main>
  )
}
