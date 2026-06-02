import { defineConfig, devices } from '@playwright/test';
import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// Load backend API keys from repo root .env before webServer starts
dotenv.config({ path: path.resolve(__dirname, '../.env') });

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: false,
  retries: process.env.CI ? 2 : 0,
  workers: 1,
  reporter: [
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
    ['list'],
  ],
  use: {
    baseURL: 'http://localhost:5173',
    screenshot: 'only-on-failure',
    colorScheme: 'dark',
    viewport: { width: 1280, height: 900 },
    headless: true,
  },
  snapshotDir: './tests/e2e/__screenshots__',
  expect: {
    toHaveScreenshot: {
      maxDiffPixelRatio: 0.01,
      animations: 'disabled',
    },
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: [
    {
      command: 'npm run dev',
      url: 'http://localhost:5173',
      reuseExistingServer: true,
      timeout: 30_000,
      env: { VITE_API_URL: 'http://localhost:8000' },
    },
    {
      command: 'cd .. && uv run python main.py --api',
      url: 'http://localhost:8000/',
      reuseExistingServer: true,
      timeout: 90_000,
      env: {
        PYTHONUTF8:             process.env.PYTHONUTF8             ?? '1',
        PYTHONIOENCODING:       process.env.PYTHONIOENCODING       ?? 'utf-8:replace',
        OPENAI_API_KEY:         process.env.OPENAI_API_KEY         ?? '',
        WORKDAY_BASE_URL:       process.env.WORKDAY_BASE_URL       ?? '',
        WORKDAY_AGENT_EMAIL:    process.env.WORKDAY_AGENT_EMAIL    ?? '',
        SERVICENOW_BASE_URL:    process.env.SERVICENOW_BASE_URL    ?? '',
        SERVICENOW_AGENT_EMAIL: process.env.SERVICENOW_AGENT_EMAIL ?? '',
        SERVICENOW_CATEGORY_ID: process.env.SERVICENOW_CATEGORY_ID ?? '',
        GMAIL_USER:             process.env.GMAIL_USER             ?? '',
        GMAIL_APP_PASSWORD:     process.env.GMAIL_APP_PASSWORD     ?? '',
        GMAIL_FROM_NAME:        process.env.GMAIL_FROM_NAME        ?? '',
        DEMO_EMAIL_CC:          process.env.DEMO_EMAIL_CC          ?? '',
      },
    },
  ],
});
