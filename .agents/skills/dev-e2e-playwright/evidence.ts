import { rm } from 'node:fs/promises';
import { test as base, expect } from '@playwright/test';

const FOLDER = 'e2e-evidence/screenshots';

/** A safe, short file name that keeps letters and numbers of every language. */
function slug(text: string, fallback = 'item'): string {
  const clean = text.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').slice(0, 50).replace(/^-|-$/g, '');
  return clean || fallback;
}

type Evidence = {
  /** Save a full-page screenshot of this moment in the journey. */
  snap: (step: string) => Promise<void>;
};

/** Use this `test` instead of Playwright's. Every test also saves how it ended. */
export const test = base.extend<Evidence>({
  snap: [
    async ({ page }, use, testInfo) => {
      // The test id keeps two tests with the same or a shortened title apart.
      const folder = `${FOLDER}/${slug(testInfo.project.name)}/${slug(testInfo.title)}-${testInfo.testId.slice(-8)}`;
      // Remove this test's older pictures, so none can pass for this run.
      await rm(folder, { recursive: true, force: true });
      let count = 0;
      const snap = async (step: string) => {
        count += 1;
        await page.screenshot({
          path: `${folder}/${String(count).padStart(2, '0')}-${slug(step, 'step')}.png`,
          fullPage: true,
          animations: 'disabled',
          // Add data-private to any element that must not appear in a picture.
          mask: [page.locator('[data-private]')],
        });
      };
      await use(snap);
      if (!page.isClosed()) {
        try {
          await snap('end');
        } catch (error) {
          if (testInfo.status === 'passed') throw error;
        }
      }
    },
    { auto: true },
  ],
});

export { expect };
