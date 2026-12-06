
import { defineConfig, devices } from '@playwright/test';
import { mkdtempSync, mkdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { randomBytes } from 'node:crypto';

// Isolated environment for each Playwright execution.
const testRoot = mkdtempSync(
  join(tmpdir(), 'arya-university-e2e-')
);

const testDatabase = join(testRoot, 'e2e.db')
  .replace(/\\/g, '/');

const testUploads = join(testRoot, 'uploads');

mkdirSync(testUploads, { recursive: true });

// Best-effort cleanup after normal process termination.
process.once('exit', () => {
  try {
    rmSync(testRoot, {
      recursive: true,
      force: true,
      maxRetries: 3,
      retryDelay: 100,
    });
  } catch {
    console.warn(
      `Temporary E2E directory requires cleanup: ${testRoot}`
    );
  }
});

export default defineConfig({
  testDir: './e2e',

  timeout: 30_000,

  expect: {
    timeout: 8_000,
  },

  fullyParallel: false,
  workers: 1,

  retries: process.env.CI ? 1 : 0,

  reporter: [
    ['list'],
    [
      'html',
      {
        outputFolder: 'playwright-report',
        open: 'never',
      },
    ],
  ],

  use: {
    baseURL: 'http://127.0.0.1:5173',

    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',

    ...devices['Desktop Chrome'],
  },

  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
      },
    },
    {
      name: 'firefox',
      use: {
        ...devices['Desktop Firefox'],
      },
    },
    {
      name: 'webkit',
      use: {
        ...devices['Desktop Safari'],
      },
    },
    {
      name: 'mobile',
      use: {
        ...devices['Pixel 7'],
      },
    },
  ],

  webServer: [
    {
      command:
        'python -m uvicorn app.main:app --host 127.0.0.1 --port 8000',

      cwd: '../backend',

      url: 'http://127.0.0.1:8000/api/v1/health',

      reuseExistingServer: false,

      timeout: 30_000,

      env: {
        ENVIRONMENT: 'development',

        DATABASE_URL: `sqlite:///${testDatabase}`,

        AUTO_CREATE_SCHEMA: 'true',

        JWT_SECRET: randomBytes(32).toString('hex'),

        JWT_ALGORITHM: 'HS256',

        DEMO_PAYMENT_MODE: 'true',

        AI_PROVIDER: 'mock',

        AI_SEMANTIC_RETRIEVAL_ENABLED: 'false',

        OPENAI_API_KEY: '',

        REDIS_URL: '',

        UPLOAD_DIR: testUploads,

        BOOTSTRAP_ADMIN_EMAIL: '',

        BOOTSTRAP_ADMIN_PASSWORD: '',

        CORS_ORIGINS: 'http://127.0.0.1:5173',
      },
    },
    {
      command:
        'python -m http.server 5173 --bind 127.0.0.1',

      cwd: '.',

      url: 'http://127.0.0.1:5173',

      reuseExistingServer: false,

      timeout: 30_000,
    },
  ],
});
