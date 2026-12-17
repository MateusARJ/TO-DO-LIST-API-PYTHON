export type Tarefa = {
  id: number
  titulo: string
  descricao: string
  concluida: boolean
  tags: string[]
  data_criacao: string
  data_atualizacao: string
}
export type Pagina = { pagina: number; limite: number; total: number; tarefas: Tarefa[] }
export type Usuario = { id: number; nome: string; email: string }
export type Dados = Pick<Tarefa, 'titulo' | 'descricao' | 'tags'>
export type Filtros = {
  concluida: '' | 'true' | 'false'
  titulo: string
  tag: string
  ordem: 'data_criacao:desc' | 'data_criacao:asc' | 'titulo:asc' | 'data_atualizacao:desc'
  data_inicio: string
  data_fim: string
  pagina: number
}
