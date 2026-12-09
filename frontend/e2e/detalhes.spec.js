import { test, expect } from '@playwright/test';

test('Detalhes: usuário consulta hotel, comodidades e quartos', async ({ page }) => {
  const hotelId = '01a25c0a-198d-7c70-9783-15e4c1c783b3';

  const quartosResponsePromise = page.waitForResponse(response =>
    response.url().includes('/api/v1/quartos') &&
    response.request().method() === 'GET'
  );

  await page.goto(`/hoteis/${hotelId}`);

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
