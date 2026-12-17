import { describe, expect, it } from 'vitest'
import { consulta, FILTROS_INICIAIS, lerTags, mensagemDeErro } from './api'

describe('consulta', () => {
  it('só envia os filtros preenchidos', () => {
    const p = new URLSearchParams(consulta({ ...FILTROS_INICIAIS, titulo: '  ', tag: 'ifpi' }))
    expect(p.has('titulo')).toBe(false)
    expect(p.has('concluida')).toBe(false)
    expect(p.get('tag')).toBe('ifpi')
    expect(p.get('ordenar_por')).toBe('data_criacao')
    expect(p.get('ordem')).toBe('desc')
  })
})

describe('mensagemDeErro', () => {
  it('usa o texto da API quando há', () => {
    expect(mensagemDeErro(409, { detail: 'E-mail já cadastrado' })).toBe('E-mail já cadastrado')
  })
  it('traduz o 422 do Pydantic', () => {
    const corpo = { detail: [{ loc: ['body', 'senha'], type: 'string_too_short', ctx: { min_length: 8 } }] }
    expect(mensagemDeErro(422, corpo)).toBe('Senha: use pelo menos 8 caracteres.')
  })
})

describe('lerTags', () => {
  it('separa por vírgula e tira repetidas e vazias', () => {
    expect(lerTags(' a, b,,a ')).toEqual(['a', 'b'])
  })
})
