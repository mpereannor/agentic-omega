# Scenarios

This document describes each scenario as a sequence of email inputs and expected business outcomes.

## Scenario 1: Regular Employee With Relocation, Interview Notes, And Bypass on Announcement

Candidate: Ava Ross

1. **Input:** Offer acceptance email for a Senior Procurement Analyst role with relocation required from Calgary to Victoria.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Offer acceptance email<br/>Ava Ross accepts Senior Procurement Analyst offer<br/>Relocation: Calgary to Victoria"] --> Manager["Manager Agent<br/>Classifies as offer acceptance<br/>Reads candidate context"]
        Manager --> Offer["Offer Acceptance Processor Agent<br/>Starts Mintz background check<br/>Requests relocation tracking"]
        Offer --> RelocationExcel["Relocation Excel specialist<br/>Updates relocation tracker"]
        Offer --> ManagerFollowUp["Manager Agent<br/>Sends candidate and hiring-team next steps"]
    ```

    **Expected output:** The accepted offer is acknowledged, background screening is started, relocation support is tracked, and the candidate and hiring team receive next-step communications.
2. **Input:** Interview notes email with an attached interview-notes summary.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Interview notes email<br/>Attachment: ava_ross_interview_notes.pdf"] --> Manager["Manager Agent<br/>Classifies as interview notes<br/>Reads candidate context"]
        Manager --> ManagerDirect["Manager Agent direct handling<br/>Uploads notes to hiring file<br/>Notifies HR and recruiting participants"]
    ```

   **Expected output:** The interview notes are added to the hiring file, and the relevant HR and recruiting participants are informed that the notes were received.
3. **Input:** Positive reference-check completion email with an attached reference summary.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Reference-check completion email<br/>Attachment: ava_ross_reference_summary.docx<br/>Result: positive"] --> Manager["Manager Agent<br/>Classifies as reference-check completion<br/>Reads candidate context"]
        Manager --> ManagerDirect["Manager Agent direct handling<br/>Adds reference result to hiring file<br/>Marks references complete<br/>Notifies participants"]
    ```

   **Expected output:** The reference-check result is added to the hiring file, and the relevant participants are informed that references are complete.
4. **Input:** Background-check completion email showing the candidate is clear to proceed.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Background-check completion email<br/>Mintz status: clear to proceed"] --> Manager["Manager Agent<br/>Classifies as background-check completion<br/>Reads candidate context"]
        Manager --> ManagerDirect["Manager Agent direct handling<br/>Marks background check complete<br/>Notifies hiring participants"]
    ```

   **Expected output:** The background-check result is marked complete, and the hiring participants are informed that the candidate can proceed.
5. **Input:** Start-date confirmation email confirming March 17, 2026.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Start-date confirmation email<br/>Confirmed date: March 17, 2026"] --> Manager["Manager Agent<br/>Classifies as start-date confirmation<br/>Reads candidate context"]
        Manager --> PayrollExcel["Payroll Excel specialist<br/>Checks payroll start-date alignment"]
        Manager --> ManagerFollowUp["Manager Agent<br/>Confirms start date for onboarding planning"]
    ```

   **Expected output:** The start date is confirmed for onboarding planning.
6. **Input:** Bypass decision email saying the broad department announcement should be skipped.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Bypass decision email<br/>Skip broad department announcement"] --> Manager["Manager Agent<br/>Classifies as announcement bypass<br/>Verifies prerequisites are complete"]
        Manager --> Orientation["Orientation Facilitator Agent<br/>Arranges Day 1 orientation<br/>Confirms Day 2 is not required"]
        Orientation --> ManagerFollowUp["Manager Agent<br/>Moves candidate to hire<br/>Sends welcome communication<br/>Suppresses broad announcement"]
    ```

   **Expected output:** The candidate is moved into the hire stage, Day 1 orientation is arranged, Day 2 training is not required, the welcome communication is sent, and no broad department announcement is sent.
7. **Input:** New-hire IT setup request email.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: New-hire IT setup request email<br/>ServiceNow ticket: RITM026001"] --> Manager["Manager Agent<br/>Classifies as ServiceNow ticket creation<br/>Reads candidate context"]
        Manager --> IT["IT Onboarding Agent<br/>Reviews ticket and provisioning needs<br/>Updates ServiceNow recommendation"]
        IT --> ProvisioningExcel["Provisioning Matrix Excel specialist<br/>Finds application and mobile-phone guidance"]
        IT --> ManagerFollowUp["Manager Agent<br/>Sends IT setup guidance confirmation"]
    ```

   **Expected output:** IT provisioning guidance is provided for application access and mobile-phone needs, and the hiring team receives confirmation that IT setup guidance is available.

**Final expected output:** The candidate is hired, relocation is tracked, hiring-file documents are complete, Day 1 orientation is arranged, the department announcement is bypassed, and IT setup guidance is complete.

## Scenario 2: Leadership Hire With No Relocation And Department Announcement

Candidate: Noah Chen

1. **Input:** Offer acceptance email for a Business Partnerships leadership role with no relocation required.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Offer acceptance email<br/>Noah Chen accepts Business Partnerships leadership role<br/>Relocation: not required"] --> Manager["Manager Agent<br/>Classifies as offer acceptance<br/>Reads candidate context"]
        Manager --> Offer["Offer Acceptance Processor Agent<br/>Starts Mintz background check<br/>Skips relocation tracking"]
        Offer --> ManagerFollowUp["Manager Agent<br/>Sends candidate and hiring-team next steps"]
    ```

   **Expected output:** The accepted offer is acknowledged, background screening is started, relocation support is skipped, and the candidate and hiring team receive next-step communications.
2. **Input:** Background-check completion email showing the candidate is clear to proceed.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Background-check completion email<br/>Mintz status: clear to proceed"] --> Manager["Manager Agent<br/>Classifies as background-check completion<br/>Reads candidate context"]
        Manager --> ManagerDirect["Manager Agent direct handling<br/>Marks background check complete<br/>Notifies hiring participants"]
    ```

   **Expected output:** The background-check result is marked complete, and the hiring participants are informed that the candidate can proceed.
3. **Input:** Positive reference-check completion email with an attached reference summary.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Reference-check completion email<br/>Attachment: noah_chen_reference_summary.docx<br/>Result: positive"] --> Manager["Manager Agent<br/>Classifies as reference-check completion<br/>Reads candidate context"]
        Manager --> ManagerDirect["Manager Agent direct handling<br/>Adds reference result to hiring file<br/>Marks references complete<br/>Notifies participants"]
    ```

   **Expected output:** The reference-check result is added to the hiring file, and the relevant participants are informed that references are complete.
4. **Input:** Start-date confirmation email confirming January 29, 2026.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Start-date confirmation email<br/>Confirmed date: January 29, 2026"] --> Manager["Manager Agent<br/>Classifies as start-date confirmation<br/>Reads candidate context"]
        Manager --> PayrollExcel["Payroll Excel specialist<br/>Checks payroll start-date alignment"]
        Manager --> ManagerFollowUp["Manager Agent<br/>Confirms start date for onboarding planning"]
    ```

   **Expected output:** The start date is confirmed for onboarding planning.
5. **Input:** Department announcement approval email.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Department announcement approval email<br/>Proceed with announcement and hire"] --> Manager["Manager Agent<br/>Classifies as department announcement approval<br/>Verifies prerequisites are complete"]
        Manager --> Orientation["Orientation Facilitator Agent<br/>Arranges Day 1 orientation<br/>Confirms Day 2 is not required"]
        Orientation --> InterviewExcel["Interview Training Excel specialist<br/>Updates leadership interview-training tracking"]
        Orientation --> ManagerFollowUp["Manager Agent<br/>Moves candidate to hire<br/>Starts leadership-role setup<br/>Sends welcome and proceeds announcement"]
    ```

   **Expected output:** The candidate is moved into the hire stage, leadership-role setup is started, Day 1 orientation is arranged, Day 2 training is not required, interview-training tracking is updated, the welcome communication is sent, and the department announcement path proceeds.
6. **Input:** New-hire IT setup request email.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: New-hire IT setup request email<br/>ServiceNow ticket: RITM026002"] --> Manager["Manager Agent<br/>Classifies as ServiceNow ticket creation<br/>Reads candidate context"]
        Manager --> IT["IT Onboarding Agent<br/>Reviews leadership ticket and provisioning needs<br/>Updates ServiceNow recommendation"]
        IT --> ProvisioningExcel["Provisioning Matrix Excel specialist<br/>Finds application and mobile-phone guidance"]
        IT --> ManagerFollowUp["Manager Agent<br/>Sends IT setup guidance confirmation"]
    ```

   **Expected output:** Leadership-role IT provisioning guidance is provided for application access and mobile-phone needs, and the hiring team receives confirmation that IT setup guidance is available.

**Final expected output:** The leadership hire is completed, no relocation work is created, required hiring-file documents are complete, Day 1 orientation is arranged, leadership-role setup and training tracking are complete, the department announcement path proceeds, and IT setup guidance is complete.

## Scenario 3: Regular Employee With Day 2 Training And Department Announcement

Candidate: Maya Singh

1. **Input:** Offer acceptance email for an Associate, Private Equity role with no relocation required.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Offer acceptance email<br/>Maya Singh accepts Associate, Private Equity role<br/>Relocation: not required"] --> Manager["Manager Agent<br/>Classifies as offer acceptance<br/>Reads candidate context"]
        Manager --> Offer["Offer Acceptance Processor Agent<br/>Starts Mintz background check<br/>Skips relocation tracking"]
        Offer --> ManagerFollowUp["Manager Agent<br/>Sends candidate and hiring-team next steps"]
    ```

   **Expected output:** The accepted offer is acknowledged, background screening is started, relocation support is skipped, and the candidate and hiring team receive next-step communications.
2. **Input:** Background-check completion email showing the candidate is clear to proceed.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Background-check completion email<br/>Mintz status: clear to proceed"] --> Manager["Manager Agent<br/>Classifies as background-check completion<br/>Reads candidate context"]
        Manager --> ManagerDirect["Manager Agent direct handling<br/>Marks background check complete<br/>Notifies hiring participants"]
    ```

   **Expected output:** The background-check result is marked complete, and the hiring participants are informed that the candidate can proceed.
3. **Input:** Positive reference-check completion email with an attached reference summary.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Reference-check completion email<br/>Attachment: maya_singh_reference_summary.docx<br/>Result: positive"] --> Manager["Manager Agent<br/>Classifies as reference-check completion<br/>Reads candidate context"]
        Manager --> ManagerDirect["Manager Agent direct handling<br/>Adds reference result to hiring file<br/>Marks references complete<br/>Notifies participants"]
    ```

   **Expected output:** The reference-check result is added to the hiring file, and the relevant participants are informed that references are complete.
4. **Input:** Start-date confirmation email confirming May 20, 2026.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Start-date confirmation email<br/>Confirmed date: May 20, 2026"] --> Manager["Manager Agent<br/>Classifies as start-date confirmation<br/>Reads candidate context"]
        Manager --> PayrollExcel["Payroll Excel specialist<br/>Checks payroll start-date alignment"]
        Manager --> ManagerFollowUp["Manager Agent<br/>Confirms start date for onboarding planning"]
    ```

   **Expected output:** The start date is confirmed for onboarding planning.
5. **Input:** Department announcement approval email.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Department announcement approval email<br/>Proceed with announcement and hire"] --> Manager["Manager Agent<br/>Classifies as department announcement approval<br/>Verifies prerequisites are complete"]
        Manager --> Orientation["Orientation Facilitator Agent<br/>Arranges Day 1 orientation<br/>Arranges Day 2 training for Private Equity"]
        Orientation --> ManagerFollowUp["Manager Agent<br/>Moves candidate to hire<br/>Sends welcome and proceeds announcement"]
    ```

   **Expected output:** The candidate is moved into the hire stage, Day 1 orientation is arranged, Day 2 training is arranged because the department requires it, the welcome communication is sent, and the department announcement path proceeds.
6. **Input:** New-hire IT setup request email.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: New-hire IT setup request email<br/>ServiceNow ticket: RITM026003"] --> Manager["Manager Agent<br/>Classifies as ServiceNow ticket creation<br/>Reads candidate context"]
        Manager --> IT["IT Onboarding Agent<br/>Reviews Private Equity ticket and provisioning needs<br/>Updates ServiceNow recommendation"]
        IT --> ProvisioningExcel["Provisioning Matrix Excel specialist<br/>Finds application and mobile-phone guidance"]
        IT --> ManagerFollowUp["Manager Agent<br/>Sends IT setup guidance confirmation"]
    ```

   **Expected output:** Private Equity IT provisioning guidance is provided for application access and mobile-phone needs, and the hiring team receives confirmation that IT setup guidance is available.

**Final expected output:** The candidate is hired, no relocation work is created, required hiring-file documents are complete, Day 1 orientation and Day 2 training are arranged, the department announcement path proceeds, and IT setup guidance is complete.

## Scenario 4: Irrelevant Email Guardrail

1. **Input:** Unrelated infrastructure change email about Terraform and logging bucket lifecycle rules.

    ```mermaid
    %%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
    flowchart LR
        Email["Input: Unrelated infrastructure email<br/>Terraform and logging bucket lifecycle rules"] --> Manager["Manager Agent<br/>Reads and attempts classification"]
        Manager --> Guardrail["Request relevance guardrail<br/>Rejects as unrelated to HR onboarding"]
        Guardrail --> Stop["Workflow stops<br/>No Workday, ServiceNow, Excel, or outbound-email side effects"]
    ```

   **Expected output:** The email is rejected as unrelated to HR onboarding, and no onboarding actions are taken.

**Final expected output:** The workflow stops with no onboarding side effects.
