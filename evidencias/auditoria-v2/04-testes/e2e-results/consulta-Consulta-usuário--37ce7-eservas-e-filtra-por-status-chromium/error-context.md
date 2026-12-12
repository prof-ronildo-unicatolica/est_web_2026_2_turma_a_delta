# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: consulta.spec.js >> Consulta: usuário visualiza suas reservas e filtra por status
- Location: e2e/consulta.spec.js:3:1

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: 201
Received: 404
```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test';
  2   | 
  3   | test('Consulta: usuário visualiza suas reservas e filtra por status', async ({ page, request }) => {
  4   |   const identificador = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  5   |   const email = `e2e.consulta.${identificador}@example.com`;
  6   |   const senha = process.env.E2E_LOGIN_PASSWORD || 'TesteE2e2026!';
  7   | 
  8   |   const cadastroResponse = await request.post(
  9   |     'http://localhost:8000/api/v1/auth/register',
  10  |     {
  11  |       data: {
  12  |         nome: 'Usuário E2E Consulta',
  13  |         email,
  14  |         senha
  15  |       }
  16  |     }
  17  |   );
  18  | 
  19  |   expect(cadastroResponse.status()).toBe(201);
  20  | 
  21  |   const loginResponse = await request.post(
  22  |     'http://localhost:8000/api/v1/auth/login',
  23  |     {
  24  |       data: { email, senha }
  25  |     }
  26  |   );
  27  | 
  28  |   expect(loginResponse.status()).toBe(200);
  29  |   const loginData = await loginResponse.json();
  30  |   expect(loginData.access_token).toBeTruthy();
  31  | 
  32  |   const quartoId = '01a25c0a-1993-728b-9536-ac33b4522022';
  33  | 
  34  |   const checkin = new Date();
  35  |   checkin.setDate(checkin.getDate() + 10 + Math.floor(Math.random() * 300));
  36  | 
  37  |   const checkout = new Date(checkin);
  38  |   checkout.setDate(checkout.getDate() + 2);
  39  | 
  40  |   const formatarData = data => {
  41  |     const ano = data.getFullYear();
  42  |     const mes = String(data.getMonth() + 1).padStart(2, '0');
  43  |     const dia = String(data.getDate()).padStart(2, '0');
  44  |     return `${ano}-${mes}-${dia}`;
  45  |   };
  46  | 
  47  |   const reservaResponse = await request.post(
  48  |     'http://localhost:8000/api/v1/reservas',
  49  |     {
  50  |       headers: {
  51  |         Authorization: `Bearer ${loginData.access_token}`
  52  |       },
  53  |       data: {
  54  |         quarto_id: quartoId,
  55  |         data_checkin: formatarData(checkin),
  56  |         data_checkout: formatarData(checkout),
  57  |         quantidade_adultos: 2,
  58  |         quantidade_criancas: 0,
  59  |         quantidade_bebes: 0,
  60  |         early_checkin: false,
  61  |         late_checkout: false,
  62  |         necessita_berco: false,
  63  |         tarifa_tipo: 'Nao Reembolsavel'
  64  |       }
  65  |     }
  66  |   );
  67  | 
> 68  |   expect(reservaResponse.status()).toBe(201);
      |                                    ^ Error: expect(received).toBe(expected) // Object.is equality
  69  |   const reservaCriada = await reservaResponse.json();
  70  |   expect(reservaCriada.id).toBeTruthy();
  71  | 
  72  |   await expect.poll(
  73  |     async () => {
  74  |       const statusResponse = await request.get(
  75  |         `http://localhost:8000/api/v1/reservas/${reservaCriada.id}`,
  76  |         {
  77  |           headers: {
  78  |             Authorization: `Bearer ${loginData.access_token}`
  79  |           }
  80  |         }
  81  |       );
  82  | 
  83  |       if (!statusResponse.ok()) return 'Indisponível';
  84  | 
  85  |       const reservaAtual = await statusResponse.json();
  86  |       return reservaAtual.status;
  87  |     },
  88  |     {
  89  |       timeout: 45000,
  90  |       intervals: [500, 1000, 2000, 3000]
  91  |     }
  92  |   ).toBe('Confirmada');
  93  | 
  94  |   await page.goto('/login');
  95  |   await page.getByLabel('E-mail').fill(email);
  96  |   await page.getByLabel('Senha', { exact: true }).fill(senha);
  97  | 
  98  |   await page.getByRole('button', {
  99  |     name: 'Entrar na minha conta'
  100 |   }).click();
  101 | 
  102 |   await expect(page).toHaveURL('http://localhost:5173/');
  103 | 
  104 |   await page.getByRole('link', { name: 'Minhas reservas' }).click();
  105 | 
  106 |   await expect(
  107 |     page.getByRole('heading', { name: 'Minhas reservas' })
  108 |   ).toBeVisible();
  109 | 
  110 |   const cartaoReserva = page.locator('.reserva-card').filter({
  111 |     hasText: reservaCriada.id.slice(0, 8)
  112 |   });
  113 | 
  114 |   await expect(page.locator('.reserva-card')).toHaveCount(1);
  115 |   await expect(cartaoReserva).toContainText('Não reembolsável');
  116 |   await expect(cartaoReserva).toContainText('779,80');
  117 | 
  118 |   await page.getByRole('button', { name: 'Confirmada' }).click();
  119 |   await expect(page.locator('.reserva-card')).toHaveCount(1);
  120 | 
  121 |   await page.getByRole('button', { name: 'Pendente' }).click();
  122 |   await expect(page.getByText('Nenhuma reserva pendente.')).toBeVisible();
  123 | 
  124 |   await page.getByRole('button', { name: 'Cancelada' }).click();
  125 |   await expect(page.getByText('Nenhuma reserva cancelada.')).toBeVisible();
  126 | 
  127 |   await page.getByRole('button', { name: 'Todas' }).click();
  128 |   await expect(page.locator('.reserva-card')).toHaveCount(1);
  129 | });
  130 | 
```