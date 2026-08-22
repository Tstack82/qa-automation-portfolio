import { test, expect } from '../fixtures';

test.describe('TaskBoard API', () => {
  test('health endpoint reports ok @smoke', async ({ request }) => {
    const res = await request.get('/api/health');
    expect(res.ok()).toBeTruthy();
    expect(await res.json()).toEqual({ status: 'ok' });
  });

  test('login returns a token @smoke', async ({ request }) => {
    const res = await request.post('/api/login', {
      data: { username: 'terry', password: 'Passw0rd!' },
    });
    expect(res.status()).toBe(200);
    const body = await res.json();
    expect(body.username).toBe('terry');
    expect(body.token).toHaveLength(32);
  });

  for (const [label, creds] of Object.entries({
    'bad password': { username: 'terry', password: 'wrong' },
    'unknown user': { username: 'nobody', password: 'Passw0rd!' },
    'empty payload': { username: '', password: '' },
  })) {
    test(`login rejects ${label}`, async ({ request }) => {
      const res = await request.post('/api/login', { data: creds });
      expect(res.status()).toBe(401);
      expect((await res.json()).error).toBe('invalid credentials');
    });
  }

  test('todos require authentication', async ({ request }) => {
    expect((await request.get('/api/todos')).status()).toBe(401);
    expect((await request.post('/api/todos', { data: { title: 'x' } })).status()).toBe(401);
  });

  test('list returns only the caller’s todos', async ({ authRequest }) => {
    const todos = await (await authRequest.get('/api/todos')).json();
    const titles = todos.map((t: { title: string }) => t.title);
    expect(titles).toEqual(['Wire up GitHub Actions', 'Add API coverage for /todos']);
    expect(titles).not.toContain('Should never be visible to terry');
  });

  test('create returns 201 with the created resource', async ({ authRequest }) => {
    const res = await authRequest.post('/api/todos', { data: { title: 'Learn k6' } });
    expect(res.status()).toBe(201);
    expect(await res.json()).toMatchObject({ title: 'Learn k6', done: 0 });
  });

  for (const [label, title] of Object.entries({ empty: '', 'whitespace only': '   ' })) {
    test(`create rejects a ${label} title`, async ({ authRequest }) => {
      const res = await authRequest.post('/api/todos', { data: { title } });
      expect(res.status()).toBe(400);
      expect((await res.json()).error).toBe('title is required');
    });
  }

  test('title length boundary is 120 characters', async ({ authRequest }) => {
    const atLimit = await authRequest.post('/api/todos', { data: { title: 'a'.repeat(120) } });
    expect(atLimit.status()).toBe(201);

    const over = await authRequest.post('/api/todos', { data: { title: 'a'.repeat(121) } });
    expect(over.status()).toBe(400);
    expect((await over.json()).error).toContain('120 characters');
  });

  test('toggle updates the done flag', async ({ authRequest }) => {
    const created = await (
      await authRequest.post('/api/todos', { data: { title: 'Toggle me' } })
    ).json();
    const res = await authRequest.patch(`/api/todos/${created.id}`, { data: { done: true } });
    expect(res.status()).toBe(200);
    expect((await res.json()).done).toBe(1);
  });

  test('delete removes the todo', async ({ authRequest }) => {
    const created = await (
      await authRequest.post('/api/todos', { data: { title: 'Temporary' } })
    ).json();
    expect((await authRequest.delete(`/api/todos/${created.id}`)).status()).toBe(204);

    const titles = (await (await authRequest.get('/api/todos')).json()).map(
      (t: { title: string }) => t.title,
    );
    expect(titles).not.toContain('Temporary');
  });

  test('cannot touch another user’s todo', async ({ authRequest }) => {
    // Todo id 3 belongs to dakota.
    expect((await authRequest.delete('/api/todos/3')).status()).toBe(404);
    expect((await authRequest.patch('/api/todos/3', { data: { done: true } })).status()).toBe(404);
  });
});
