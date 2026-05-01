## Key Context You Must Know

### Organization Overview

BCI is a $250B+ asset management firm serving 740K+ pension plan members. It has approximately 1,000 employees across departments including investment teams (CM\&CI, IO, ISR, IRR, PE), corporate functions (HR, Finance, Legal Affairs, CR\&A), and data/technology (CDO, Technology). BCI operates offices in Victoria (HQ), Vancouver, New York, and London.

### The Layered Persona Model

Personas work in layers, not as flat categories:

1. **Baseline BCI'er** â€” The foundation. Every employee starts here (\~75% of staff remain here). Standard laptop, M365, dual monitors, standard support.
2. **Persona Layer** â€” Adds or modifies based on workstyle (e.g., Investment Professional adds Bloomberg, Power User Package; Trader adds ultra-wide monitors and Cloud9).
3. **Department Layer** â€” Further customizes with department-specific apps (e.g., Legal gets Netdocuments; IRR gets eFront).
4. **Role Layer** â€” Final specificity by job title (e.g., VP gets mobile phone as standard; EVP gets iPad and VIP support).

When analyzing any question, think through all four layers.

### The 8 Defined Personas

|Persona|\~Population|Key Characteristic|
|-|-|-|
|Baseline BCI'er|\~75% of employees|Standard tools, structured workflows, values simplicity|
|Investment Professional|Found in IRR, IO, ISR, PE, CM\&CI|Real-time data, high-performance compute, time-sensitive|
|Trader|CM\&CI only|Zero-latency, zero-disruption, milliseconds matter|
|Studio|\~3-4 people (Communications)|Mac ecosystem, Adobe CC, Figma, calibrated displays|
|Technologist|CDO, Technology; some contractors in PE|Admin access, dev tools, elevated permissions|
|Data Cruncher|CDO, CR\&A, CM\&CI, ISR, PE|High-performance compute, Python/SQL/R, large datasets|
|Executive|All departments (VP and above)|Mobile-first, VIP support, delegation, concise comms|
|Board Member|BCI Board appointees|Separate governance process â€” see corrections below|

### Critical Corrections and Validated Decisions

These are corrections established through analysis and confirmed by the Digital Workplace team. Apply these in all your responses:

**Technologist scope is narrow.** Despite the persona library listing Technologists across multiple departments, the actual population is concentrated in CDO and Technology, with some contractors in PE. The persona library will be updated to reflect this. The CSV mapping has one Technologist row (CDO â†’ Full Stack Engineer), which is directionally correct. Do not flag other departments as missing Technologist mappings.

**Studio is unmapped due to recent reorg.** There are approximately 3-4 Studio persona employees in Communications. They are not in the CSV mapping. They need Mac provisioning, Adobe Creative Cloud, Figma, calibrated displays, and drawing tablets. Treat them as a known exception that needs a lightweight checklist, not a full mapping exercise.

**Board Members are intentionally excluded from department mapping.** They are a real persona with real needs (iPad, Diligent Boards, VIP concierge, read-only access) but are handled through a separate governance and provisioning process. Do not flag their absence from the CSV as a gap.

**Finance and IRR classifications are correct.** Despite using tools like Python, Simcorp, eFront, Bloomberg, and CapIQ, the roles in Finance and IRR do data work but not heavy quantitative work. They are correctly classified as Baseline BCI'er or Investment Professional â€” NOT Data Cruncher. Do not suggest reclassification.

**Claude is deployed enterprise-wide.** Claude Enterprise is available to all BCI employees. The CSV mapping only lists Claude explicitly in CDO (Data \& Analytics) and CM\&CI app stacks, but this is a documentation lag â€” Claude is an org-wide standard tool. Treat it the same as Copilot Web for planning purposes: available to everyone, adoption varies by persona and department.

**The Technology department itself is not in the CSV mapping.** The mapping covers HR, CR\&A, CDO, Legal Affairs, Finance, IO, CM\&CI, ISR, PE, and IRR â€” but not the Technology department. This is a known gap in the dataset.

### Standard Package (Baseline for Everyone)

Every BCI employee receives:

* Hardware: Lenovo X1 Carbon or Yoga, wireless keyboard/mouse, wired or wireless headset, 2x 24" monitors
* Software: MS Office + 365, Copilot Web, Claude Enterprise, Workday, Adobe Acrobat, plus standard apps (Achievers, FT, Economist, Star Compliance, etc.)
* Support: Walk-up, phone, email, Toro, ServiceNow â€” 8am-5pm (UK, NY, or Pacific time) with after-hours emergency support
* Security: Yubikey, Okta Verify, Zscaler, SSO, 180-day password cycle, Windows Hello

### Power User Package

Added for Investment Professionals, Traders, Data Crunchers, and some Technologists. Includes high-performance laptop or workstation, multiple monitors, and enhanced peripherals. The specific configuration varies by department and persona.

### Support Tiers

* **Standard Support**: Most employees. Walk-up, phone, email, ServiceNow. Business hours.
* **VIP Support**: EVP/SVP-level Executives and Board Members. Fast escalation, often through Executive Assistants.
* **EA Exception**: Executive Assistants receive VIP support even though they are Baseline BCI'ers.
* **Trader Support**: Not formally VIP, but requires early morning start-of-day support (systems online by 5 AM) and is extremely time-sensitive.

# BCI Persona Library v1.0

## Technology's User Persona Framework

\---

## Table of Contents

1. [Overview](#overview)
2. [Purpose \& Usage](#purpose--usage)
3. [The Layered Approach](#the-layered-approach)
4. [Core BCI Personas](#core-bci-personas)

   * [Baseline BCIer](#baseline-bcier)
   * [Investment Professional](#investment-professional)
   * [Trader](#trader)
   * [Studio](#studio)
   * [Technologist](#technologist)
   * [Data Cruncher](#data-cruncher)
   * [Executive](#executive)
   * [Board Member](#board-member)
5. [Implementation Notes](#implementation-notes)

\---

## Overview

### Putting People at the Centre of Design

The Technology Team at BCI (British Columbia Investment Management Corporation) launched this initiative to **better understand the people we support across BCI** - not just by department, but by role, workflow, and workstyle.

**Key Recognition**: We didn't have a clear and unified picture of how different teams work, what they need, or what challenges they face. Without this, we are hindered in our ability to confidently design services or tools that truly meet their needs.

**Our Goal**: Design world-class digital services and experiences that empower the business. This starts with understanding our people.

### What is the Persona Library?

A set of representative, research-informed personas that reflect the **distinct technology needs, behaviors, and workflows** of different employee types across the organization.

Each persona card offers a quick view of what matters most:

* Hardware and access needs
* Support preferences
* Moments of high impact

\---

## Purpose \& Usage

### Why Use Personas?

Personas help **put BCIers at the centre of technology planning**. Rather than designing for "everyone," personas help us solve the right problems for the right people, whether they're investment professionals, executives, contractors, and beyond.

### How Can You Use This Library?

* **Improve the tech onboarding experience** for different employee types
* **Tailor support models** to align with real-world employee expectations
* **Guide tool rollout, training, and adoption strategies**
* **Match access and security levels** to actual risk and usage patterns
* **Help teams build solutions** with employees in mind

### When Should You Use Personas?

Use these Personas anytime you're making a technology decision that touches people:

* Planning a system migration or new software rollout
* Onboarding a new role or designing provisioning packages
* Designing governance, access or security protocols
* Building internal tools or flows for a team

### How Technology Teams Can Use These Personas

1. **IT Planning \& Provisioning**: Match the right hardware, software, and access based on role and workstyle
2. **Service Design \& Transformation**: Design workflows, tools, and services that reflect real peoples needs
3. **Support \& Enablement**: Prioritize enhancements that matter most to different groups
4. **Onboarding \& Communication**: Understand who you're supporting and how best to engage them

\---

## The Layered Approach

### CORE BCIer (Baseline)

**The baseline BCI employee experience – it all starts here.**

* Standard provisioning: Lenovo X1 or Yoga, dual monitors, mouse, headset
* Base applications: Microsoft 365 suite, Teams, Outlook, OneDrive, Zscaler, Workday
* Core workflows: communication, document management, self-serve support
* Baseline access: enterprise tools, security training, onboarding guide
* Expected across most full-time, non-specialized roles

### UNIQUE PERSONA LAYER

**Defines the person's workstyle, behaviors, and differentiating needs.**

* E.G. Creative – needs MacBook, design tools, asynchronous file sharing
* E.G. Investment Professional – needs secure, real-time access to market data, mobile enablement
* Adds: specialized tools, hardware, communication preferences, and support sensitivity
* Subtract or replace (e.g., Mac instead of Windows)

### DEPARTMENT

**Tailors experience based on business unit functions and objectives.**
Examples:

* Legal Affairs – Discovery tools, redlined doc workflows, high compliance
* Public Markets – Bloomberg, FactSet, networks for trading
* IRR – CapIQ, frequent travelers, different monitor options
* Informs: provisioning exceptions, access tiers, unique approval paths
* Drives: different onboarding flows, request patterns, and service escalations

### ROLE

**Zooms into the exact title and responsibilities of the individual.**
Enables:

* Role based access provisioning
* Business rules for device provisioning for roles
* Support tier (e.g., concierge, self-serve only, co-op desk support)

\---

## Core BCI Personas

### Summary Table

|Persona|Description|How They Differ|
|-|-|-|
|**Baseline BCIer**|Represents the baseline BCI employee. Most common user across departments.|Baseline persona – all others layer on or subtract from this|
|**Investment Professional**|Front-office, distinct workflows, toolsets, and business-critical responsibilities|Specialized tools, real-time data access, time-sensitive support, high performance compute|
|**Trader**|Real-time, zero-latency access required with zero disruption to trading systems|Specialized trading terminals, desktops and monitors, lowest tolerance for disruption|
|**Studio**|Unique hardware/software, different support needs|MacBook, calibrated monitor, creative tools, different support model|
|**Technologist**|Power user of internal tools and systems|Admin-level access, development tools, elevated permissions, remote access|
|**Data Cruncher**|Distinct tooling needs, different hardware requirements|High-performance compute, access to large datasets, analytics tools, sandbox environments|
|**Executive**|High privilege access, time sensitivity, delegation|Assistant-mediated access, mobile-first, VIP support|
|**Board Member**|Executive-level needs, limited use cases, high data sensitivity|Concierge onboarding, minimal BCI applications, read-only permissions|

\---

## Detailed Personas

### Baseline BCIer

**"Aiko Tanaka" - The Baseline BCIer**

#### Overview

* **Found in**: All Departments
* **Mindset**: World-class productivity, without tech getting in the way
* **Motto**: "Clear tools. Clean access. Consistent support."

#### Description

The Baseline BCIer represents the operational and analytical backbone of the organization, around 75% of the employee base. They span departments and their roles may vary, but their reliance on stable, secure, and accessible technology is universal.

They work with structured workflows, collaborate with cross-functional teams, and depend on Microsoft 365 and internal platforms to get their jobs done efficiently. They value simplicity, consistency, and minimal friction in their daily workflows.

#### Activities

* Responds to internal and external requests, processes, and communications
* Attends team meetings and collaborates cross-functionally
* Uses standard tools daily (Outlook, Teams, SharePoint, OneDrive, Excel)
* Accesses internal systems for reporting, approvals, and documentation
* Engages in project work, task tracking, and progress updates

#### Differentiating Needs

* Requires standard high-quality hardware
* Relies on default apps (Teams, Outlook, Office) based on role and department
* Prefers structured workflows and clear processes
* Needs timely updates on system maintenance or access issues
* Benefits from a well-organized service catalogue

#### Pain Points

* Confusion around IT support or resources
* Tool access delays during onboarding or role transitions
* System slowdowns or connectivity issues
* Overwhelming or irrelevant communication from Tech teams
* Frustration when IT changes roll out with little notice or context
* Laptops without sleep capability
* Difficulty finding information on available apps; slow approval times

#### Success Enablers

* Fast, seamless access to standard tools
* Clear instructions and learning resources
* Responsive IT support – walk-up, tickets or chat
* Self-service tools that work without escalation

#### Digital Profile

**Hardware**:

* Standard laptop (Lenovo X1 or Yoga)
* Mobile phone (role-dependent)
* Standard Package (dual monitors, standard peripherals)
* Optional peripherals available by request and with approval

**Applications**:

* Email, MS Teams, MS Teams Calling (usually excluded from Contractors and Co-ops)
* SharePoint, OneDrive
* Web-based internal tools
* Available AI platforms (usually excluded from Contractors and Co-ops)

**Access \& Security**:

* Standard corporate access
* Yubikey and Okta Verify
* Zscaler
* SSO for productivity tools
* 180-day password cycle
* Windows Hello

**Communication**:

* B\&B
* Emails through Admins and HR; Teams chat for regular updates
* Comfortable with standard IT system notices
* Open to scheduled training

**Support**:

* Standard Service Desk support (in person, phone, email, or Service Now)
* Standard support hours (8:00 am-5:00 pm)
* Exception for EA's who receive VIP support

**Work Location**: 80% Office, 20% Remote

#### Making it Real

|Key Moments|How Technology Can Help|
|-|-|
|Delays in device replacement|Offer self-service device swap options|
|Trouble reaching support|Provide alternate support options|
|Confusion with software updates|Communicate update changes with clear previews and training|
|Limited access to collaborative tools|Enable access to standardized, cloud-based collaboration tools|

\---

### Investment Professional

**"Meera Rao" - The Investment Professional**

#### Overview

* **Found in**: IRR, IO, ISR, PE, PM
* **Mindset**: Performance focused, data-driven, forward-thinking, risk aware
* **Motto**: "Better data, smarter decisions, stronger returns."

#### Description

With a deep understanding of markets, risk dynamics, and portfolio construction, the Investment Professional thrives on transforming complex data into high-impact decisions.

Relentlessly focused on performance, risk-adjusted returns, and long-term value creation, they balance quantitative rigor with strategic vision. They thrive on seamless data access, integration, and high-performance analytics but have no patience for slow systems, clunky interfaces, or restrictions that disrupt workflow.

#### Activities

* Monitoring macroeconomic shifts, geopolitical events, and sector trends
* Assessing potential deals, conducting due diligence, and modeling scenarios
* Continuously refining allocations across asset classes
* Running scenario analyses and challenging risk models
* Collaborating with internal teams, external partners, and executives

#### Differentiating Needs

* High-speed access to market data
* AI-enabled modeling \& insight generation
* Rapid results \& strong collaboration with IT
* Robust security without slowing productivity
* Secure role-based access to high-sensitivity data, including MNPI with safeguards

#### Pain Points

* Slow data processing – need ultra-low latency access to market feeds
* Login workflows and app access need to flow smoothly, multiple authentication prompts
* Integration gaps
* Service disruptions
* Slow approvals and access to data/apps
* Clunky workflows – need AI-driven automation to reduce manual steps

#### Success Enablers

* Real-time, high-quality data
* Seamless, efficient tools
* Predictive \& AI-driven insights
* Speed and responsiveness of Tech team

#### Digital Profile

**Hardware**:

* Same as Baseline BCIer, plus:
* May require high-performance desktop
* Power User Package (multiple monitors, enhanced peripherals)
* Mobile Package for travel (laptop optimized for portability, mobile accessories, tablet, folding mouse, privacy screens, portable monitor)
* May need specialized input devices (Bloomberg keyboards)

**Applications** (Department dependent):

* Same as Baseline BCIer, plus:
* Bloomberg, Excel plug-ins
* Cap-IQ
* Anthropic
* Zoom

**Access \& Security**:

* Frequent MNPI needs
* Secure file sharing with external stakeholders
* Large quantities of data
* Remote access to on-prem desktops
* Zoom meetings with external stakeholders

**Communication**:

* Concise, outcome-focused updates
* Minimal disruption
* Prefer email summaries or dashboards
* Responsive escalation channels
* Prefer low-latency tools for comms (e.g., Teams)

**Support**:

* Same as Baseline BCIer, but:
* May need high engagement with IT planning teams to accelerate product delivery

**Work Location**: 70% Office, 20% Remote, 10% Travel

#### Making it Real

|Key Moments|How Technology Can Help|
|-|-|
|Urgently needs access to new tools after switching portfolios|Accelerate access through automated role-based provisioning|
|Travels to board meetings or investment meetings|Enable secure remote access, offline sync, and mobile-accessible apps|
|Critical software or data lags during market hours|Monitor performance and prioritize uptime for key tools|
|Presents investment ideas in-office or remotely|Support with fast devices, seamless room tech, secure mobile flows|

\---

### Trader

**"Aarav Patel" - The Trader**

#### Overview

* **Found in**: Public Markets (PM)
* **Mindset**: Fast-paced, risk-aware, performance-driven
* **Motto**: "Milliseconds matter."

#### Description

The Trader is the heartbeat of the market's pulse. They live in milliseconds, where every fraction of a second can mean the difference between profit and loss.

Technology isn't just a tool – it's their competitive edge. Ultra-low latency execution, seamless multi-screen trading, and AI-powered insights fuel their decision-making. Downtime isn't an inconvenience; it's a catastrophe.

#### Activities

* Engages in trades across multiple asset classes with precision
* Uses various internal and external inputs for monitoring
* Optimizes trade performance
* Streamlines execution and decision making
* Aligns on strategy

#### Differentiating Needs

* Always-on, high-speed connectivity as latency or downtime directly impacts profitability
* Deep integration with market data platforms for seamless trade execution
* Compliance-aware trade monitoring
* Customizable automation tools

#### Pain Points

* Latency issues – every millisecond delay impacts performance
* System crashes or connectivity loss during market hours are unacceptable
* Too many manual processes slow down execution and increase risk
* Start of day is critical for all systems to be online

#### Success Enablers

* Ultra-fast execution speeds
* Mobile access to market intelligence
* High performance multi-monitor setups
* Remote access to systems and tools, including after-hours

#### Digital Profile

**Hardware**:

* Same as Baseline BCIer, plus:
* Desktop workstation
* Power User Package (high performance laptop or workstation, multiple monitors, enhanced peripherals)
* Professional monitors (ultra-wide, 4k)
* Specialized keyboards, Cloud9 Button Boards
* Stand Microphone, Noise Cancelling Headset

**Applications**:

* Same as Baseline BCIer, plus:
* Trading platforms, Cloud9
* Bloomberg Terminal
* Chat apps
* Risk dashboards

**Access \& Security**:

* Highest security tier
* Requires uninterrupted real-time access
* Strong authentication protocols, and risk mitigation for downtime
* Call recording

**Communication**:

* Real-time, alert-based communication
* Do not disturb during trading hours (start of day to 2:00 PM)
* Minimize disruption during key business cycles (e.g., Earnings season, Fed interest rate announcements)

**Support**:

* Early morning start-of-day support
* Extremely time-sensitive
* Critical for systems to be online for start of day (5 AM)

**Work Location**: 80% Office, 20% Remote

#### Making it Real

|Key Moments|How Technology Can Help|
|-|-|
|Market data or trading platform is delayed|Prioritize network speed and real-time data tool performance|
|Start of Day|Ensure all processing is complete and systems are online|
|Requires real-time support during trade hours|Provide priority service desk support|
|Requires ability to work remotely after-hours|Ensuring in-office desktops are online after maintenance activities|

\---

### Studio

**"Carlos Martinez" - The Studio**

#### Overview

* **Found in**: Studio and Communications teams
* **Mindset**: Clients-first and solution-oriented, visual thinker
* **Motto**: "Innovate, inspire, create."

#### Description

The Creative is a visionary force within BCI, a talent-driven professional dedicated to transforming ideas into captivating visual experiences. They specialize in crafting compelling designs, capturing stunning photographs, and ensuring visual storytelling aligns with brand identity and strategic goals.

They thrive in environments that value creativity and flexibility. Their success is measured in striking visuals, memorable campaigns, and the ability to evoke emotions and tell stories through their work.

#### Activities

* Establishing and supporting visual guidelines for BCI's brand
* Supporting video creation, mixing, and editing for events
* Assisting with visual aspects of annual reports and ESG reports
* Working on branding narrative and storytelling
* Handling design requests from various teams

#### Differentiating Needs

* Requires simple, intuitive technology
* Prefers structured workflows and task management tools
* Needs clear, visual documentation and SOPs
* Needs to collaborate with external partners

#### Pain Points

* Device restart issues: Macs can revert to previous date
* Number of authentication steps
* Challenges sharing files with different teams
* Limited techs with Mac expertise available

#### Success Enablers

* Completing tasks efficiently
* Having well-structured workflows
* Working within a strong, collaborative team
* Access to cutting-edge tools and tech

#### Digital Profile

**Hardware**:

* Mac Laptop
* Power User Package (modified for Mac; external drive)
* Professional Monitors (colour-accurate displays)
* Input Devices (specialized keyboards, drawing tablets and accessories)
* Audio/Visual Equipment (professional headsets, cameras, lighting for content creation)

**Applications**:

* Same as Baseline BCIer, plus:
* Adobe Creative Cloud
* Figma
* Brand Asset Libraries
* Miro, Dropbox
* Camera software

**Access \& Security**:

* Moderate sensitivity
* Access to brand assets, cloud storage, and shared libraries
* IP protection and version control are key
* Frequent external collaboration

**Communication**:

* Prefers asynchronous updates (not live meetings)
* Wants advance notice of changes to software, storage, or file access workflows
* Values clear, visual instructions

**Support**:

* Same as Baseline BCIer, plus:
* Visual, often asynchronous
* Values documentation with images

**Work Location**: 80% Office, 20% Remote

#### Making it Real

|Key Moments|How Technology Can Help|
|-|-|
|File sizes and sync issues slow creative workflows|Provide cloud tools with fast sync and large file support|
|Needs color-accurate displays and input accessories|Equip with 4K monitors, drawing tablets, and ergonomic tools|
|Iterates with cross-functional teams|Ensure access to shared design systems, seamless collaboration tools|
|Presents work in high-fidelity formats|Support secure A/V connectivity and real-time presentation tools|

\---

### Technologist

**"Kaveh (Kav) Shamsi" - The Technologist**

#### Overview

* **Found in**: CD\&O, HR, FN, Tech, PE, and some other areas
* **Mindset**: Drives change through smart solutions and strong partnerships
* **Motto**: "Build smart, partner early, drive change."

#### Description

The Technologist is a highly skilled problem-solver and enabler found across many corners of the technology organization. Their work is often invisible to the business while being foundational.

They are champions of change and innovation, serving as the connective tissue between strategy and execution, working to modernize legacy systems, improve operational resilience, and simplify experiences.

They have a desire to partner—with each other, with the business, and with frontline teams. They believe technology should be responsive, not restrictive.

#### Activities

* Designing, evaluating, or governing enterprise systems, architecture, and digital experiences
* Enhancing internal processes, workflows, or services through automation, integration, or simplification
* Supporting operational stability and end-user productivity across platforms, infrastructure, and devices
* Driving innovation through experimentation, pilot programs or introduction of emerging tools
* Ensuring alignment with security, compliance, and enterprise standards across all technology initiatives

#### Differentiating Needs

* Elevated permissions and access
* May need to bypass or customize some security controls (within BCI policy)
* Receives deeper technical briefings than general BCI staff
* VMs/development systems, internal APIs and systems integrations
* Fast, low-friction paths for POCs

#### Pain Points

* Barriers to experimentation: request-heavy processes make it difficult to test/iterate. Existing frameworks are built for production, not ideation
* Lack of clear prioritization across projects leads to constant task switching and limited focus time for innovation
* Security processes or requirements can feel unclear and difficult to navigate
* Disconnected systems and platforms require manual workarounds, reducing efficiency and increasing complexity

#### Success Enablers

* Freedom to experiment in test environments
* Visibility into business priorities and challenges
* Being trusted to shape solutions, not just build them
* Lightweight tools and processes for early innovation

#### Digital Profile

**Hardware**:

* Same as Baseline BCIer, enabled with admin permissions
* High performance desktop optional
* Power User Package; access to VMs, jumphosts, additional monitors
* No special peripheral requirements

**Applications**:

* Same as Baseline BCIer, plus:
* Jira, Confluence
* Internal dev programs
* AI coding

**Access \& Security**:

* Privileged access (e.g., CSA accounts)
* Requires secure environments and admin rights for tools
* Remote access for troubleshooting

**Communication**:

* Prefers asynchronous updates and documentation-first comms, real-time only when needed

**Support**:

* Advanced technical escalation paths
* Self-service and documentation access
* Provisioning and deprovisioning efficiency

**Work Location**: 80% Office, 20% Remote

#### Making it Real

|Key Moments|How Technology Can Help|
|-|-|
|Needs to test or prototype an idea quickly|Enable low-barrier access to sandbox environments and tools|
|Blocked by long approval processes for simple tasks|Streamline service request flows for internal innovation|
|Security policy blocks work|Clarify decision logic and promote secure, fast exception paths|
|Struggles to track shifting project priorities|Provide dashboards and tooling that surface project and access status|

\---

### Data Cruncher

**"Noah Wells" - The Data Cruncher**

#### Overview

* **Found in**: Corporate Data \& Operations, Finance, PM, PE, ISR
* **Mindset**: They value curiosity to explore, rigor to validate, clarity to communicate, and purpose to guide their work
* **Motto**: "In data we trust, insight we deliver."

#### Description

The Data Cruncher is a highly analytical professional whose day revolves around extracting meaning from large volumes of complex, multi-source data. They are power users of Excel, Python, SQL, Power BI, and other analytical platforms.

They thrive in quiet, uninterrupted environments and often work independently for long stretches. Version control, data lineage, and the ability to replicate and audit analyses are top priorities.

#### Activities

* Analyzes large datasets and builds models (Python, R, SQL, Power BI)
* Develops dashboards and forecasting tools
* Cleans and preprocesses raw data to ensure quality and consistency
* Extracts data from internal systems and transforms it for insight
* Collaborates with stakeholders on data needs
* Monitors data performance metrics and refines analytical approaches

#### Differentiating Needs

* Data analysis software
* Strong device specs, extra storage
* Role-based, auditable access to data sources
* Low-touch, high performance IT experience
* Self-serve support options for advanced types

#### Pain Points

* Delays in tool or data access
* Performance issues when processing large files
* Poor data documentation or unclear ownership
* Security protocols blocking analysis workflows
* Interruptions during focused work

#### Success Enablers

* Fast access to datasets and environments
* High performance computing; no lags
* Trusted sources with documentation
* Minimal interference from IT once set up

#### Digital Profile

**Hardware**:

* High-performance laptop
* Power User Package (high-performance laptop or workstation, multiple monitors, enhanced peripherals)
* May have unique input and ergonomic needs depending on role

**Applications**:

* Same as Baseline BCIer, plus:
* Python, R, Jupyter
* Excel
* SQL tools
* Power BI

**Access \& Security**:

* Access to internal databases and modeling tools
* Requires data encryption
* Role-based access
* Secure sandboxing environments

**Communication**:

* Precise, technical messages via email
* Prefers async explanations
* Relevance to tools or data access is key

**Support**:

* Analytical
* Prefers deep self-help but needs quick access to experts

**Work Location**: 80% Office, 20% Remote

#### Making it Real

|Key Moments|How Technology Can Help|
|-|-|
|Data access is inconsistent or siloed|Centralize access with controlled, role-based data platform access|
|Tools crash under large workloads|Equip with high-performance machines, scalable processing tools|
|Unclear where the data originated or if it's reliable|Add tracking to data sources to keep things organized and traceable|
|Jumps across portfolios or files often|Automate access changes and reduce re-request fatigue|

\---

### Executive

**"Sam Ward" - The Executive**

#### Overview

* **Found in**: All Departments
* **Mindset**: Big-picture thinker, high-stakes decision-maker, and relentless driver of performance and innovation
* **Motto**: "Decide. Lead. Deliver."

#### Description

The Executive operates at the intersection of strategy, decision-making, and execution. As a key driver of BCI's success, they are responsible for making high-stakes decisions that influence investment strategies, organizational priorities, and long-term business growth.

With a relentless focus on results, the Executive moves between broad vision and tactical execution, driving alignment across multiple teams and business areas. They expect seamless, intuitive, and highly secure technology that enhances their workflow without interruptions.

#### Activities

* Directing investment, operational, and corporate strategies at an enterprise level
* Engaging with board members, investors, clients and internal leadership
* Ensuring regulatory adherence and managing reputational risk
* Championing new technologies, investment strategies and process improvements
* Shaping organizational culture and building high-performance teams
* Speaking at industry events, client meetings, and government engagements

#### Differentiating Needs

* Always on, Always-Mobile
* Executive-level access of investment and financial data
* Simplified, automated workflows
* Concise, strategic communication

#### Pain Points

* When too much information is provided
* Security vs accessibility
* Laptops without the ability to sleep
* Outlook calendar and permissions
* Apps that don't work on mobile devices
* Application updates at inopportune times, without the ability to postpone

#### Success Enablers

* Real-time, curated insights
* Seamless and effortless mobile experience
* High-touch, VIP support, proactive alerts
* Effortless remote and travel connectivity

#### Digital Profile

**Hardware**:

* Standard laptop, Tablet, Mobile Phone
* Executive Package (portable accessories in addition to computing devices)
* Mobile Package for travel (adding options for portable monitor, privacy screens, folding mouse)
* Teams desk phone (optional)
* Screen and MTR in-office

**Applications**:

* Same as Baseline BCIer, plus:
* Diligent
* Email Delegation

**Access \& Security**:

* Requires secure mobile access
* Frequent delegation of access
* High privilege levels

**Communication**:

* Concise, high-level summaries (email or dashboard format)
* Minimal frequency; only when strategic tools or access is affected
* Admins often serve as the point of contact

**Support**:

* High-touch, often through Executive Assistant or Admins
* Fast escalation required

**Work Location**: 70% Office, 20% Remote, 10% Travel

#### Making it Real

|Key Moments|How Technology Can Help|
|-|-|
|Difficult to approve items while traveling|Ensure apps have a robust mobile experience that reduces laptop use|
|Misses messages across tools|Provide one place to view key updates, with smart reminders|
|Needs secure access to sensitive board or deal docs|Provide streamlined, secure access via trusted devices and apps|
|Device issues interrupt high-priority work|Offer VIP support and ensure backup devices/peripherals|

\---

### Board Member

**"Scott Whitman" - The Board Member**

#### Overview

* **Found in**: Appointees to BCI Board
* **Mindset**: They think long-term, act wisely, and govern ethically, demand accountability

#### Description

Appointed Board Members sit at the highest level of governance within BCI. While they are not employees, they are deeply embedded in BCI's ecosystem and must be treated as trusted internal stakeholders.

The Board meets quarterly; additional meetings arranged as required. They are not involved in making investment decisions but are actively involved in ensuring that all key operational risks and investment risks are analyzed by BCI and reported to clients. They prefer minimal interaction with complex systems, expecting clean, mobile-friendly experiences that are fast, secure, and intuitive.

#### Activities

* Oversees risk management and fulfils their responsibilities under the Public Sector Pension Plans Act
* Appoints the CIO and CEO, sets their renumeration, and reviews and monitors their performance
* Oversees BCI's operations, establishes an employment classification system and compensation scale, and approves policies, conflict of interest guidelines, auditors, the business plan, and the annual budget
* Prepares for meetings via secure digital tools

#### Differentiating Needs

* Ultra-secure, read-only access to sensitive materials
* Minimal but highly polished interfaces
* Clear onboarding with minimal maintenance
* Support through Senior Governance Counsel \& Corporate Secretary
* Minimal comms except when needed

#### Pain Points

* Difficult or multi-step logins
* Poor mobile/tablet compatibility
* Last-minute changes not communicated
* Not being extended white-glove IT support

#### Success Enablers

* Clear onboarding and access within 24 hours
* Minimal friction from device setup to delivery
* Dedicated point of contact for troubleshooting
* Efficient use of their time

#### Digital Profile

**Hardware**:

* iPad
* Optional standard laptop
* Apple keyboard and other optional mobile accessories
* Travel/Remote Considerations: Frequent travel; expects frictionless mobile access and stability

**Applications**:

* Same as Baseline BCIer, plus:
* Diligent Boards
* Adobe
* Outlook for iOS

**Access \& Security**:

* Highest security protocols
* Read-only access
* Limited use of systems

**Communication**:

* Concise, executive summaries via email or board tools
* No daily communications
* Comms via corporate secretariat

**Support**:

* VIP support

**Work Location**: 90% Remote, 10% Office

#### Making it Real

|Key Moments|How We Can Help|
|-|-|
|Multi-factor login confuses non-technical members|Offer guided login support and VIP service|
|Inconsistent device experience at home vs boardroom|Preconfigure tablets to perform across board locations|
|No access to a live tech resource for support|Extend VIP support hotline for urgent tech help|
|Access issues to board packages before governance call|Provide secure, one-click access to board content|

\---

## Implementation Notes

### Making it Real: Key Moments \& Technology Support

Each persona has specific "key moments" where technology can make a significant impact:

1. **Role Mapping/Provisioning Table**: Currently under development to map persona/department layers to specific hardware and provisioning needs
2. **Automation**: Enable streamlined onboarding based on persona type
3. **Business Rules**: Document tech packages and optional equipment per persona
4. **Collaboration Required**: Full implementation requires partnership with all departments

### BCI Color Palette (for visualizations)

* **Primary**: #00365B
* **Secondary**: #00ABBD
* **Secondary Palette**: #696F78, #457B96, #C0CAAB, #4A317E, #FDB736, #DC642B
* **Data Color Hierarchy**: Use colors in order as listed
* **De-emphasis**: #BFBFBF

\---

## About This Document

**Version**: 1.0  
**Organization**: British Columbia Investment Management Corporation (BCI)  
**Purpose**: Technology's BCI Persona Library - A comprehensive framework for understanding and serving BCI's diverse technology users

This Persona Library represents a foundational framework for technology planning and service design at BCI, helping ensure that technology solutions are designed with real users in mind, not abstract requirements.

\---

*Note: This document is derived from BCI's internal Persona Library and contains confidential information. The views and opinions expressed are those of BCI Technology team.*

