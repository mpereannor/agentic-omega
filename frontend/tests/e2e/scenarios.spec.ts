import { test, expect, type Page, type Route } from '@playwright/test';

// ── Fixture data ─────────────────────────────────────────────────────────────

const SCENARIO_ID = 'regular_employee_relocation_bypass_interview_notes';
const SCENARIO_TITLE = 'Regular Employee Relocation Bypass Interview NotesHR';

const SCENARIOS_RESPONSE = {
  scenarios: [
    {
      id: SCENARIO_ID,
      description: 'Regular employee relocation with bypass interview notes',
      email_count: 3,
      candidate_number: 'CN-001',
      requisition_number: 'REQ-2024-001',
    },
  ],
  count: 1,
};

const RUN_SUCCESS_RESPONSE = {
  status: 'completed',
  session_id: 'test-session-123',
  scenario: SCENARIO_ID,
  trace_id: 'trace-abc',
  manager_output: {
    summary: 'Onboarding completed successfully',
    status: 'completed',
    email_type: 'offer_accepted',
    actions: ['IT account created', 'Orientation scheduled'],
    gaps: [],
    escalation_summary: null,
  },
  execution_summary: {
    started_at: '2026-05-12T10:00:00Z',
    duration_seconds: 2.5,
    totals: {
      input_tokens: 1500,
      output_tokens: 300,
      cached_tokens: 200,
      total_tokens: 1800,
      requests: 5,
    },
    agents: [
      {
        name: 'Manager Agent',
        model: 'claude-sonnet-4-6',
        token_usage: { input: 800, output: 150, cached: 100, reasoning: 0, requests: 3 },
        tool_usage: { classify_email: 1, route_to_specialist: 2 },
        duration_seconds: 1.5,
      },
    ],
    tool_usage: { classify_email: 1, route_to_specialist: 2 },
  },
};

// ── Route mock helpers ────────────────────────────────────────────────────────

async function mockGetScenarios(page: Page) {
  await page.route('http://localhost:8000/scenarios', (route: Route) => {
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(SCENARIOS_RESPONSE),
    });
  });
}

// Suppress EventSource connection errors — ScenariosPanel doesn't consume SSE events.
async function mockSSE(page: Page) {
  await page.route('http://localhost:8000/events', (route: Route) => {
    route.fulfill({
      status: 200,
      contentType: 'text/event-stream',
      headers: { 'Cache-Control': 'no-cache' },
      body: 'data: {"type":"connected","timestamp":"2026-05-12T10:00:00Z"}\n\n',
    });
  });
}

async function mockRunSuccess(page: Page) {
  await page.route('http://localhost:8000/agents/run', (route: Route) => {
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(RUN_SUCCESS_RESPONSE),
    });
  });
}

// Delays route.fulfill() so the browser fetch stays pending, keeping the card
// in "running" state long enough to assert on it.
async function mockRunWithDelay(page: Page, delayMs: number) {
  await page.route('http://localhost:8000/agents/run', async (route: Route) => {
    await new Promise<void>((resolve) => setTimeout(resolve, delayMs));
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(RUN_SUCCESS_RESPONSE),
    });
  });
}

async function mockRunError(page: Page) {
  await page.route('http://localhost:8000/agents/run', (route: Route) => {
    route.fulfill({
      status: 500,
      contentType: 'application/json',
      body: JSON.stringify({ detail: 'Internal server error' }),
    });
  });
}

// ── Navigation helper ─────────────────────────────────────────────────────────

async function gotoScenarios(page: Page) {
  await page.goto('/scenarios');
  await page.waitForSelector('[data-testid="scenarios-grid"]', { state: 'visible' });
  await page.waitForSelector(`[data-testid="scenario-card-${SCENARIO_ID}"]`, { state: 'visible' });
}

// ── Tests ─────────────────────────────────────────────────────────────────────

test.describe('Scenarios page', () => {

  test('initial load: shows scenario cards', async ({ page }) => {
    await mockSSE(page);
    await mockGetScenarios(page);

    await gotoScenarios(page);

    const card = page.locator(`[data-testid="scenario-card-${SCENARIO_ID}"]`);

    await expect(card.locator('.wf-card-title')).toHaveText(SCENARIO_TITLE);
    await expect(card).toContainText('3 emails');
    await expect(card).toContainText('CN-001');
    await expect(card.locator('.wf-card-desc')).toHaveText(
      'Regular employee relocation with bypass interview notes'
    );

    const runBtn = card.locator('[data-testid="run-btn"]');
    await expect(runBtn).toBeVisible();
    await expect(runBtn).toBeEnabled();
    await expect(runBtn).toHaveText('▶ run');

    await expect(card.locator('[data-testid="state-label"]')).toHaveText('ready');

    // idle border: --wire: #333 = rgb(51, 51, 51)
    await expect(card).toHaveCSS('border-color', 'rgb(51, 51, 51)');

    await expect(card).toHaveScreenshot('card-idle.png');
  });

  test('running state: card shows running while executing', async ({ page }) => {
    await mockSSE(page);
    await mockGetScenarios(page);
    await mockRunWithDelay(page, 2000);

    await gotoScenarios(page);

    const card = page.locator(`[data-testid="scenario-card-${SCENARIO_ID}"]`);
    const runBtn = card.locator('[data-testid="run-btn"]');

    await runBtn.click();

    // Assert running state before the 2-second delay resolves
    await expect(runBtn).toBeDisabled();
    await expect(runBtn).toHaveText('running…');
    await expect(card.locator('[data-testid="state-label"]')).toHaveText('running…');

    // running border: --accent: #00B4C5 = rgb(0, 180, 197)
    await expect(card).toHaveCSS('border-color', 'rgb(0, 180, 197)');

    await expect(card.locator('.wf-code')).toBeVisible();
    await expect(card.locator('.wf-code')).toContainText(`starting ${SCENARIO_ID}`);

    await expect(card).toHaveScreenshot('card-running.png');

    // Wait for the delayed response to settle so no pending request leaks into the next test
    await expect(card.locator('[data-testid="state-label"]')).toHaveText('✓ completed', { timeout: 5000 });
  });

  test('completed state: shows output after run', async ({ page }) => {
    await mockSSE(page);
    await mockGetScenarios(page);
    await mockRunSuccess(page);

    await gotoScenarios(page);

    const card = page.locator(`[data-testid="scenario-card-${SCENARIO_ID}"]`);

    await card.locator('[data-testid="run-btn"]').click();
    await expect(card.locator('[data-testid="state-label"]')).toHaveText('✓ completed', { timeout: 10_000 });

    // completed border: --emerald: #10B981 = rgb(16, 185, 129)
    await expect(card).toHaveCSS('border-color', 'rgb(16, 185, 129)');

    const runBtn = card.locator('[data-testid="run-btn"]');
    await expect(runBtn).toBeEnabled();
    await expect(runBtn).toHaveText('▶ run');

    const outputBlock = card.locator('[data-testid="output-block"]');
    await expect(outputBlock).toBeVisible();
    await expect(outputBlock).toContainText('email_type:');
    await expect(outputBlock).toContainText('offer_accepted');
    await expect(outputBlock).toContainText('status:');
    await expect(outputBlock).toContainText('completed');
    await expect(outputBlock).toContainText('actions:');
    await expect(outputBlock).toContainText('IT account created');

    await expect(card.locator('.wf-code')).toContainText('✓ completed — completed');

    await expect(card.locator('[data-testid="summary-toggle"]')).toBeVisible();

    await expect(card).toHaveScreenshot('card-completed.png');
  });

  test('execution summary: toggles expanded details', async ({ page }) => {
    await mockSSE(page);
    await mockGetScenarios(page);
    await mockRunSuccess(page);

    await gotoScenarios(page);

    const card = page.locator(`[data-testid="scenario-card-${SCENARIO_ID}"]`);

    await card.locator('[data-testid="run-btn"]').click();
    await expect(card.locator('[data-testid="state-label"]')).toHaveText('✓ completed', { timeout: 10_000 });

    const toggle = card.locator('[data-testid="summary-toggle"]');
    const summaryDetail = card.locator('[data-testid="summary-detail"]');

    await expect(summaryDetail).not.toBeVisible();
    await expect(toggle).toContainText('▸ execution summary');

    await toggle.click();

    await expect(summaryDetail).toBeVisible();
    await expect(toggle).toContainText('▾ execution summary');

    // Summary chips
    await expect(summaryDetail).toContainText('2.5s');
    await expect(summaryDetail).toContainText('1,800');  // total_tokens.toLocaleString()
    await expect(summaryDetail).toContainText('200');    // cached_tokens
    await expect(summaryDetail).toContainText('5');      // requests

    const agentsSection = card.locator('[data-testid="agents-section"]');
    await expect(agentsSection).toBeVisible();
    await expect(agentsSection).toContainText('Manager Agent');
    await expect(agentsSection).toContainText('1.5s');
    await expect(agentsSection).toContainText('in 800');
    await expect(agentsSection).toContainText('out 150');
    await expect(agentsSection).toContainText('classify_email');
    await expect(agentsSection).toContainText('route_to_specialist');

    await expect(card).toHaveScreenshot('card-summary-expanded.png');

    await toggle.click();
    await expect(summaryDetail).not.toBeVisible();
  });

  test('error state: card shows error on API failure', async ({ page }) => {
    await mockSSE(page);
    await mockGetScenarios(page);
    await mockRunError(page);

    await gotoScenarios(page);

    const card = page.locator(`[data-testid="scenario-card-${SCENARIO_ID}"]`);

    await card.locator('[data-testid="run-btn"]').click();
    await expect(card.locator('[data-testid="state-label"]')).toHaveText('✗ error', { timeout: 10_000 });

    // error border: --rose: #F43F5E = rgb(244, 63, 94)
    await expect(card).toHaveCSS('border-color', 'rgb(244, 63, 94)');

    const runBtn = card.locator('[data-testid="run-btn"]');
    await expect(runBtn).toBeEnabled();
    await expect(runBtn).toHaveText('▶ run');

    // client.ts throws new Error(detail), so String(e) = "Error: Internal server error"
    await expect(card.locator('.wf-code')).toBeVisible();
    await expect(card.locator('.wf-code')).toContainText('Internal server error');

    await expect(card.locator('[data-testid="output-block"]')).not.toBeVisible();

    await expect(card).toHaveScreenshot('card-error.png');
  });

});
