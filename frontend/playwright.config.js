import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  forbidOnly: Boolean(process.env.CI),
  retries: 0,
  workers: 1,
  reporter: [
    ['html', {
      outputFolder: '../evidencias/fase6/relatorio-html',
      open: 'never'
    }],
    ['junit', {
      outputFile: '../evidencias/fase6/junit/results.xml'
    }]
  ],
  outputDir: '../evidencias/fase6/test-results',
  use: {
    baseURL: 'http://localhost:5173',
    browserName: 'chromium',
    screenshot: 'on',
    video: 'on',
    trace: 'on'
  },
  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome']
      }
    }
  ]
});
