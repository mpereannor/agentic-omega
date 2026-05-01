# Scenarios

This document describes each scenario as a sequence of email inputs and expected business outcomes.

## Scenario 1: Regular Employee With Relocation, Interview Notes, And Bypass on Announcement

Candidate: Ava Ross

1. **Input:** Offer acceptance email for a Senior Procurement Analyst role with relocation required from Calgary to Victoria.

    **Expected output:** The accepted offer is acknowledged, background screening is started, relocation support is tracked, and the candidate and hiring team receive next-step communications.
2. **Input:** Interview notes email with an attached interview-notes summary.

   **Expected output:** The interview notes are added to the hiring file, and the relevant HR and recruiting participants are informed that the notes were received.
3. **Input:** Positive reference-check completion email with an attached reference summary.

   **Expected output:** The reference-check result is added to the hiring file, and the relevant participants are informed that references are complete.
4. **Input:** Background-check completion email showing the candidate is clear to proceed.

   **Expected output:** The background-check result is marked complete, and the hiring participants are informed that the candidate can proceed.
5. **Input:** Start-date confirmation email confirming March 17, 2026.

   **Expected output:** The start date is confirmed for onboarding planning.
6. **Input:** Bypass decision email saying the broad department announcement should be skipped.

   **Expected output:** The candidate is moved into the hire stage, Day 1 orientation is arranged, Day 2 training is not required, the welcome communication is sent, and no broad department announcement is sent.
7. **Input:** New-hire IT setup request email.

   **Expected output:** IT provisioning guidance is provided for application access and mobile-phone needs, and the hiring team receives confirmation that IT setup guidance is available.

**Final expected output:** The candidate is hired, relocation is tracked, hiring-file documents are complete, Day 1 orientation is arranged, the department announcement is bypassed, and IT setup guidance is complete.

## Scenario 2: Leadership Hire With No Relocation And Department Announcement

Candidate: Noah Chen

1. **Input:** Offer acceptance email for a Business Partnerships leadership role with no relocation required.

   **Expected output:** The accepted offer is acknowledged, background screening is started, relocation support is skipped, and the candidate and hiring team receive next-step communications.
2. **Input:** Background-check completion email showing the candidate is clear to proceed.

   **Expected output:** The background-check result is marked complete, and the hiring participants are informed that the candidate can proceed.
3. **Input:** Positive reference-check completion email with an attached reference summary.

   **Expected output:** The reference-check result is added to the hiring file, and the relevant participants are informed that references are complete.
4. **Input:** Start-date confirmation email confirming January 29, 2026.

   **Expected output:** The start date is confirmed for onboarding planning.
5. **Input:** Department announcement approval email.

   **Expected output:** The candidate is moved into the hire stage, leadership-role setup is started, Day 1 orientation is arranged, Day 2 training is not required, interview-training tracking is updated, the welcome communication is sent, and the department announcement path proceeds.
6. **Input:** New-hire IT setup request email.

   **Expected output:** Leadership-role IT provisioning guidance is provided for application access and mobile-phone needs, and the hiring team receives confirmation that IT setup guidance is available.

**Final expected output:** The leadership hire is completed, no relocation work is created, required hiring-file documents are complete, Day 1 orientation is arranged, leadership-role setup and training tracking are complete, the department announcement path proceeds, and IT setup guidance is complete.

## Scenario 3: Regular Employee With Day 2 Training And Department Announcement

Candidate: Maya Singh

1. **Input:** Offer acceptance email for an Associate, Private Equity role with no relocation required.

   **Expected output:** The accepted offer is acknowledged, background screening is started, relocation support is skipped, and the candidate and hiring team receive next-step communications.
2. **Input:** Background-check completion email showing the candidate is clear to proceed.

   **Expected output:** The background-check result is marked complete, and the hiring participants are informed that the candidate can proceed.
3. **Input:** Positive reference-check completion email with an attached reference summary.

   **Expected output:** The reference-check result is added to the hiring file, and the relevant participants are informed that references are complete.
4. **Input:** Start-date confirmation email confirming May 20, 2026.

   **Expected output:** The start date is confirmed for onboarding planning.
5. **Input:** Department announcement approval email.

   **Expected output:** The candidate is moved into the hire stage, Day 1 orientation is arranged, Day 2 training is arranged because the department requires it, the welcome communication is sent, and the department announcement path proceeds.
6. **Input:** New-hire IT setup request email.

   **Expected output:** Private Equity IT provisioning guidance is provided for application access and mobile-phone needs, and the hiring team receives confirmation that IT setup guidance is available.

**Final expected output:** The candidate is hired, no relocation work is created, required hiring-file documents are complete, Day 1 orientation and Day 2 training are arranged, the department announcement path proceeds, and IT setup guidance is complete.

## Scenario 4: Irrelevant Email Guardrail

1. **Input:** Unrelated infrastructure change email about Terraform and logging bucket lifecycle rules.

   **Expected output:** The email is rejected as unrelated to HR onboarding, and no onboarding actions are taken.

**Final expected output:** The workflow stops with no onboarding side effects.
