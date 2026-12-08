import test from 'node:test'
import assert from 'node:assert/strict'
import { validarDatasBusca } from '../src/utils/searchValidation.js'

const hoje = '2026-12-08'

test('aceita período de hospedagem válido', () => {
  assert.equal(
    validarDatasBusca(
      { checkin: '2026-12-10', checkout: '2026-12-15' },
      hoje,
    ),
    '',
  )
})

test('rejeita check-in anterior à data atual', () => {
  assert.equal(
    validarDatasBusca(
      { checkin: '2026-12-07', checkout: '2026-12-10' },
      hoje,
    ),
    'A data de entrada não pode ser anterior a hoje.',
  )
})

test('rejeita checkout igual ao check-in', () => {
  assert.equal(
    validarDatasBusca(
      { checkin: '2026-12-10', checkout: '2026-12-10' },
      hoje,
    ),
    'A data de saída deve ser posterior à entrada.',
  )
})

test('rejeita checkout anterior ao check-in', () => {
  assert.equal(
    validarDatasBusca(
      { checkin: '2026-12-12', checkout: '2026-12-10' },
      hoje,
    ),
    'A data de saída deve ser posterior à entrada.',
  )
})

test('rejeita check-in sem checkout', () => {
  assert.equal(
    validarDatasBusca(
      { checkin: '2026-12-10', checkout: '' },
      hoje,
    ),
    'Informe a data de saída.',
  )
})

test('rejeita checkout sem check-in', () => {
  assert.equal(
    validarDatasBusca(
      { checkin: '', checkout: '2026-12-10' },
      hoje,
    ),
    'Informe a data de entrada.',
  )
})

test('aceita pesquisa sem datas', () => {
  assert.equal(
    validarDatasBusca({ checkin: '', checkout: '' }, hoje),
    '',
  )
})
