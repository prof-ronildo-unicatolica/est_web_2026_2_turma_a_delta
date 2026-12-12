# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: pesquisa.spec.js >> Pesquisa: usuário encontra hotéis por cidade e categoria
- Location: e2e/pesquisa.spec.js:3:1

# Error details

```
Test timeout of 30000ms exceeded.
```

```
Error: page.waitForResponse: Test timeout of 30000ms exceeded.
```

# Page snapshot

```yaml
- generic [ref=e3]:
  - navigation [ref=e4]:
    - generic [ref=e5]:
      - link "⌂ MeuCheckin" [ref=e6] [cursor=pointer]:
        - /url: /
      - generic [ref=e7]:
        - list [ref=e8]:
          - listitem [ref=e9]:
            - link "Buscar hotéis" [ref=e10] [cursor=pointer]:
              - /url: /
        - generic [ref=e11]:
          - link "Entrar" [ref=e12] [cursor=pointer]:
            - /url: /login
          - link "Cadastrar-se" [ref=e13] [cursor=pointer]:
            - /url: /login?modo=cadastro
  - main [ref=e14]:
    - main [ref=e15]:
      - generic [ref=e19]:
        - generic [ref=e20]: Reserva 100% direta • Zero taxas de intermediação
        - heading "Encontre o hotel ideal e faça seu check-in sem complicação." [level=1] [ref=e21]
        - paragraph [ref=e22]: Compare hospedagens em todo o Brasil e reserve direto com o hotel, com segurança e transparência.
      - generic [ref=e26]:
        - generic [ref=e27]:
          - generic [ref=e28]: Destino
          - combobox "Destino" [ref=e29]:
            - option "Todas as cidades"
            - option "Aquiraz - CE"
            - option "Aracati - CE"
            - option "Beberibe - CE"
            - option "Camocim - CE"
            - option "Canindé - CE"
            - option "Caucaia - CE"
            - option "Crato - CE"
            - option "Fortaleza - CE" [selected]
            - option "Guaramiranga - CE"
            - option "Iguatu - CE"
            - option "Jijoca de Jericoacoara - CE"
            - option "Juazeiro do Norte - CE"
            - option "Quixadá - CE"
            - option "Sobral - CE"
            - option "Tianguá - CE"
        - generic [ref=e30]:
          - generic [ref=e31]: Check-in
          - textbox "Check-in" [ref=e32]
        - generic [ref=e33]:
          - generic [ref=e34]: Check-out
          - textbox "Check-out" [ref=e35]
        - generic [ref=e36]:
          - paragraph [ref=e37]: Hóspedes
          - group "Hóspedes" [ref=e38]:
            - generic [ref=e39]:
              - generic [ref=e40]:
                - strong [ref=e41]: Adultos
                - text: A partir de 13 anos
              - generic [ref=e42]:
                - button "Diminuir Adultos" [disabled]: −
                - strong [ref=e43]: "1"
                - button "Aumentar Adultos" [ref=e44] [cursor=pointer]: +
            - generic [ref=e46]:
              - generic [ref=e47]:
                - strong [ref=e48]: Crianças
                - text: De 2 a 12 anos
              - generic [ref=e49]:
                - button "Diminuir Crianças" [disabled]: −
                - strong [ref=e50]: "0"
                - button "Aumentar Crianças" [ref=e51] [cursor=pointer]: +
            - generic [ref=e53]:
              - generic [ref=e54]:
                - strong [ref=e55]: Bebês
                - text: Até 1 ano
              - generic [ref=e56]:
                - button "Diminuir Bebês" [disabled]: −
                - strong [ref=e57]: "0"
                - button "Aumentar Bebês" [ref=e58] [cursor=pointer]: +
        - generic [ref=e59]:
          - generic [ref=e60]: Categoria do hotel
          - combobox "Categoria do hotel" [ref=e61]:
            - option "Todas as categorias"
            - option "1 estrela"
            - option "2 estrelas"
            - option "3 estrelas"
            - option "4 estrelas" [selected]
            - option "5 estrelas"
        - generic [ref=e62]:
          - button "Buscar hotéis" [ref=e63] [cursor=pointer]
          - button "Limpar" [ref=e64] [cursor=pointer]
      - generic [ref=e65]:
        - generic [ref=e66]:
          - generic [ref=e67]:
            - heading "Hospedagens disponíveis" [level=2] [ref=e68]
            - paragraph [ref=e69]: Confira os resultados encontrados para sua pesquisa.
          - generic [ref=e70]: 1 hotel
        - article [ref=e74]:
          - img "Fotografia ilustrativa do Hotel Beira-Mar Fortaleza" [ref=e76]
          - generic [ref=e77]:
            - generic [ref=e78]:
              - generic [ref=e79]:
                - heading "Hotel Beira-Mar Fortaleza" [level=2] [ref=e80]
                - paragraph [ref=e81]: Fortaleza - CE
              - generic "4 estrelas" [ref=e82]: ★★★★
            - generic [ref=e83]:
              - generic [ref=e84]:
                - generic [ref=e85]: Diária a partir de
                - strong [ref=e86]: R$ 389,90
              - link "Ver quartos disponíveis" [ref=e87] [cursor=pointer]:
                - /url: /hoteis/01a26764-1db4-773c-850c-081c0751ed8b?cidade=01a26764-1d9d-7160-9860-f84891623c0b&adultos=1&criancas=0&bebes=0&estrelas=4&buscou=true
  - contentinfo [ref=e88]:
    - generic [ref=e89]:
      - generic [ref=e90]: © 2026 MeuCheckin
      - status [ref=e91]: API online
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | 
  3  | test('Pesquisa: usuário encontra hotéis por cidade e categoria', async ({ page }) => {
  4  |   await page.goto('/');
  5  | 
  6  |   await expect(page.locator('#cidade')).toBeVisible();
  7  |   await expect(page.locator('#estrelas')).toBeVisible();
  8  | 
  9  |   await page.locator('#cidade').selectOption({ label: 'Fortaleza - CE' });
  10 |   await page.locator('#estrelas').selectOption('4');
  11 | 
> 12 |   const pesquisaResponsePromise = page.waitForResponse(response => {
     |                                        ^ Error: page.waitForResponse: Test timeout of 30000ms exceeded.
  13 |     if (
  14 |       !response.url().includes('/api/v1/hoteis') ||
  15 |       response.request().method() !== 'GET'
  16 |     ) {
  17 |       return false;
  18 |     }
  19 | 
  20 |     const url = new URL(response.url());
  21 | 
  22 |     return (
  23 |       url.searchParams.get('cidade_id') === '01a25c0a-196e-7ea0-8d21-68b6cec72e14' &&
  24 |       url.searchParams.get('estrelas_min') === '4'
  25 |     );
  26 |   });
  27 | 
  28 |   await page.getByRole('button', { name: 'Buscar hotéis' }).click();
  29 | 
  30 |   const pesquisaResponse = await pesquisaResponsePromise;
  31 |   expect(pesquisaResponse.ok()).toBeTruthy();
  32 | 
  33 |   await expect(
  34 |     page.getByRole('heading', { name: 'Hotel Beira-Mar Fortaleza' })
  35 |   ).toBeVisible();
  36 | 
  37 |   await expect(page).toHaveURL(/cidade=.*estrelas=4/);
  38 | });
  39 | 
```