import { test, expect } from '../fixtures';

test.describe('Board', () => {
  test('seeded todos render @smoke', async ({ board }) => {
    await expect(board.items).toHaveCount(2);
    expect(await board.titles()).toEqual([
      'Wire up GitHub Actions',
      'Add API coverage for /todos',
    ]);
  });

  test('add a todo', async ({ board }) => {
    await board.add('Learn GitHub Actions');
    await expect(board.item('Learn GitHub Actions')).toBeVisible();
    await expect(board.items).toHaveCount(3);
  });

  test('the input clears after a successful add', async ({ board }) => {
    await board.add('Clear me');
    await expect(board.newTodo).toHaveValue('');
  });

  test('a blank title is rejected in the UI', async ({ board }) => {
    await board.add('   ');
    await expect(board.error).toHaveText('title is required');
    await expect(board.items).toHaveCount(2);
  });

  test('toggling marks the row complete', async ({ board }) => {
    const row = board.item('Wire up GitHub Actions');
    await expect(row).toHaveAttribute('data-done', '0');
    await board.toggle('Wire up GitHub Actions');
    await expect(row).toHaveAttribute('data-done', '1');
  });

  test('the remaining counter tracks completion', async ({ board }) => {
    await expect(board.remaining).toHaveText('1 remaining of 2');
    await board.toggle('Wire up GitHub Actions');
    await expect(board.remaining).toHaveText('0 remaining of 2');
    await board.add('Something new');
    await expect(board.remaining).toHaveText('1 remaining of 3');
  });

  test('delete removes the row', async ({ board }) => {
    await board.remove('Wire up GitHub Actions');
    await expect(board.items).toHaveCount(1);
    await expect(board.item('Wire up GitHub Actions')).toHaveCount(0);
  });

  test('a normal session produces no console errors', async ({ board, signedInPage }) => {
    const errors: string[] = [];
    signedInPage.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text());
    });
    signedInPage.on('pageerror', (err) => errors.push(err.message));

    await board.add('Console check');
    await board.toggle('Console check');
    await board.remove('Console check');
    await expect(board.items).toHaveCount(2);

    expect(errors, 'console errors during a clean flow').toEqual([]);
  });

  test('the app degrades gracefully when the API fails', async ({ board, signedInPage }) => {
    // Network faults are trivial to simulate at this layer and impossible to
    // reproduce by hand — one of the strongest arguments for route mocking.
    await signedInPage.route('**/api/todos', async (route) => {
      if (route.request().method() === 'POST') {
        await route.fulfill({
          status: 500,
          contentType: 'application/json',
          body: JSON.stringify({ error: 'server exploded' }),
        });
      } else {
        await route.continue();
      }
    });

    await board.add('This should fail');
    await expect(board.error).toHaveText('server exploded');
    await expect(board.items).toHaveCount(2);
  });
});
