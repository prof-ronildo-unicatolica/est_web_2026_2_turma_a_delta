# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: cancelamento.spec.js >> Cancelamento: usuário cancela uma reserva não reembolsável
- Location: e2e/cancelamento.spec.js:3:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('heading', { name: 'Finalizar reserva' })
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('heading', { name: 'Finalizar reserva' }) with timeout 5000ms
  - waiting for getByRole('heading', { name: 'Finalizar reserva' })

```

```yaml
- navigation:
  - link "⌂ MeuCheckin":
    - /url: /
  - list:
    - listitem:
      - link "Buscar hotéis":
        - /url: /
    - listitem:
      - link "Minhas reservas":
        - /url: /minhas-reservas
  - text: Usuário E2E Checkout
  - button "Sair"
- main:
  - alert:
    - text: Hotel não encontrado.
    - button "Tentar novamente"
  - link "Voltar ao hotel":
    - /url: /hoteis/01a25c0a-198d-7c70-9783-15e4c1c783b3
- contentinfo:
  - text: © 2026 MeuCheckin
  - status: API online
```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test';
  2   | 
  3   | test('Cancelamento: usuário cancela uma reserva não reembolsável', async ({ page, request }) => {
  4   |   const identificador = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  5   |   const email = `e2e.checkout.${identificador}@example.com`;
  6   |   const senha = process.env.E2E_LOGIN_PASSWORD || 'TesteE2e2026!';
  7   | 
  8   |   const cadastroResponse = await request.post(
  9   |     'http://localhost:8000/api/v1/auth/register',
  10  |     {
  11  |       data: {
  12  |         nome: 'Usuário E2E Checkout',
  13  |         email,
  14  |         senha
  15  |       }
  16  |     }
  17  |   );
  18  | 
  19  |   expect(cadastroResponse.status()).toBe(201);
  20  | 
  21  |   await page.goto('/login');
  22  |   await page.getByLabel('E-mail').fill(email);
  23  |   await page.getByLabel('Senha', { exact: true }).fill(senha);
  24  | 
  25  |   await page.getByRole('button', {
  26  |     name: 'Entrar na minha conta'
  27  |   }).click();
  28  | 
  29  |   await expect(page).toHaveURL('http://localhost:5173/');
  30  | 
  31  |   const hotelId = '01a25c0a-198d-7c70-9783-15e4c1c783b3';
  32  |   const quartoId = '01a25c0a-1993-728b-9536-ac33b4522022';
  33  | 
  34  |   await page.goto(`/checkout?hotel=${hotelId}&quarto=${quartoId}`);
  35  | 
  36  |   await expect(
  37  |     page.getByRole('heading', { name: 'Finalizar reserva' })
> 38  |   ).toBeVisible();
      |     ^ Error: expect(locator).toBeVisible() failed
  39  | 
  40  |   await expect(
  41  |     page.getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
  42  |   ).toBeVisible();
  43  | 
  44  |   await expect(page.getByText('Quarto 101, Casal')).toBeVisible();
  45  | 
  46  |   const botaoConfirmar = page.getByRole('button', {
  47  |     name: 'Confirmar e pagar'
  48  |   });
  49  | 
  50  |   await expect(botaoConfirmar).toBeDisabled();
  51  | 
  52  |   const hoje = new Date();
  53  |   const checkin = new Date(hoje);
  54  |   checkin.setDate(checkin.getDate() + 10 + Math.floor(Math.random() * 300));
  55  | 
  56  |   const checkout = new Date(checkin);
  57  |   checkout.setDate(checkout.getDate() + 2);
  58  | 
  59  |   const formatarData = data => {
  60  |     const ano = data.getFullYear();
  61  |     const mes = String(data.getMonth() + 1).padStart(2, '0');
  62  |     const dia = String(data.getDate()).padStart(2, '0');
  63  |     return `${ano}-${mes}-${dia}`;
  64  |   };
  65  | 
  66  |   await page.locator('#c-checkin').fill(formatarData(checkin));
  67  |   await page.locator('#c-checkout').fill(formatarData(checkout));
  68  | 
  69  |   await expect(page.getByText('Total estimado')).toBeVisible();
  70  |   await expect(page.locator('.price-total strong')).toContainText('779,80');
  71  | 
  72  |   const aumentarAdultos = page.getByRole('button', { name: 'Aumentar Adultos' });
  73  |   const diminuirAdultos = page.getByRole('button', { name: 'Diminuir Adultos' });
  74  | 
  75  |   await expect(aumentarAdultos).toBeDisabled();
  76  |   await diminuirAdultos.click();
  77  |   await expect(page.locator('#c-adultos')).toHaveValue('1');
  78  |   await expect(aumentarAdultos).toBeEnabled();
  79  |   await aumentarAdultos.click();
  80  |   await expect(page.locator('#c-adultos')).toHaveValue('2');
  81  |   await expect(aumentarAdultos).toBeDisabled();
  82  |   await expect(botaoConfirmar).toBeEnabled();
  83  | 
  84  | 
  85  |   await page.locator('#t-nao').check();
  86  |   await expect(page.locator('#t-nao')).toBeChecked();
  87  | 
  88  |   await expect(botaoConfirmar).toBeEnabled();
  89  |   const respostaReservaPromise = page.waitForResponse(response => response.url().includes("/api/v1/reservas") && response.request().method() === "POST");
  90  |   await botaoConfirmar.click();
  91  |   const respostaReserva = await respostaReservaPromise;
  92  |   expect(respostaReserva.status()).toBe(201);
  93  |   const reservaCriada = await respostaReserva.json();
  94  |   expect(reservaCriada.id).toBeTruthy();
  95  |   expect(reservaCriada.quarto_id).toBe(quartoId);
  96  |   expect(reservaCriada.data_checkin).toBe(formatarData(checkin));
  97  |   expect(reservaCriada.data_checkout).toBe(formatarData(checkout));
  98  |   expect(Number(reservaCriada.valor_total)).toBe(779.8);
  99  |   expect(["Pendente", "Confirmada"]).toContain(reservaCriada.status);
  100 |   await expect(page).toHaveURL(new RegExp(`/reservas/${reservaCriada.id}$`));
  101 |   await expect(page.getByRole("heading", { name: "Reserva confirmada" })).toBeVisible({ timeout: 45000 });
  102 |   await expect(page.locator(".voucher")).toContainText(reservaCriada.id);
  103 |   await expect(page.locator(".voucher")).toContainText("Hotel Beira-Mar Fortaleza");
  104 | 
  105 |   await page.goto('/minhas-reservas');
  106 | 
  107 |   await expect(
  108 |     page.getByRole('heading', { name: 'Minhas reservas' })
  109 |   ).toBeVisible();
  110 | 
  111 |   const cartaoReserva = page.locator('.reserva-card');
  112 |   await expect(cartaoReserva).toHaveCount(1);
  113 |   await expect(cartaoReserva).toContainText('Confirmada', { timeout: 45000 });
  114 | 
  115 |   await page.getByRole('button', { name: 'Cancelar reserva' }).click();
  116 | 
  117 |   const modal = page.getByRole('dialog', { name: 'Cancelar reserva' });
  118 |   await expect(modal).toBeVisible();
  119 | 
  120 |   const respostaCancelamentoPromise = page.waitForResponse(
  121 |     response =>
  122 |       response.url().includes(`/api/v1/reservas/${reservaCriada.id}/cancelar`) &&
  123 |       response.request().method() === 'PATCH'
  124 |   );
  125 | 
  126 |   await modal.getByRole('button', { name: 'Confirmar cancelamento' }).click();
  127 | 
  128 |   const respostaCancelamento = await respostaCancelamentoPromise;
  129 |   expect(respostaCancelamento.status()).toBe(200);
  130 | 
  131 |   const reservaCancelada = await respostaCancelamento.json();
  132 |   expect(reservaCancelada.status).toBe('Cancelada');
  133 |   expect(Number(reservaCancelada.valor_multa_cancelamento)).toBe(779.8);
  134 | 
  135 |   await expect(cartaoReserva).toContainText('Cancelada');
  136 |   await expect(cartaoReserva).toContainText('779,80');
  137 | });
  138 | 
```