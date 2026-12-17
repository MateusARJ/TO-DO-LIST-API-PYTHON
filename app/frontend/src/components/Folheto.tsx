import { useState, type CSSProperties } from 'react'
import type { Tarefa } from '../types/domain'

const PAPEIS = ['amarelo', 'rosa', 'verde', 'azul']

type Props = {
  tarefa: Tarefa
  ordem: number
  aoCarimbar: () => void
  aoEditar?: () => void
  aoExcluir?: () => void
  aoFiltrarTag?: (tag: string) => void
}

export function Folheto({ tarefa, ordem, aoCarimbar, aoEditar, aoExcluir, aoFiltrarTag }: Props) {
  const [confirmando, setConfirmando] = useState(false)
  // Papel e inclinação saem do id: cada folheto mantém os seus entre as buscas.
  const estilo = {
    '--giro': `${((tarefa.id * 37) % 7) - 3}deg`,
    '--atraso': `${ordem * 45}ms`,
  } as CSSProperties
  const classe = `folheto ${PAPEIS[tarefa.id % PAPEIS.length]}${tarefa.concluida ? ' feito' : ''}`

  return (
    <li className={classe} style={estilo}>
      <span className="pregador" aria-hidden="true" />
      <article>
        <h3>{tarefa.titulo}</h3>
        <p>{tarefa.descricao}</p>
        {tarefa.tags.length > 0 && (
          <ul className="tags">
            {tarefa.tags.map((tag) => (
              <li key={tag}>
                {aoFiltrarTag ? (
                  <button type="button" onClick={() => aoFiltrarTag(tag)} title={`Ver só "${tag}"`}>{tag}</button>
                ) : (
                  <span>{tag}</span>
                )}
              </li>
            ))}
          </ul>
        )}
        <time dateTime={tarefa.data_criacao}>
          Pendurada em {new Date(tarefa.data_criacao).toLocaleDateString('pt-BR')}
        </time>
        {tarefa.concluida && <strong className="carimbo">Feito</strong>}
        <div className="acoes">
          <button type="button" className="principal" onClick={aoCarimbar}>
            {tarefa.concluida ? 'Reabrir' : 'Carimbar feito'}
          </button>
          {aoEditar && <button type="button" onClick={aoEditar}>Editar</button>}
          {aoExcluir && (
            <button
              type="button"
              className={confirmando ? 'perigo' : ''}
              onClick={() => (confirmando ? aoExcluir() : setConfirmando(true))}
              onBlur={() => setConfirmando(false)}
            >
              {confirmando ? 'Confirmar exclusão' : 'Excluir'}
            </button>
          )}
        </div>
      </article>
    </li>
  )
}
