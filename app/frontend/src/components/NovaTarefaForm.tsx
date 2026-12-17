import type { FormEvent, RefObject } from 'react'
import { lerDados } from '../services/formulario'
import type { Dados } from '../types/domain'

type Props = {
  campoTitulo: RefObject<HTMLInputElement | null>
  aoPendurar: (dados: Dados) => Promise<boolean>
}

export function NovaTarefaForm({ campoTitulo, aoPendurar }: Props) {
  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    const form = evento.currentTarget
    if (await aoPendurar(lerDados(form))) {
      form.reset()
      campoTitulo.current?.focus()
    }
  }

  return (
    <form className="compor" onSubmit={enviar} aria-label="Nova tarefa">
      <label>Título<input ref={campoTitulo} name="titulo" required maxLength={120} /></label>
      <label>Descrição<input name="descricao" required maxLength={500} /></label>
      <label>Tags, separadas por vírgula<input name="tags" /></label>
      <button type="submit" className="principal">Pendurar tarefa</button>
    </form>
  )
}
