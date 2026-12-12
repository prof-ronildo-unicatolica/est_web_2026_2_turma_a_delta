import { test, expect } from '@playwright/test';

test('Cancelamento: usuário cancela uma reserva não reembolsável', async ({ page, request }) => {
  const identificador = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const email = `e2e.checkout.${identificador}@example.com`;
  const senha = process.env.E2E_LOGIN_PASSWORD || 'TesteE2e2026!';

  const cadastroResponse = await request.post(
    'http://localhost:8000/api/v1/auth/register',
    {
      data: {
        nome: 'Usuário E2E Checkout',
        email,
        senha
      }
    }
  );

  expect(cadastroResponse.status()).toBe(201);

  await page.goto('/login');
  await page.getByLabel('E-mail').fill(email);
  await page.getByLabel('Senha', { exact: true }).fill(senha);

  await page.getByRole('button', {
    name: 'Entrar na minha conta'
  }).click();

  await expect(page).toHaveURL('http://localhost:5173/');

  const hoteisResponse = await request.get('http://localhost:8000/api/v1/hoteis');
  expect(hoteisResponse.status()).toBe(200);
  const hoteis = await hoteisResponse.json();

  const hotel = hoteis.find(item => item.nome === 'Hotel Beira-Mar Fortaleza');
  expect(hotel).toBeTruthy();

  const quartosResponse = await request.get('http://localhost:8000/api/v1/quartos');
  expect(quartosResponse.status()).toBe(200);
  const quartos = await quartosResponse.json();

  const quarto = quartos.find(
    item => item.hotel_id === hotel.id && item.numero === '101'
  );
  expect(quarto).toBeTruthy();

  const hotelId = hotel.id;
  const quartoId = quarto.id;

  await page.goto(`/checkout?hotel=${hotelId}&quarto=${quartoId}`);

  await expect(
    page.getByRole('heading', { name: 'Finalizar reserva' })
  ).toBeVisible();

  await expect(
    page.getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
  ).toBeVisible();

  await expect(page.getByText('Quarto 101, Casal')).toBeVisible();

  const botaoConfirmar = page.getByRole('button', {
    name: 'Confirmar e pagar'
  });

  await expect(botaoConfirmar).toBeDisabled();

  const hoje = new Date();
  const checkin = new Date(hoje);
  checkin.setDate(checkin.getDate() + 10 + Math.floor(Math.random() * 300));

  const checkout = new Date(checkin);
  checkout.setDate(checkout.getDate() + 2);

  const formatarData = data => {
    const ano = data.getFullYear();
    const mes = String(data.getMonth() + 1).padStart(2, '0');
    const dia = String(data.getDate()).padStart(2, '0');
    return `${ano}-${mes}-${dia}`;
  };

  await page.locator('#c-checkin').fill(formatarData(checkin));
  await page.locator('#c-checkout').fill(formatarData(checkout));

  await expect(page.getByText('Total estimado')).toBeVisible();
  await expect(page.locator('.price-total strong')).toContainText('779,80');

  const aumentarAdultos = page.getByRole('button', { name: 'Aumentar Adultos' });
  const diminuirAdultos = page.getByRole('button', { name: 'Diminuir Adultos' });

  await expect(aumentarAdultos).toBeDisabled();
  await diminuirAdultos.click();
  await expect(page.locator('#c-adultos')).toHaveValue('1');
  await expect(aumentarAdultos).toBeEnabled();
  await aumentarAdultos.click();
  await expect(page.locator('#c-adultos')).toHaveValue('2');
  await expect(aumentarAdultos).toBeDisabled();
  await expect(botaoConfirmar).toBeEnabled();

  await page.locator('#t-nao').check();
  await expect(page.locator('#t-nao')).toBeChecked();

  await expect(botaoConfirmar).toBeEnabled();
  const respostaReservaPromise = page.waitForResponse(response => response.url().includes("/api/v1/reservas") && response.request().method() === "POST");
  await botaoConfirmar.click();
  const respostaReserva = await respostaReservaPromise;
  expect(respostaReserva.status()).toBe(201);
  const reservaCriada = await respostaReserva.json();
  expect(reservaCriada.id).toBeTruthy();
  expect(reservaCriada.quarto_id).toBe(quartoId);
  expect(reservaCriada.data_checkin).toBe(formatarData(checkin));
  expect(reservaCriada.data_checkout).toBe(formatarData(checkout));
  expect(Number(reservaCriada.valor_total)).toBe(779.8);
  expect(["Pendente", "Confirmada"]).toContain(reservaCriada.status);
  await expect(page).toHaveURL(new RegExp(`/reservas/${reservaCriada.id}$`));
  await expect(page.getByRole("heading", { name: "Reserva confirmada" })).toBeVisible({ timeout: 45000 });
  await expect(page.locator(".voucher")).toContainText(reservaCriada.id);
  await expect(page.locator(".voucher")).toContainText("Hotel Beira-Mar Fortaleza");

  await page.goto('/minhas-reservas');

  await expect(
    page.getByRole('heading', { name: 'Minhas reservas' })
  ).toBeVisible();

  const cartaoReserva = page.locator('.reserva-card');
  await expect(cartaoReserva).toHaveCount(1);
  await expect(cartaoReserva).toContainText('Confirmada', { timeout: 45000 });

  await page.getByRole('button', { name: 'Cancelar reserva' }).click();

  const modal = page.getByRole('dialog', { name: 'Cancelar reserva' });
  await expect(modal).toBeVisible();

  const respostaCancelamentoPromise = page.waitForResponse(
    response =>
      response.url().includes(`/api/v1/reservas/${reservaCriada.id}/cancelar`) &&
      response.request().method() === 'PATCH'
  );

  await modal.getByRole('button', { name: 'Confirmar cancelamento' }).click();

  const respostaCancelamento = await respostaCancelamentoPromise;
  expect(respostaCancelamento.status()).toBe(200);

  const reservaCancelada = await respostaCancelamento.json();
  expect(reservaCancelada.status).toBe('Cancelada');
  expect(Number(reservaCancelada.valor_multa_cancelamento)).toBe(779.8);

  await expect(cartaoReserva).toContainText('Cancelada');
  await expect(cartaoReserva).toContainText('779,80');
});
