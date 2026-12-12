# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: detalhes.spec.js >> Detalhes: usuário consulta hotel, comodidades e quartos
- Location: e2e/detalhes.spec.js:3:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' }) with timeout 5000ms
  - waiting for getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })

```

```yaml
- navigation:
  - link "⌂ MeuCheckin":
    - /url: /
  - list:
    - listitem:
      - link "Buscar hotéis":
        - /url: /
  - link "Entrar":
    - /url: /login
  - link "Cadastrar-se":
    - /url: /login?modo=cadastro
- main:
  - alert:
    - text: Hotel não encontrado.
    - button "Tentar novamente"
  - link "Voltar para a busca":
    - /url: /
- contentinfo:
  - text: © 2026 MeuCheckin
  - status: API online
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | 
  3  | test('Detalhes: usuário consulta hotel, comodidades e quartos', async ({ page }) => {
  4  |   const hotelId = '01a25c0a-198d-7c70-9783-15e4c1c783b3';
  5  | 
  6  |   const quartosResponsePromise = page.waitForResponse(response =>
  7  |     response.url().includes('/api/v1/quartos') &&
  8  |     response.request().method() === 'GET'
  9  |   );
  10 | 
  11 |   await page.goto(`/hoteis/${hotelId}`);
  12 | 
  13 |   await expect(
  14 |     page.getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
> 15 |   ).toBeVisible();
     |     ^ Error: expect(locator).toBeVisible() failed
  16 | 
  17 |   await expect(
  18 |     page.getByRole('heading', { name: 'Comodidades' })
  19 |   ).toBeVisible();
  20 | 
  21 |   await expect(
  22 |     page.getByRole('heading', { name: 'Quartos' })
  23 |   ).toBeVisible();
  24 | 
  25 |   const quartosResponse = await quartosResponsePromise;
  26 |   expect(quartosResponse.status()).toBe(200);
  27 | 
  28 |   await expect(
  29 |     page.getByRole('heading', { name: /^Quarto 101/ })
  30 |   ).toBeVisible();
  31 | 
  32 |   await expect(
  33 |     page.getByRole('link', { name: 'Reservar' }).first()
  34 |   ).toBeVisible();
  35 | });
  36 | 
```