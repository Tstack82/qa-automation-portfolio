/**
 * Types for the globals the app's own inline script defines
 * (see app/static/index.html).
 *
 * These are only ever referenced inside `page.evaluate` callbacks, which are
 * serialized and executed in the browser — not in Node. Declaring them here
 * keeps `tsc --noEmit` meaningful instead of forcing `any` casts at each use.
 */
declare global {
  // eslint-disable-next-line no-var
  var token: string | null;
  function render(): Promise<void>;
}

export {};
