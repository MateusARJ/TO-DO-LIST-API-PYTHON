import { useState, type FormEvent } from 'react'
import { criarConta, entrar } from '../services/api'
import type { Tarefa } from '../types/domain'
import { Folheto } from './Folheto'

const exemplo = (id: number, titulo: string, descricao: string, tag: string): Tarefa => ({
  id, titulo, descricao, tags: [tag], concluida: false,
  data_criacao: new Date().toISOString(), data_atualizacao: new Date().toISOString(),
})

const EXEMPLOS = [
  exemplo(4, 'Estudar FastAPI', 'Rever rotas e dependências.', 'faculdade'),
  exemplo(1, 'Comprar café', 'O pacote acabou ontem.', 'casa'),
  exemplo(2, 'Regar as plantas', 'Antes do sol esquentar.', 'casa'),
]

export function Entrada({ aoEntrar }: { aoEntrar: (token: string) => void }) {
  const [novo, setNovo] = useState(false)
  const [erro, setErro] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [exemplos, setExemplos] = useState(EXEMPLOS)

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    const dados = new FormData(evento.currentTarget)
    const [nome, email, senha] = ['nome', 'email', 'senha'].map((c) => String(dados.get(c) ?? ''))
    setErro('')
    setEnviando(true)
    try {
      if (novo) await criarConta(nome, email, senha)
      aoEntrar(await entrar(email, senha))
    } catch (e) {
      setErro((e as Error).message)
      setEnviando(false)
    }
  }

  const carimbar = (id: number) =>
    setExemplos((lista) => lista.map((t) => (t.id === id ? { ...t, concluida: !t.concluida } : t)))

  return (
    <main className="entrada">
      <header>
        <h1>Varal de tarefas</h1>
        <p>Pendure o que precisa fazer e carimbe quando terminar. Experimente no varal de exemplo.</p>
      </header>

      <ul className="varal" aria-label="Varal de exemplo">
        {exemplos.map((t, i) => (
          <Folheto key={t.id} tarefa={t} ordem={i} aoCarimbar={() => carimbar(t.id)} />
        ))}
      </ul>

      <form className="caderneta" onSubmit={enviar}>
        <h2>{novo ? 'Criar conta' : 'Entrar'}</h2>
        {novo && (
          <label>
            Nome
            <input name="nome" required maxLength={100} autoComplete="name" />
          </label>
        )}
        <label>
          E-mail
          <input name="email" type="email" required autoComplete="email" />
        </label>
        <label>
          {novo ? 'Senha, com 8 caracteres ou mais' : 'Senha'}
          <input
            name="senha" type="password" required maxLength={128}
            minLength={novo ? 8 : undefined}
            autoComplete={novo ? 'new-password' : 'current-password'}
          />
        </label>
        {erro && <p className="erro" role="alert">{erro}</p>}
        <button type="submit" className="principal" disabled={enviando}>
          {enviando ? 'Aguarde…' : novo ? 'Criar conta' : 'Entrar'}
        </button>
        <button type="button" className="elo" onClick={() => { setNovo(!novo); setErro('') }}>
          {novo ? 'Já tenho conta' : 'Criar uma conta'}
        </button>
      </form>
    </main>
  )
}
