import type { Locator, Page } from '@playwright/test';

export class LoginPage {
  readonly view: Locator;
  readonly username: Locator;
  readonly password: Locator;
  readonly submit: Locator;
  readonly error: Locator;

  constructor(private readonly page: Page) {
    this.view = page.getByTestId('login-view');
    this.username = page.getByTestId('username');
    this.password = page.getByTestId('password');
    this.submit = page.getByTestId('login-submit');
    this.error = page.getByTestId('login-error');
  }

  async open(): Promise<this> {
    await this.page.goto('/');
    return this;
  }

  async signIn(username: string, password: string): Promise<this> {
    await this.username.fill(username);
    await this.password.fill(password);
    await this.submit.click();
    return this;
  }
}
