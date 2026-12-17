import type { Dados } from '../types/domain'
import { lerTags } from './api'

export function lerDados(form: HTMLFormElement): Dados {
  const dados = new FormData(form)
  return {
    titulo: String(dados.get('titulo')),
    descricao: String(dados.get('descricao')),
    tags: lerTags(String(dados.get('tags'))),
  }
}
