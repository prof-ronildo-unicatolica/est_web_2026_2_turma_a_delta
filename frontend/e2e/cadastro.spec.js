import { test, expect } from '@playwright/test';

test('Cadastro: usuário cria conta e é autenticado', async ({ page }) => {
  const identificador = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const nome = 'Usuário E2E';
  const email = `e2e.cadastro.${identificador}@example.com`;
  const senha = process.env.E2E_CADASTRO_PASSWORD || 'TesteE2e2026!';

  await page.goto('/login?modo=cadastro');

  await expect(
    page.getByRole('heading', { name: 'Crie sua conta' })
  ).toBeVisible();

  await page.getByLabel('Nome completo').fill(nome);
  await page.getByLabel('E-mail').fill(email);
  await page.getByLabel('Senha', { exact: true }).fill(senha);
  await page.getByRole('textbox', { name: 'Confirmar senha' }).fill(senha);

  const cadastroResponsePromise = page.waitForResponse(response =>
    response.url().includes('/api/v1/auth/register') &&
    response.request().method() === 'POST'
  );

  const loginResponsePromise = page.waitForResponse(response =>
    response.url().includes('/api/v1/auth/login') &&
    response.request().method() === 'POST'
  );

  const usuarioResponsePromise = page.waitForResponse(response =>
    response.url().includes('/api/v1/auth/me') &&
    response.request().method() === 'GET'
  );

  await page.getByRole('button', { name: 'Criar minha conta' }).click();

  const cadastroResponse = await cadastroResponsePromise;
  expect(cadastroResponse.status()).toBe(201);

  const usuarioCriado = await cadastroResponse.json();
  expect(usuarioCriado.email).toBe(email);
  expect(usuarioCriado.is_admin).toBe(false);

  const loginResponse = await loginResponsePromise;
  expect(loginResponse.ok()).toBeTruthy();

  const usuarioResponse = await usuarioResponsePromise;
  expect(usuarioResponse.ok()).toBeTruthy();

  const usuarioAutenticado = await usuarioResponse.json();
  expect(usuarioAutenticado.email).toBe(email);

  await expect(page).toHaveURL('http://localhost:5173/');
});
