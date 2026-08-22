import { test, expect } from '../fixtures';
import { LoginPage } from '../pages/login.page';
import { BoardPage } from '../pages/board.page';

test.describe('Login', () => {
  test('valid credentials reach the board @smoke', async ({ page, token }) => {
    void token; // ensures the account is seeded before we sign in
    const login = await new LoginPage(page).open();
    await login.signIn('terry', 'Passw0rd!');

    const board = new BoardPage(page);
    await expect(board.view).toBeVisible();
    await expect(board.currentUser).toHaveText('terry');
    await expect(login.view).toBeHidden();
  });

  test('invalid password shows an error and stays put', async ({ page }) => {
    const login = await new LoginPage(page).open();
    await login.signIn('terry', 'nope');

    await expect(login.error).toHaveText('Invalid username or password.');
    await expect(login.view).toBeVisible();
  });

  test('the error does not reveal whether the account exists', async ({ page }) => {
    // Assert both paths against one expected string rather than capturing the
    // first message and comparing. `textContent()` does not auto-wait, so
    // capture-then-compare can read an empty node and then "pass" against it.
    const EXPECTED = 'Invalid username or password.';
    const login = await new LoginPage(page).open();

    await login.signIn('terry', 'nope'); // account exists, wrong password
    await expect(login.error).toHaveText(EXPECTED);

    await login.open();
    await login.signIn('ghost', 'nope'); // account does not exist
    await expect(login.error).toHaveText(EXPECTED);
  });

  test('sign out returns to an empty login form', async ({ page, token }) => {
    void token;
    const login = await new LoginPage(page).open();
    await login.signIn('terry', 'Passw0rd!');

    const board = new BoardPage(page);
    await expect(board.view).toBeVisible();

    await page.getByTestId('logout').click();
    await expect(login.view).toBeVisible();
    await expect(login.username).toHaveValue('');
  });
});
