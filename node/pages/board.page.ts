import type { Locator, Page } from '@playwright/test';

export class BoardPage {
  readonly view: Locator;
  readonly currentUser: Locator;
  readonly newTodo: Locator;
  readonly addButton: Locator;
  readonly error: Locator;
  readonly remaining: Locator;
  readonly items: Locator;

  constructor(private readonly page: Page) {
    this.view = page.getByTestId('board-view');
    this.currentUser = page.getByTestId('current-user');
    this.newTodo = page.getByTestId('new-todo');
    this.addButton = page.getByTestId('add-todo');
    this.error = page.getByTestId('todo-error');
    this.remaining = page.getByTestId('remaining');
    this.items = page.getByTestId('todo-item');
  }

  async add(title: string): Promise<this> {
    await this.newTodo.fill(title);
    await this.addButton.click();
    return this;
  }

  item(title: string): Locator {
    return this.items.filter({ has: this.page.getByText(title, { exact: true }) });
  }

  async toggle(title: string): Promise<this> {
    await this.item(title).getByTestId('toggle').click();
    return this;
  }

  async remove(title: string): Promise<this> {
    await this.item(title).getByTestId('delete').click();
    return this;
  }

  async titles(): Promise<string[]> {
    return (await this.items.locator('span').allTextContents()).map((t) => t.trim());
  }
}
