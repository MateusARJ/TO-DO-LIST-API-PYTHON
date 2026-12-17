export const API_URL = (import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000').replace(/\/$/, '')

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

export const FILTROS_INICIAIS: Filtros = {
  concluida: '', titulo: '', tag: '', ordem: 'data_criacao:desc',
  data_inicio: '', data_fim: '', pagina: 1,
}

export class ErroApi extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

const CAMPOS: Record<string, string> = {
  titulo: 'Título', descricao: 'Descrição', tags: 'Tags', nome: 'Nome',
  email: 'E-mail', senha: 'Senha',
}

type Detalhe = { loc: (string | number)[]; type: string; ctx?: Record<string, number> }

/** Transforma o corpo de erro do FastAPI em uma frase para a pessoa. */
export function mensagemDeErro(status: number, corpo: unknown): string {
  const detail = (corpo as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length > 0) {
    const [erro] = detail as Detalhe[]
    const campo = [...erro.loc].reverse().find((p) => typeof p === 'string' && p in CAMPOS)
    const nome = campo ? CAMPOS[campo] : 'Um campo'
    if (erro.type === 'string_too_short') return `${nome}: use pelo menos ${erro.ctx?.min_length} caracteres.`
    if (erro.type === 'string_too_long') return `${nome}: use no máximo ${erro.ctx?.max_length} caracteres.`
    if (erro.type === 'too_long') return `${nome}: use no máximo ${erro.ctx?.max_length} itens.`
    return `${nome}: valor inválido.`
  }
  return `A API respondeu com o erro ${status}. Tente de novo.`
}

/** A API recusa parâmetros vazios ou desconhecidos: só vai o que foi preenchido. */
export function consulta(f: Filtros, limite = 12): string {
  const [ordenar_por, ordem] = f.ordem.split(':')
  const p = new URLSearchParams({ ordenar_por, ordem, pagina: String(f.pagina), limite: String(limite) })
  for (const chave of ['concluida', 'titulo', 'tag', 'data_inicio', 'data_fim'] as const) {
    const valor = f[chave].trim()
    if (valor) p.set(chave, valor)
  }
  return p.toString()
}

async function pedir<T>(caminho: string, token: string | null, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (typeof init.body === 'string') headers.set('Content-Type', 'application/json')
  let resposta: Response
  try {
    resposta = await fetch(API_URL + caminho, { ...init, headers })
  } catch {
    throw new ErroApi('Não foi possível falar com a API. Confira sua conexão.', 0)
  }
  const corpo = resposta.status === 204 ? null : await resposta.json().catch(() => null)
  if (!resposta.ok) throw new ErroApi(mensagemDeErro(resposta.status, corpo), resposta.status)
  return corpo as T
}

const json = (method: string, dados: unknown): RequestInit => ({ method, body: JSON.stringify(dados) })

export async function entrar(email: string, senha: string): Promise<string> {
  const body = new URLSearchParams({ username: email, password: senha })
  const r = await pedir<{ access_token: string }>('/auth/token', null, { method: 'POST', body })
  return r.access_token
}

export const criarConta = (nome: string, email: string, senha: string) =>
  pedir<Usuario>('/usuarios/', null, json('POST', { nome, email, senha }))

export const criarApi = (token: string) => ({
  perfil: () => pedir<Usuario>('/usuarios/me', token),
  listar: (f: Filtros, limite?: number) => pedir<Pagina>(`/tarefas/?${consulta(f, limite)}`, token),
  criar: (d: Dados) => pedir<Tarefa>('/tarefas/', token, json('POST', d)),
  alterar: (id: number, d: Partial<Tarefa>) => pedir<Tarefa>(`/tarefas/${id}`, token, json('PATCH', d)),
  excluir: (id: number) => pedir<null>(`/tarefas/${id}`, token, { method: 'DELETE' }),
})

export const lerTags = (texto: string) =>
  [...new Set(texto.split(',').map((t) => t.trim()).filter(Boolean))]
