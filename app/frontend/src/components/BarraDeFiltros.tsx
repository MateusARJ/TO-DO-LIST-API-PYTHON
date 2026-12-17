import type { RefObject } from 'react'
import type { Filtros } from '../types/domain'

const ABAS = [['', 'Todas'], ['false', 'A fazer'], ['true', 'Feitas']] as const

type Props = {
  filtros: Filtros
  campoBusca: RefObject<HTMLInputElement | null>
  filtrar: (parte: Partial<Filtros>) => void
  aoLimpar: () => void
}

export function BarraDeFiltros({ filtros, campoBusca, filtrar, aoLimpar }: Props) {
  const filtrando = temFiltro(filtros)

  return (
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
        <input ref={campoBusca} type="search" value={filtros.titulo} onChange={(e) => filtrar({ titulo: e.target.value })} />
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
      {filtrando && <button type="button" onClick={aoLimpar}>Limpar filtros</button>}
    </section>
  )
}

export const temFiltro = (f: Filtros) =>
  Boolean(f.concluida || f.titulo || f.tag || f.data_inicio || f.data_fim)
