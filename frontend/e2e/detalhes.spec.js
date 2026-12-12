import { test, expect } from '@playwright/test';

test('Detalhes: usuário consulta hotel, comodidades e quartos', async ({ page, request }) => {
  const hoteisResponse = await request.get('http://localhost:8000/api/v1/hoteis');
  expect(hoteisResponse.status()).toBe(200);
  const hoteis = await hoteisResponse.json();

  const hotel = hoteis.find(item => item.nome === 'Hotel Beira-Mar Fortaleza');
  expect(hotel).toBeTruthy();

  const quartosResponsePromise = page.waitForResponse(response =>
    response.url().includes('/api/v1/quartos') &&
    response.request().method() === 'GET'
  );

  await page.goto(`/hoteis/${hotel.id}`);

  await expect(
    page.getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
  ).toBeVisible();

  await expect(
    page.getByRole('heading', { name: 'Comodidades' })
  ).toBeVisible();

  await expect(
    page.getByRole('heading', { name: 'Quartos' })
  ).toBeVisible();

  const quartosResponse = await quartosResponsePromise;
  expect(quartosResponse.status()).toBe(200);

  await expect(
    page.getByRole('heading', { name: /^Quarto 101/ })
  ).toBeVisible();

  await expect(
    page.getByRole('link', { name: 'Reservar' }).first()
  ).toBeVisible();
});
