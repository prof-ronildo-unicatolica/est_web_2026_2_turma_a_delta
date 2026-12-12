import { test, expect } from '@playwright/test';

test('Checkout: usuário configura hospedagem e visualiza orçamento', async ({ page, request }) => {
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
  checkin.setDate(checkin.getDate() + 10);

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
});
