import { test as base, expect, type APIRequestContext, type Page } from '@playwright/test';
import { BoardPage } from './pages/board.page';

export const USERNAME = 'terry';
export const PASSWORD = 'Passw0rd!';

/** The rows every test should start from. */
const SEED = [
  { title: 'Wire up GitHub Actions', done: false },
  { title: 'Add API coverage for /todos', done: true },
];

async function login(request: APIRequestContext): Promise<string> {
  const res = await request.post('/api/login', {
    data: { username: USERNAME, password: PASSWORD },
  });
  expect(res.status(), 'seed login should succeed').toBe(200);
  return (await res.json()).token;
}

/**
 * Reset the account back to the seeded baseline through the public API.
 *
 * The Python suite owns database-level setup; this suite deliberately resets
 * through the API instead, which keeps the Node stack dependency-free and
 * proves the same baseline is reachable by a real client.
 */
async function reseed(request: APIRequestContext, token: string): Promise<void> {
  const headers = { Authorization: `Bearer ${token}` };
  const existing = await (await request.get('/api/todos', { headers })).json();
  for (const todo of existing as Array<{ id: number }>) {
    await request.delete(`/api/todos/${todo.id}`, { headers });
  }
  for (const seed of SEED) {
    const created = await (
      await request.post('/api/todos', { headers, data: { title: seed.title } })
    ).json();
    if (seed.done) {
      await request.patch(`/api/todos/${created.id}`, { headers, data: { done: true } });
    }
  }
}

type Fixtures = {
  token: string;
  authRequest: APIRequestContext;
  signedInPage: Page;
  board: BoardPage;
};

export const test = base.extend<Fixtures>({
  token: async ({ request }, use) => {
    const value = await login(request);
    await reseed(request, value);
    await use(value);
  },

  authRequest: async ({ playwright, baseURL, token }, use) => {
    const context = await playwright.request.newContext({
      baseURL,
      extraHTTPHeaders: { Authorization: `Bearer ${token}` },
    });
    await use(context);
    await context.dispose();
  },

  // Skips the login form: auth is injected before app scripts run.
  signedInPage: async ({ page, token }, use) => {
    await page.addInitScript((value) => {
      (window as unknown as { __seedToken: string }).__seedToken = value;
    }, token);
    await page.goto('/');
    await page.evaluate(async () => {
      // `token` and `render` are globals owned by the app's inline script and
      // typed in app-globals.d.ts. This callback runs inside the page, not in
      // Node.
      token = (window as unknown as { __seedToken: string }).__seedToken;
      document.querySelector('[data-testid="current-user"]')!.textContent = 'terry';
      (document.getElementById('login-view') as HTMLElement).hidden = true;
      (document.getElementById('board-view') as HTMLElement).hidden = false;
      await render();
    });
    await use(page);
  },

  board: async ({ signedInPage }, use) => {
    await use(new BoardPage(signedInPage));
  },
});

export { expect };
