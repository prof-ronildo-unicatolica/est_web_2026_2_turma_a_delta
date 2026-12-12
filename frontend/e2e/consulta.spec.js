import { test, expect } from '@playwright/test';

test('Consulta: usuário visualiza suas reservas e filtra por status', async ({ page, request }) => {
  const identificador = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const email = `e2e.consulta.${identificador}@example.com`;
  const senha = process.env.E2E_LOGIN_PASSWORD || 'TesteE2e2026!';

  const cadastroResponse = await request.post(
    'http://localhost:8000/api/v1/auth/register',
    {
      data: {
        nome: 'Usuário E2E Consulta',
        email,
        senha
      }
    }
  );

  expect(cadastroResponse.status()).toBe(201);

  const loginResponse = await request.post(
    'http://localhost:8000/api/v1/auth/login',
    {
      data: { email, senha }
    }
  );

  expect(loginResponse.status()).toBe(200);
  const loginData = await loginResponse.json();
  expect(loginData.access_token).toBeTruthy();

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

  const checkin = new Date();
  checkin.setDate(checkin.getDate() + 10 + Math.floor(Math.random() * 300));

  const checkout = new Date(checkin);
  checkout.setDate(checkout.getDate() + 2);

  const formatarData = data => {
    const ano = data.getFullYear();
    const mes = String(data.getMonth() + 1).padStart(2, '0');
    const dia = String(data.getDate()).padStart(2, '0');
    return `${ano}-${mes}-${dia}`;
  };

  const reservaResponse = await request.post(
    'http://localhost:8000/api/v1/reservas',
    {
      headers: {
        Authorization: `Bearer ${loginData.access_token}`
      },
      data: {
        quarto_id: quarto.id,
        data_checkin: formatarData(checkin),
        data_checkout: formatarData(checkout),
        quantidade_adultos: 2,
        quantidade_criancas: 0,
        quantidade_bebes: 0,
        early_checkin: false,
        late_checkout: false,
        necessita_berco: false,
        tarifa_tipo: 'Nao Reembolsavel'
      }
    }
  );

  expect(reservaResponse.status()).toBe(201);
  const reservaCriada = await reservaResponse.json();
  expect(reservaCriada.id).toBeTruthy();

  await expect.poll(
    async () => {
      const statusResponse = await request.get(
        `http://localhost:8000/api/v1/reservas/${reservaCriada.id}`,
        {
          headers: {
            Authorization: `Bearer ${loginData.access_token}`
          }
        }
      );

      if (!statusResponse.ok()) return 'Indisponível';

      const reservaAtual = await statusResponse.json();
      return reservaAtual.status;
    },
    {
      timeout: 45000,
      intervals: [500, 1000, 2000, 3000]
    }
  ).toBe('Confirmada');

  await page.goto('/login');
  await page.getByLabel('E-mail').fill(email);
  await page.getByLabel('Senha', { exact: true }).fill(senha);

  await page.getByRole('button', {
    name: 'Entrar na minha conta'
  }).click();

  await expect(page).toHaveURL('http://localhost:5173/');

  await page.getByRole('link', { name: 'Minhas reservas' }).click();

  await expect(
    page.getByRole('heading', { name: 'Minhas reservas' })
  ).toBeVisible();

  const cartaoReserva = page.locator('.reserva-card').filter({
    hasText: reservaCriada.id.slice(0, 8)
  });

  await expect(page.locator('.reserva-card')).toHaveCount(1);
  await expect(cartaoReserva).toContainText('Não reembolsável');
  await expect(cartaoReserva).toContainText('779,80');

  await page.getByRole('button', { name: 'Confirmada' }).click();
  await expect(page.locator('.reserva-card')).toHaveCount(1);

  await page.getByRole('button', { name: 'Pendente' }).click();
  await expect(page.getByText('Nenhuma reserva pendente.')).toBeVisible();

  await page.getByRole('button', { name: 'Cancelada' }).click();
  await expect(page.getByText('Nenhuma reserva cancelada.')).toBeVisible();

  await page.getByRole('button', { name: 'Todas' }).click();
  await expect(page.locator('.reserva-card')).toHaveCount(1);
});
