import { test, expect } from '@playwright/test';

test('Login: usuário existente acessa sua conta', async ({ page, request }) => {
  const identificador = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const nome = 'Usuário E2E Login';
  const email = `e2e.login.${identificador}@example.com`;
  const senha = process.env.E2E_LOGIN_PASSWORD || 'TesteE2e2026!';

  const cadastroResponse = await request.post(
    'http://localhost:8000/api/v1/auth/register',
    {
      data: { nome, email, senha }
    }
  );

  expect(cadastroResponse.status()).toBe(201);

  await page.goto('/login');

  await expect(
    page.getByRole('heading', { name: 'Acesse sua conta' })
  ).toBeVisible();

  await page.getByLabel('E-mail').fill(email);
  await page.getByLabel('Senha', { exact: true }).fill(senha);

  const loginResponsePromise = page.waitForResponse(response =>
    response.url().includes('/api/v1/auth/login') &&
    response.request().method() === 'POST'
  );

  const usuarioResponsePromise = page.waitForResponse(response =>
    response.url().includes('/api/v1/auth/me') &&
    response.request().method() === 'GET'
  );

  await page.getByRole('button', {
    name: 'Entrar na minha conta'
  }).click();

  const loginResponse = await loginResponsePromise;
  expect(loginResponse.status()).toBe(200);

  const loginData = await loginResponse.json();
  expect(loginData.access_token).toBeTruthy();

  const usuarioResponse = await usuarioResponsePromise;
  expect(usuarioResponse.ok()).toBeTruthy();

  const usuario = await usuarioResponse.json();
  expect(usuario.email).toBe(email);
  expect(usuario.is_admin).toBe(false);

  await expect(page).toHaveURL('http://localhost:5173/');
});
