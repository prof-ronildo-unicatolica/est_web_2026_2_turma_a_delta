import { test, expect } from '@playwright/test';

test('Pesquisa: usuário encontra hotéis por cidade e categoria', async ({ page, request }) => {
  const cidadesResponse = await request.get('http://localhost:8000/api/v1/cidades');
  expect(cidadesResponse.status()).toBe(200);
  const cidades = await cidadesResponse.json();

  const cidade = cidades.find(
    item => item.nome === 'Fortaleza' && item.estado === 'CE'
  );
  expect(cidade).toBeTruthy();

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
      url.searchParams.get('cidade_id') === cidade.id &&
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
