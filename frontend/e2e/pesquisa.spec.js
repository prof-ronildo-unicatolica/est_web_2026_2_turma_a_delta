import { test, expect } from '@playwright/test';

test('Pesquisa: usuário encontra hotéis por cidade e categoria', async ({ page }) => {
  await page.goto('/');

  await expect(page.locator('#cidade')).toBeVisible();
  await expect(page.locator('#estrelas')).toBeVisible();

  await page.locator('#cidade').selectOption({ label: 'Fortaleza - CE' });
  await page.locator('#estrelas').selectOption('4');

  const pesquisaResponsePromise = page.waitForResponse(response => {
    if (
      !response.url().includes('/api/v1/hoteis') ||
      response.request().method() !== 'GET'
    ) {
      return false;
    }

    const url = new URL(response.url());

    return (
      url.searchParams.get('cidade_id') === '01a25c0a-196e-7ea0-8d21-68b6cec72e14' &&
      url.searchParams.get('estrelas_min') === '4'
    );
  });

  await page.getByRole('button', { name: 'Buscar hotéis' }).click();

  const pesquisaResponse = await pesquisaResponsePromise;
  expect(pesquisaResponse.ok()).toBeTruthy();

  await expect(
    page.getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
  ).toBeVisible();

  await expect(page).toHaveURL(/cidade=.*estrelas=4/);
});
