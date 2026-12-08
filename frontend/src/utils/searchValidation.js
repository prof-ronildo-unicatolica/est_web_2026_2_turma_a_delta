export function validarDatasBusca(form, hoje) {
  if (form.checkin && !form.checkout) {
    return 'Informe a data de saída.'
  }

  if (!form.checkin && form.checkout) {
    return 'Informe a data de entrada.'
  }

  if (form.checkin && form.checkin < hoje) {
    return 'A data de entrada não pode ser anterior a hoje.'
  }

  if (form.checkin && form.checkout && form.checkout <= form.checkin) {
    return 'A data de saída deve ser posterior à entrada.'
  }

  return ''
}
