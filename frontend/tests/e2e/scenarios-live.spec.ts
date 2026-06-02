import { test, expect } from '@playwright/test';

const SCENARIO_ID = 'regular_employee_relocation_bypass_interview_notes';

// Live test — no mocks, hits the real backend at localhost:8000.
// Both servers must be running before executing this test.
test('live run: Regular Employee Relocation Bypass Interview Notes completes', async ({ page }) => {
  test.setTimeout(300_000); // 5 min — real LLM pipeline processes 7 emails

  await page.goto('/scenarios');
  await page.waitForSelector(`[data-testid="scenario-card-${SCENARIO_ID}"]`, { state: 'visible' });

  const card = page.locator(`[data-testid="scenario-card-${SCENARIO_ID}"]`);

  await expect(card.locator('[data-testid="state-label"]')).toHaveText('ready');
  await expect(card.locator('[data-testid="run-btn"]')).toBeEnabled();

  await card.locator('[data-testid="run-btn"]').click();

  // Running state
  await expect(card.locator('[data-testid="state-label"]')).toHaveText('running…');
  await expect(card.locator('[data-testid="run-btn"]')).toBeDisabled();

  // Wait for all 7 emails to process — real LLM pipeline can take up to 3 minutes
  await expect(card.locator('[data-testid="state-label"]')).toHaveText('✓ completed', { timeout: 240_000 });

  // Output block populated
  const outputBlock = card.locator('[data-testid="output-block"]');
  await expect(outputBlock).toBeVisible();
  await expect(outputBlock).toContainText('status:');
  await expect(outputBlock).toContainText('completed');

  // Log tail has completion entry
  await expect(card.locator('.wf-code')).toContainText('✓ completed');

  // Execution summary is available
  const toggle = card.locator('[data-testid="summary-toggle"]');
  await expect(toggle).toBeVisible();

  // Expand summary and assert agent telemetry exists
  await toggle.click();
  const summaryDetail = card.locator('[data-testid="summary-detail"]');
  await expect(summaryDetail).toBeVisible();
  await expect(summaryDetail).toContainText('s');      // duration chip ends in "s"
  await expect(card.locator('[data-testid="agents-section"]')).toBeVisible();

  // Screenshots omitted — LLM output text varies between runs, making pixel-exact comparison unreliable.
});
