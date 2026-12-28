import { test, expect } from './evidence';

// Proves the set-up works without a server. Replace it with journeys from the test plan.
const PAGE = `
  <main>
    <h1>Invoice 42</h1>
    <p>Customer: <span data-private>Example Person</span></p>
    <label>Amount <input inputmode="decimal"></label>
    <button>Approve</button>
    <p role="status"></p>
  </main>
  <script>
    document.querySelector('button').onclick = () => {
      const amount = Number(document.querySelector('input').value);
      document.querySelector('[role=status]').textContent =
        amount > 0 ? 'Approved' : 'Enter an amount above zero';
    };
  </script>`;

test.beforeEach(async ({ page }) => {
  await page.setContent(PAGE);
});

test('person approves an invoice', { tag: ['@e2e', '@TC-3', '@US-1'] }, async ({ page, snap }) => {
  await page.getByLabel('Amount').fill('10.50');
  await snap('amount entered');
  await page.getByRole('button', { name: 'Approve' }).click();
  await expect(page.getByRole('status')).toHaveText('Approved');
});

test('empty amount is refused', { tag: ['@e2e', '@TC-3', '@US-1'] }, async ({ page }) => {
  await page.getByRole('button', { name: 'Approve' }).click();
  await expect(page.getByRole('status')).toHaveText('Enter an amount above zero');
});
