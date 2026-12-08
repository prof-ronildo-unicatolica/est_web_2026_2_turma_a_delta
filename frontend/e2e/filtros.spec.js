import { test, expect } from '@playwright/test';

test('Filtros: usuário aplica e limpa filtros de hospedagem', async ({ page }) => {
  await page.goto('/');

  await expect(page.locator('#cidade')).toBeVisible();
  await expect(page.locator('#estrelas')).toBeVisible();

  await page.locator('#cidade').selectOption({ label: 'Fortaleza - CE' });
  await page.locator('#estrelas').selectOption('4');

  await page.getByRole('button', { name: 'Buscar hotéis' }).click();

  await expect(page).toHaveURL(/cidade=.*estrelas=4/);

  await expect(
    page.getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
  ).toBeVisible();

  await page.getByRole('button', { name: 'Limpar', exact: true }).click();

  await expect(page.locator('#cidade')).toHaveValue('');
  await expect(page.locator('#estrelas')).toHaveValue('');
  await expect(page).toHaveURL('http://localhost:5173/');

  await expect(
    page.getByText('Explore nossas opções de hospedagem e escolha seu próximo destino.')
  ).toBeVisible();
});
