import { test, expect } from '@playwright/test';

test('Administração: cliente não autorizado é bloqueado na interface e na API', async ({ page, request }) => {
  const identificador = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const nome = 'Usuário E2E Administração';
  const email = `e2e.admin.${identificador}@example.com`;
  const senha = process.env.E2E_LOGIN_PASSWORD || 'TesteE2e2026!';

  const cadastroResponse = await request.post(
    'http://localhost:8000/api/v1/auth/register',
    {
      data: { nome, email, senha }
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

  const usuarioResponse = await request.post(
    'http://localhost:8000/api/v1/auth/login',
    {
      data: { email, senha }
    }
  );

  expect(usuarioResponse.status()).toBe(200);

  const loginData = await usuarioResponse.json();
  expect(loginData.access_token).toBeTruthy();

  const verificacaoResponse = await request.get(
    'http://localhost:8000/api/v1/auth/admin/verificacao',
    {
      headers: {
        Authorization: `Bearer ${loginData.access_token}`
      }
    }
  );

  expect(verificacaoResponse.status()).toBe(403);

  await page.goto('/admin');

  await expect(
    page.getByRole('heading', {
      name: 'Acesso restrito a administradores'
    })
  ).toBeVisible();

  await expect(page.getByText('403', { exact: true })).toBeVisible();

  await expect(
    page.getByText('Sua conta de cliente não tem permissão para abrir esta área.')
  ).toBeVisible();
});
