import test from 'node:test'
import assert from 'node:assert/strict'
import { validarEmail } from '../src/utils/authValidation.js'

test('aceita e-mail válido com espaços externos', () => {
  assert.equal(validarEmail('  pessoa@exemplo.com  '), '')
})

test('rejeita e-mail sem arroba', () => {
  assert.equal(validarEmail('pessoaexemplo.com'), 'E-mail inválido.')
})

test('rejeita e-mail com mais de um arroba', () => {
  assert.equal(validarEmail('pessoa@@exemplo.com'), 'E-mail inválido.')
})

test('rejeita domínio sem ponto', () => {
  assert.equal(validarEmail('pessoa@exemplo'), 'E-mail inválido.')
})

test('rejeita domínio com ponto no início ou no final', () => {
  assert.equal(validarEmail('pessoa@.com'), 'E-mail inválido.')
  assert.equal(validarEmail('pessoa@exemplo.'), 'E-mail inválido.')
})

test('rejeita espaços internos', () => {
  assert.equal(validarEmail('pessoa nome@exemplo.com'), 'E-mail inválido.')
  assert.equal(validarEmail('pessoa@exemplo .com'), 'E-mail inválido.')
})

test('rejeita entradas extensas sem custo de backtracking', () => {
  const entrada = `${'a'.repeat(100000)}@${'b'.repeat(100000)}`
  assert.equal(validarEmail(entrada), 'E-mail inválido.')
})
