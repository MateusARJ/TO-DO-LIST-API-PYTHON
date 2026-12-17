import type { FormEvent } from 'react'
import { lerDados } from '../services/formulario'
import type { Dados, Tarefa } from '../types/domain'

type Props = {
  tarefa: Tarefa
  erro: string
  aoSalvar: (dados: Dados) => void
  aoFechar: () => void
}

export function EditarDialog({ tarefa, erro, aoSalvar, aoFechar }: Props) {
  function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    aoSalvar(lerDados(evento.currentTarget))
  }

  return (
    <dialog ref={(d) => { if (d && !d.open) d.showModal() }} onClose={aoFechar}>
      <form className="caderneta" onSubmit={enviar}>
        <h2>Editar tarefa</h2>
        <label>Título<input name="titulo" required maxLength={120} defaultValue={tarefa.titulo} /></label>
        <label>Descrição<textarea name="descricao" required maxLength={500} rows={4} defaultValue={tarefa.descricao} /></label>
        <label>Tags, separadas por vírgula<input name="tags" defaultValue={tarefa.tags.join(', ')} /></label>
        {erro && <p className="erro" role="alert">{erro}</p>}
        <button type="submit" className="principal">Salvar tarefa</button>
        <button type="button" className="elo" onClick={aoFechar}>Cancelar</button>
      </form>
    </dialog>
  )
}
