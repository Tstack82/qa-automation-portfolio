import { defineConfig, devices } from '@playwright/test';

const PORT = Number(process.env.PORT ?? 8123);
const baseURL = `http://127.0.0.1:${PORT}`;

// Windows ships `python`; most Linux/macOS setups only expose `python3`.
// Hard-coding either one breaks the suite on the other platform.
const PYTHON = process.env.PYTHON ?? (process.platform === 'win32' ? 'python' : 'python3');

/**
 * Two projects, deliberately:
 *
 *  - `api`     runs headless-free request-level tests in milliseconds. This is
 *              the project that should catch most regressions.
 *  - `chromium` runs the browser tests, and only the ones that genuinely need
 *              a browser.
 *
 * CI gets retries and a single worker for determinism; local gets neither, so
 * a flaky test fails loudly on the machine where it can actually be debugged.
 */
export default defineConfig({
  testDir: './tests',

  // Serial on purpose. Every test shares one app instance and one `terry`
  // account, and the reseed fixture mutates that account. Running parallel
  // here would produce exactly the kind of "passes alone, fails in CI"
  // flakiness that destroys trust in a suite. The Python suite shows the other
  // half of the tradeoff: it resets the database per test and can run with
  // `-n auto`.
  fullyParallel: false,
  workers: 1,

  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  timeout: 30_000,
  expect: { timeout: 5_000 },
  reporter: [
    ['list'],
    ['html', { open: 'never', outputFolder: 'playwright-report' }],
    ['junit', { outputFile: 'results/junit.xml' }],
  ],
  use: {
    baseURL,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    actionTimeout: 10_000,
  },
  projects: [
    {
      name: 'api',
      testMatch: /.*\.api\.spec\.ts/,
      use: {},
    },
    {
      name: 'chromium',
      testMatch: /.*\.ui\.spec\.ts/,
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: {
    command: `${PYTHON} ../app/server.py --port ${PORT} --db ../db/e2e-node.db --reset`,
    url: `${baseURL}/api/health`,
    reuseExistingServer: !process.env.CI,
    stdout: 'ignore',
    stderr: 'pipe',
    timeout: 30_000,
  },
});
