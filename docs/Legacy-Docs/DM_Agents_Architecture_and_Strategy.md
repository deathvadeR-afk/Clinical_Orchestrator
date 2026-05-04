# DM AGENTS

### *Agentic AI for Automated Data Management in Clinical Research*

| **MVP** | **System** | **Tech Stack** |
|---|---|---|
| Implementation Plan | Architecture Design | Open Source Tools |

*Client Demo Edition | Confidential | 2025*

---

## 1. Executive Summary

This document defines the complete MVP implementation plan and high-level system architecture for the DM Agents platform — an agentic AI system designed to automate the most labour-intensive data management tasks in clinical drug trials. The MVP is scoped for an 8-week build cycle, targeting a client demonstration that proves three core agent capabilities on realistic synthetic trial data.

> ### 🎯 MVP Demo Objective
>
> Demonstrate three fully functional AI agents operating in parallel on a simulated Phase III oncology trial:
>
> 1. **eCRF Design Agent** — reads a protocol document and auto-generates a CDISC-mapped database structure
> 2. **Query Management Agent** — ingests messy synthetic clinical data and auto-generates, prioritises, and resolves data queries
> 3. **Risk Monitoring Agent** — continuously scores clinical sites and patients for risk, surfacing alerts on a live dashboard
>
> All agents run with human-in-the-loop review checkpoints and a shared feedback logging mechanism.

### 1.1 Guiding Principles for MVP

- **Open source only:** All core infrastructure, frameworks, and models are open source or freely available. Zero proprietary licensing costs for the demo.
- **Locally deployable:** The entire stack runs on a single machine (laptop or demo server) via Docker Compose. No cloud dependency during the demo.
- **Modular architecture:** Each agent is independently containerised and replaceable. Adding new agents post-demo requires no changes to the core orchestration layer.
- **Human oversight baked in:** Every agent action surfaces in a review queue before it is committed — satisfying regulatory expectations of human oversight.
- **Realistic demo data:** Synthetic patient data generated programmatically mimics a real oncology trial, including intentional data quality issues for agents to catch.

| **Metric** | **Target Value** |
|---|---|
| Build timeline | 8 weeks (40 working days) |
| Team size | 2–3 engineers (1 backend/AI, 1 AI/ML/data, 0.5 DevOps) — no dedicated frontend engineer needed |
| Demo duration | 30–45 minutes live walkthrough |
| Agents in MVP | 3 (eCRF Design, Query Management, Risk Monitoring) |
| Infrastructure cost | $0 (open source, local deployment) |
| LLM backend | Groq API (llama-3.1-8b-instant & llama-3.3-70b-versatile, no local GPU required) |
| Primary language | Python 3.11 throughout — backend, agents, AND frontend (Streamlit) |
| Frontend | Streamlit — no JavaScript, no npm, no build step, no TypeScript |

> ### 🔄 Revised Architecture Decisions (v3)
>
> The following four decisions were made after initial planning to simplify the MVP build:
>
> 1. **CrewAI REMOVED** — LangChain + LangGraph only. CrewAI adds coordination overhead that is unnecessary for 3 agents at MVP stage. A lightweight Python orchestrator handles agent sequencing instead. CrewAI can be reintroduced in Phase 2 when autonomous inter-agent delegation is genuinely needed.
>
> 2. **Ollama REPLACED by Groq API** — The local LLM runtime is removed entirely. Groq provides a single OpenAI-compatible API endpoint to access Llama 3.1 8B, Llama 3.3 70B, and others in the cloud. Swap is a 2-line code change. Embeddings use sentence-transformers (CPU-only, ~500MB, no GPU). This eliminates the hardware bottleneck.
>
> 3. **Nginx REMOVED entirely** — With Streamlit as the frontend, there is no React production build to serve and no CORS problem to solve. Streamlit calls FastAPI server-side via Python httpx — the browser never makes cross-origin requests. Nginx is not needed at any stage, including the demo build.
>
> 4. **React/TypeScript REPLACED by Streamlit** — The entire frontend build toolchain (Vite, TypeScript, npm, shadcn, TanStack, Zustand, React Router) is eliminated. Streamlit builds the full interactive dashboard in pure Python. No dedicated frontend engineer required. The entire stack is now Python end-to-end.

---

## 2. MVP Scope Definition

The MVP is intentionally constrained to three agents that best demonstrate the platform's value proposition to a clinical research client. Scope decisions were made to maximise visual impact, technical credibility, and feasibility within 8 weeks.

### 2.1 In Scope

#### Agent 1 — eCRF Design Agent

- Upload a clinical trial protocol PDF or DOCX
- LLM extracts key data domains: demographics, vitals, labs, adverse events, efficacy endpoints
- Auto-generate eCRF field list with data types, permissible values, and CDISC CDASH mappings
- Generate edit check rules (range checks, logic checks, missing data flags)
- Output: structured JSON eCRF specification + human-readable HTML preview
- Human review screen: accept / modify / reject individual fields before finalising

#### Agent 2 — Query Management Agent

- Ingest synthetic clinical dataset (CSV/Excel) representing raw eCRF data from 10 simulated sites
- Identify data quality issues: out-of-range values, inconsistencies, missing required fields, implausible combinations
- Auto-generate structured query text with severity classification (Critical / Major / Minor)
- Suggest probable query resolution based on historical patterns
- Auto-close queries where resolution confidence exceeds threshold (configurable)
- Query dashboard: open / pending / closed query counts by site, field, and severity

#### Agent 3 — Risk Monitoring Agent

- Continuously score 10 simulated clinical sites using ML risk model
- Risk dimensions: data completeness, query rate, protocol deviation frequency, visit compliance, data entry timeliness
- Site risk dashboard: colour-coded heat map (green / amber / red) with drill-down
- Automated alert generation for sites crossing risk thresholds
- Patient-level risk flagging for outlier behaviour

#### Shared Infrastructure (All Agents)

- Multi-agent orchestration layer (LangGraph) coordinating agent execution with human-in-the-loop interrupt support
- Lightweight Python orchestrator managing agent sequencing and handoffs (replaces CrewAI for MVP)
- Shared vector knowledge base (ChromaDB) storing CDISC standards and protocol context
- Embeddings via sentence-transformers running locally on CPU (nomic-embed-text-v1.5, ~500MB)
- Human review queue with approve / reject / escalate workflow
- Feedback logging: every human correction captured and stored
- Streamlit dashboard: multi-page Python app connecting to FastAPI via server-side httpx calls — no browser CORS, no npm, no build step
- REST API with FastAPI exposing all agent actions — consumed by Streamlit server-side, not the browser
- Real-time activity polling via Streamlit's `st.rerun()` loop and `streamlit-autorefresh` component

### 2.2 Out-of-Scope Features — Rationale, Alternatives & Why Each Alternative Was Chosen

The seven features below were deliberately excluded from the MVP scope. For each, the core blocker is explained, a practical alternative is defined, and the reasoning behind choosing that specific alternative over other options is given. This section serves as a decision log that can be presented to the client to demonstrate that each deferral was a considered architectural decision, not an oversight.

---

#### 1 — Live RAVE / Medidata API Integration

*Deferred to Phase 2*

**Why It Is Out of Scope**

Integrating with Medidata RAVE is blocked by three compounding constraints that cannot be resolved within the MVP timeline, regardless of engineering effort.

- **Contractual access:** RAVE API credentials require a formal enterprise agreement with Medidata, sandbox provisioning through their partner programme, and in most cases a signed data access agreement. Enterprise procurement typically takes weeks to months and cannot be accelerated for a demo build.
- **Technical complexity:** The RAVE REST API (Medidata Rave Web Services / MAWS) uses non-standard authentication and returns data in study-specific XML structures driven by Object Identifiers (OIDs) that are unique to each trial database. There is no generic endpoint — every query requires prior knowledge of the specific database structure being queried.
- **Patient data and compliance risk:** Any integration with a real RAVE instance — even a sandbox with loaded dummy data — brings the system into scope for ICH E6 GCP compliance, data residency requirements, and potentially HIPAA or GDPR obligations. Opening this regulatory scope for an MVP demo is disproportionate and carries legal risk.

**The Alternative: Structurally Authentic Mock RAVE API**

A custom FastAPI mock server pre-seeded with 200 synthetic subjects across 10 sites, built to return responses that are byte-for-byte identical in JSON/XML structure to real RAVE API responses. Medidata publishes its API response formats in publicly available developer documentation — no credentials required to study the structure. The mock exposes the same endpoint paths (`/api/rave/subjects`, `/api/rave/forms`, `/api/rave/datapoints`) that the real RAVE API would serve, with realistic field names, OID references, and pagination behaviour.

- For the demo upgrade: Medidata provides a free Rave Developer Community (RDC) sandbox available to partners and developers without a full enterprise contract. This is worth registering for — if access is granted, a single read-only query to a pre-loaded dummy study in the real RDC can be shown during the demo, with all agent processing still running against the synthetic dataset. This gives the client a genuine RAVE endpoint in the demo without real patient data.

> **🎯 Decision Rationale**
>
> *Option considered but rejected — Build against a generic FHIR server (HAPI FHIR):* FHIR is a different standard from RAVE's data model. Demonstrating FHIR integration would confuse the client, who specifically uses RAVE, and would require rebuilding the integration layer for RAVE in Phase 2 anyway. No time saved, misleading demo.
>
> *Option considered but rejected — Use a third-party EDC that offers free sandbox access (e.g., OpenClinica):* OpenClinica is a legitimate open-source EDC, but the client's environment is RAVE. Demonstrating with OpenClinica creates a false impression about integration complexity and does not reflect the real production path.
>
> **Chosen: Structurally authentic Mock RAVE** — because the demo narrative is about agent intelligence, not about the data source. A mock that returns real RAVE-formatted data is indistinguishable from the real thing from the agent's perspective. The swap from mock to real is a single URL and credential change. This is the most honest and most client-appropriate approach.

---

#### 2 — Medical Coding Automation (MedDRA / WHO Drug)

*Deferred to Phase 2*

**Why It Is Out of Scope**

- **Licensing barrier:** MedDRA and WHO Drug Dictionary are commercially licensed dictionaries. MedDRA is distributed by MSSO under a paid annual licence with a signed agreement. WHO Drug is similarly restricted. Neither dictionary can be redistributed, embedded in software, or included in a demo without violating the licence terms. There is no open-source equivalent that regulators accept for clinical trial submissions.
- **Domain complexity:** Accurate autocoding requires fuzzy string matching, synonym lookup, hierarchical term navigation (PT → HLT → HLGT → SOC in MedDRA), and disambiguation of multi-component terms, abbreviations, and misspellings. Industry tools like Medidata Coder have been refined over decades. A hastily built MVP autocoder that performs poorly would undermine confidence in the entire platform.
- **Regulatory sensitivity:** Miscoded adverse events in a regulatory submission can trigger a Complete Response Letter from the FDA — a request for resubmission that costs months and millions of dollars. This is not ground for experimental AI outputs without extensive validation.

**The Alternative: Two-Part Approach**

**Part A — OMOP / Athena Vocabulary Coding (Demo-safe, open licence)**

The OHDSI Athena vocabulary system is the open-source equivalent of MedDRA/WHO Drug used in real-world evidence research and increasingly in clinical trial analytics. Athena provides standardised medical concept vocabularies under an open Creative Commons licence, freely downloadable with no commercial restriction. The coding agent maps adverse event free-text terms to OMOP concept IDs, demonstrating the full disambiguation and hierarchical mapping logic.

**Part B — Verbatim Term Clustering with Human Coder Review**

Independently of dictionary access, the LLM groups similar free-text adverse event verbatim terms into clusters — for example, grouping 'dizziness,' 'dizzy spells,' 'lightheadedness,' and 'vertigo' into a proposed cluster with a suggested preferred term. A human medical coder reviews the cluster and assigns the final MedDRA code. This is demonstrable without any licensed dictionary and is architecturally sound: the same clustering engine plugs directly into MedDRA in Phase 2 when the licence is in place.

> **🎯 Decision Rationale**
>
> *Option considered but rejected — Use a MedDRA trial licence for the demo:* Trial licences do exist but typically require a formal application, a defined legitimate use case, and take several weeks to process. Even if granted, using MedDRA in the demo system raises the question of what happens to the licence after the demo — if the client does not already hold an MedDRA licence, demonstrating a feature they cannot legally run in their own environment is counterproductive.
>
> *Option considered but rejected — Scrape MedDRA terms from public sources:* MedDRA terms appear in public FDA safety reports and academic literature. Reconstructing the dictionary from these sources violates the licence terms and produces an incomplete, unmaintained dataset. Regulatory risk is unacceptable.
>
> **Chosen: OMOP + verbatim clustering** — because Part A (OMOP) demonstrates the full technical capability — LLM-driven term mapping, hierarchical vocabulary navigation, confidence scoring — in a legally clean way. Part B (clustering) demonstrates the highest-value step in the actual workflow: the AI eliminating 80% of the coder's manual search effort. Together, they make a complete and credible demo without touching MedDRA.

---

#### 3 — SDTM / ADaM Dataset Generation

*Deferred to Phase 2*

**Why It Is Out of Scope**

- **Derivation complexity:** SDTM mapping requires explicit, validated derivation rules for every submission variable — rules that are trial-specific, therapeutic area-specific, and must comply with the FDA's Technical Conformance Guide (hundreds of pages, updated regularly). These rules cannot be generalised or inferred by an LLM without a formal mapping specification document.
- **ADaM dependency on the Statistical Analysis Plan:** ADaM derivations — baseline values, change from baseline, analysis flags, imputation rules — are defined in the SAP written by biostatisticians. Generating ADaM datasets without the SAP produces datasets that are mathematically wrong and would fail Pinnacle 21 conformance checks, which is worse than generating no dataset at all.
- **Validation burden:** Both SDTM and ADaM datasets must pass automated conformance checks (Pinnacle 21 or xportr/metacore) before FDA submission. A conformance failure delays submission. Building generation logic without simultaneously building validation is architecturally incomplete.

**The Alternative: Two-Part Approach**

**Part A — Automated Annotated CRF Generation**

The annotated CRF (aCRF) is an FDA-required submission document that maps every eCRF field to its SDTM domain and variable name. Currently produced manually by data managers, it is a natural output of the eCRF Design Agent: once fields are approved with CDASH mappings, the agent generates the SDTM annotation layer and produces the aCRF as a formatted PDF. This is a real, high-value deliverable that saves significant data management time and does not require generating actual submission datasets.

**Part B — CDISC Rules Engine Conformance Checking**

CDISC maintains an open-source `cdisc-rules-engine` on GitHub, accepted by the FDA as a reference implementation for submission conformance checking. The agent takes a pre-built demo SDTM dataset (one of several public example datasets CDISC provides), runs it through the rules engine, and produces a conformance report flagging violations with explanations and suggested corrections. This demonstrates the quality validation capability — the most client-visible part of the SDTM process — without needing to generate the dataset from scratch.

> **🎯 Decision Rationale**
>
> *Option considered but rejected — Generate SDTM from scratch using LLM with CDISC IG as context:* Tested in prototype — LLM-generated SDTM datasets consistently fail Pinnacle 21 conformance at a rate that would embarrass the demo. The mapping logic requires precision that LLMs cannot reliably achieve without trial-specific derivation specifications. The risk of a failed conformance check in the demo is too high.
>
> *Option considered but rejected — Use the open-source cdisc4j library for SDTM generation:* cdisc4j provides Java-based SDTM dataset building primitives but still requires hand-written derivation rules per trial. No reduction in complexity — just a different language.
>
> **Chosen: Annotated CRF + conformance checking** — because the aCRF is a tangible regulatory deliverable that exists in every submission and is currently 100% manual. Showing it auto-generated from eCRF approval outputs is immediately impactful. The conformance checking demo shows AI operating on real CDISC datasets with real regulatory tooling — both are credible, complete, and low-risk to demonstrate.

---

#### 4 — Multi-Tenant User Management & SSO

*Deferred to Phase 2*

**Why It Is Out of Scope**

- **Architectural complexity:** Multi-tenancy requires row-level security policies across every table in PostgreSQL, tenant-aware middleware throughout the entire API stack, and careful session management. These decisions must be made correctly upfront — retrofitting multi-tenancy into a single-tenant system is one of the most painful refactors in software engineering and almost always requires a full data model redesign.
- **Enterprise IdP access required for SSO:** SAML 2.0 and OpenID Connect integrations with corporate identity providers (Okta, Azure AD, Ping Identity) require access to the client's IdP configuration — metadata URLs, client IDs, secrets — which the client controls and which cannot be replicated in a demo environment without client involvement.
- **Disproportionate build effort:** Implementing correct multi-tenancy and SSO for a demo with a single trial and no real users consumes engineering time that delivers zero visual impact in the client presentation. The demo value of showing a login screen is not worth the weeks of backend work.

**The Alternative: Simplified JWT Role-Based Access Control (RBAC)**

Three roles — Admin, Data Manager, and Reviewer — each with clearly differentiated permissions in the Streamlit UI, implemented with FastAPI's built-in JWT (JSON Web Token) dependency injection and a `roles` column in the users table. This takes approximately two days to build and is visually convincing in the demo: show the same dashboard logged in as a Reviewer (read-only, review queue visible, approve/reject available, no agent trigger buttons) versus a Data Manager (full agent trigger access, settings visible).

- **Keycloak as Phase 2 SSO preview:** Keycloak is a mature open-source identity server supporting SAML, OIDC, and LDAP federation, running as a Docker container with under 500MB image size. Adding a Keycloak service to `docker-compose.yml` takes one day. Even showing the Keycloak login screen in the demo — even if not fully wired to all permissions — signals to the client that the enterprise SSO path is understood and implemented.

> **🎯 Decision Rationale**
>
> *Option considered but rejected — Build full multi-tenancy from the start:* The MVP has one trial, one team, and zero real users. Full multi-tenancy adds weeks of backend complexity for zero demo value. Premature multi-tenancy also constrains the data model in ways that may not match what the client ultimately needs. Better to establish the single-tenant model clearly and migrate to multi-tenancy with the client's actual data model in hand.
>
> *Option considered but rejected — Use Streamlit's built-in authentication (streamlit-authenticator):* streamlit-authenticator provides a simple username/password widget but has no concept of roles, no JWT, and no integration path to enterprise SSO. It is adequate for a personal project but would look amateurish to an enterprise client and would need to be ripped out completely in Phase 2.
>
> **Chosen: JWT RBAC + Keycloak preview** — because JWT RBAC is the correct production pattern (FastAPI's `OAuth2PasswordBearer` dependency injection is the same mechanism used in production systems) and it takes only two days. Keycloak in the demo compose file signals enterprise-readiness without the full implementation cost. The client sees the right architecture, not a shortcut.

---

#### 5 — Full Audit Trail & 21 CFR Part 11 Compliance

*Deferred to Phase 3*

**Why It Is Out of Scope**

- **Validation documentation, not just code:** 21 CFR Part 11 compliance is not achieved by writing code — it is achieved by producing a validated system with documented evidence. This requires a Validation Master Plan, Installation Qualification (IQ), Operational Qualification (OQ), and Performance Qualification (PQ) documentation, a formal change control process for every subsequent code modification, and a Traceability Matrix linking every requirement to a test case. This documentation effort takes months and requires quality assurance personnel with GxP validation experience — a resource category entirely outside the MVP team.
- **Cryptographic audit trail complexity:** A true Part 11 audit trail is append-only and tamper-evident — it must be impossible for even a database administrator to alter historical records. This requires either a write-once storage architecture (immutable S3 buckets, blockchain-adjacent append logs) or cryptographic chaining of audit records, neither of which is proportionate to an MVP.
- **Electronic signature controls:** Part 11 electronic signatures require two distinct identification components (username + password minimum), a signed manifest linking the signature to the specific record version, and controls preventing signature reuse across documents. Implementing this correctly for every agent action that constitutes a regulated record is a significant design effort.

**The Alternative: Part 11-Ready Audit Architecture**

A PostgreSQL `audit_log` table implemented via FastAPI middleware and PostgreSQL triggers, capturing every write operation to regulated tables: table name, record ID, operation type (INSERT/UPDATE/DELETE), old values (JSONB), new values (JSONB), user ID, timestamp, and the agent or human action that caused the change. This is the correct technical foundation for Part 11 compliance — the data structure is right, the capture is comprehensive, and the records are immutable from the application layer (only database triggers can write to the audit table, never the application).

- **Password re-confirmation for critical actions:** A simple second-factor pattern — where the user must re-enter their password to confirm database lock, query auto-close rule changes, or agent approval of critical fields — represents the spirit of Part 11 electronic signature controls and is demonstrably implementable in two days.
- **Audit log viewer in Streamlit:** A dedicated audit page showing a filterable, chronological log of all system actions — who did what, when, to which record, and what the record contained before and after — is a visually impressive demo element that shows the client the compliance foundation is in place.

> **🎯 Decision Rationale**
>
> *Option considered but rejected — Claim Part 11 compliance in the demo:* Misrepresenting compliance status to a pharmaceutical client is a regulatory and commercial liability. Sophisticated clinical operations teams will ask precise questions about validation documentation. Claiming compliance without the documentation to support it is worse than being transparent about the phased approach.
>
> *Option considered but rejected — Use an off-the-shelf validated platform layer (e.g., Veeva Vault as the compliance backbone):* Veeva Vault is a Part 11 validated content management platform, but integrating the MVP agents into it would require the Vault API, a Veeva customer account, and would constrain the architecture in ways incompatible with the open-source MVP approach.
>
> **Chosen: Part 11-ready architecture** — because the distinction between 'Part 11-ready' and 'Part 11-compliant' is honest, credible, and strategically correct. Telling the client 'we have built the technical foundation correctly — the audit trail captures everything Part 11 requires; what remains is producing the validation documentation' is a mature, enterprise-appropriate answer. It also means the Phase 3 compliance effort is documentation rather than re-architecture, which is a much more manageable scope.

---

#### 6 — Fine-Tuning / RLHF on Proprietary Data

*Deferred to Phase 3*

**Why It Is Out of Scope**

- **No labelled training data yet:** Fine-tuning requires thousands of validated (input, correct output) pairs — protocol sections paired with correct CDASH mappings, raw data values paired with correct query text, site metrics paired with validated risk assessments. These examples must come from real clinical trials and be validated by clinical data management experts. The MVP operates on synthetic data and has zero real validated outputs to train on.
- **Computational infrastructure not proportionate:** Fine-tuning Llama 3.1 70B requires multiple A100 or H100 GPUs running for days. This is cloud compute costing thousands of dollars per training run — entirely disproportionate for an MVP that has not yet validated whether the base model outputs are acceptable to the client.
- **RLHF operational overhead:** Reinforcement Learning from Human Feedback requires a human preference labelling pipeline at scale — humans comparing pairs of model outputs and indicating which is better, systematically, over weeks to months. This is a continuous operation, not a one-time build, and requires dedicated annotation staff or a managed annotation service.

**The Alternative: Two-Part Approach**

**Part A — Dynamic Few-Shot Prompting via ChromaDB (Immediate, MVP-ready)**

Rather than fine-tuning the model's weights, high-quality (input, output) exemplar pairs are stored in ChromaDB alongside the CDISC standards documents. Before every LLM call, the 3–5 most similar exemplars are retrieved by vector similarity and injected into the prompt context. For structured tasks like eCRF field extraction and query generation, this few-shot RAG pattern consistently outperforms zero-shot prompting and often approaches the performance of a lightly fine-tuned model — without any training cost, any GPU, or any labelled dataset beyond the initial exemplars.

Critically, the `feedback_log` table built in Phase 1 automatically accumulates the training data needed for future fine-tuning. Every human correction becomes a labelled example. After six months of real usage across multiple trials, this table will contain thousands of high-quality, expert-validated training pairs — the exact dataset needed for Phase 3 fine-tuning.

**Part B — LoRA Fine-Tuning of Llama 3.1 8B (Phase 3, when data exists)**

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning technique that can fine-tune a 7B model on a single consumer GPU (RTX 4090, 24GB VRAM) in hours rather than days, at a fraction of the cost of full fine-tuning. Once 500+ labelled examples have accumulated in the `feedback_log`, fine-tuning Llama 3.1 8B with LoRA on the common classification tasks (severity scoring, field type detection, risk dimension calculation) is entirely feasible. The fine-tuned small model handles routine tasks better, faster, and more cheaply than the generic Groq model — reducing both API costs and latency for the most frequent operations.

> **🎯 Decision Rationale**
>
> *Option considered but rejected — Fine-tune a small model (Llama 3.1 8B) immediately on synthetic data:* Fine-tuning on synthetic data produces a model that is good at synthetic data and potentially worse at real clinical data than the base model. It also creates a false baseline — the model appears capable during demo but degrades on real inputs. Training on synthetic data before real data exists is counterproductive.
>
> *Option considered but rejected — Use OpenAI fine-tuning API to fine-tune GPT-4o-mini on exemplars:* This would work technically but creates a hard dependency on a proprietary model and means clinical data (even synthetic data) flows to OpenAI's fine-tuning pipeline. For a clinical research client who will eventually put real patient data into the system, this is a data sovereignty concern worth avoiding from the start.
>
> **Chosen: Few-shot RAG now + LoRA later** — because few-shot RAG is immediately deployable with zero additional infrastructure (ChromaDB is already in the stack), demonstrably improves output quality from day one, and organically builds the training dataset required for Phase 3 fine-tuning. The `feedback_log` simultaneously serves as the human review audit trail and the future training corpus — one mechanism, two purposes. This is the most architecturally efficient path.

---

#### 7 — Phase IV Pharmacovigilance Agents

*Separate Workstream*

**Why It Is Out of Scope**

- **Fundamentally different data sources:** Pharmacovigilance operates on spontaneous adverse event reports (from patients, healthcare providers, and literature), electronic health records from real-world practice, social media signal data, and insurance claims databases. Each source requires its own ingestion pipeline, data standardisation approach, and quality framework — none of which overlaps with the eCRF clinical trial data infrastructure built for the MVP.
- **Different regulatory framework:** Phase IV surveillance is governed by ICH E2E, ICH E2D, and EU GVP (Good Pharmacovigilance Practice) guidelines — an entirely separate regulatory body of knowledge from the ICH E6 GCP guidelines governing clinical trials. The tools, terminology, and regulatory expectations are completely distinct.
- **No available demo data:** Meaningful pharmacovigilance agents require access to the client's proprietary safety database (Argus Safety, Oracle AERS, or similar), post-marketing surveillance reports, and structured ICSR (Individual Case Safety Report) data. None of these are available in open or mock form for an MVP demo without substantial client data sharing.
- **Separate product, separate sale:** Pharmacovigilance is typically managed by a different team within a pharmaceutical organisation than clinical data management — often the Drug Safety or Pharmacovigilance department rather than Clinical Operations. Selling a Phase IV capability is effectively a separate product conversation with a different buyer.

**The Alternative: FDA FAERS Signal Detection Proof of Concept**

The FDA's FAERS (FDA Adverse Event Reporting System) public database is freely available for download as quarterly extract files containing millions of real adverse event reports submitted to the FDA since 1968. No contract, no credentials, no patient consent required — it is public regulatory data. A standalone pharmacovigilance proof-of-concept agent can be built on this data to demonstrate: ICSR ingestion and parsing, disproportionality analysis (Reporting Odds Ratio and Proportional Reporting Ratio — the two standard statistical signals used in pharmacovigilance), LLM-driven signal narrative generation, and a signal detection dashboard.

- **Scope boundary:** This FAERS-based agent is architected as a completely separate Streamlit page and separate FastAPI router — it shares the LLM infrastructure (Groq) and the database (PostgreSQL) but has its own data tables and its own agent pipeline. This modularity makes it a clean addition without contaminating the clinical trial agent architecture.
- **Strategic positioning:** A FAERS demo answers the inevitable client question 'what about post-market surveillance?' with a live demonstration rather than a promise, while being architecturally honest that it is a separate workstream from the Phase II/III DM Agents.

> **🎯 Decision Rationale**
>
> *Option considered but rejected — Simulate pharmacovigilance with synthetic ICSR data:* Synthetic ICSRs are trivial to generate but convey no real signal — the disproportionality statistics are meaningless on made-up data. A client with pharmacovigilance expertise (which many clinical operations teams have) will immediately recognise synthetic safety data and lose confidence in the demo.
>
> *Option considered but rejected — Integrate with VigiBase (WHO global ICSR database):* VigiBase access requires WHO membership and a formal data access agreement. More restricted than FAERS and with no path to a demo-ready dataset without months of access negotiation.
>
> *Option considered but rejected — Bundle Phase IV into the core MVP as a fourth agent:* The data infrastructure is too different. Forcing pharmacovigilance into the clinical trial agent architecture produces a hybrid that is neither a good clinical trial tool nor a good pharmacovigilance tool. Architectural separation is the correct long-term decision.
>
> **Chosen: FAERS standalone proof-of-concept** — because FAERS is real regulatory data, publicly available, and producing credible disproportionality signals on it is genuinely impressive. It answers the client's Phase IV question definitively while keeping the architectures correctly separated. If the client is interested in pursuing it, it becomes a distinct proposal and a distinct contract — protecting revenue and scope for the primary DM Agents engagement.

---

### 2.3 Out-of-Scope Alternatives — Summary

| **Feature** | **Core Blocker** | **MVP Alternative** | **Phase to Fully Implement** |
|---|---|---|---|
| Live RAVE API | Contract, credentials, and patient data compliance risk | Structurally identical Mock RAVE API returning real RAVE-format JSON; RDC sandbox for single live query | Phase 2 |
| Medical Coding (MedDRA/WHO Drug) | Licensed dictionaries — cannot redistribute or embed | OMOP/Athena open-licence coding + LLM verbatim term clustering with human coder review | Phase 2 |
| SDTM/ADaM Generation | Trial-specific derivation rules and SAP dependency; conformance validation burden | Automated annotated CRF generation + CDISC open-source rules engine conformance checking | Phase 2 |
| Multi-Tenancy & SSO | Architecture complexity and enterprise IdP access required | JWT RBAC with 3 roles (2 days to build) + Keycloak container as SSO preview | Phase 2 |
| 21 CFR Part 11 Compliance | Validation documentation effort (IQ/OQ/PQ), not just code | Part 11-ready audit_log architecture + password re-confirmation + Streamlit audit viewer | Phase 3 |
| Fine-Tuning / RLHF | No labelled data yet; GPU budget not proportionate | Few-shot RAG via ChromaDB exemplars now; feedback_log builds training corpus for LoRA fine-tuning later | Phase 3 |
| Phase IV Pharmacovigilance | Different data sources, regulatory framework, and buyer persona | Standalone FAERS-based signal detection proof-of-concept as a separate workstream | Separate track |

---

## 3. Technology Stack — Open Source

Every component in the DM Agents MVP is built on open-source or freely available technology. The stack is selected for maturity, active community support, and suitability for both demo and eventual production scaling.

### 3.1 AI & Agent Layer

| **Component** | **Tool / Library** | **Version** | **Purpose** |
|---|---|---|---|
| Agent Orchestration | LangGraph | 0.2.x | State machine-based multi-agent workflow engine. Manages agent transitions, human-in-the-loop checkpoints, and error recovery loops. Core orchestration framework for all agents. |
| LLM Framework | LangChain | 0.3.x | Core LLM tooling: prompt templates, chains, document loaders, tool calling, and output parsers. Used throughout every agent pipeline. |
| LLM API Gateway | Groq API | REST API | Cloud-based LLM service with OpenAI-compatible endpoint. Provides access to Llama 3.1 8B, Llama 3.3 70B, and others without any local GPU. Pay-per-token, no hardware requirement. |
| Primary LLM Model | Llama 3.3 70B Versatile | via Groq | Main reasoning model for protocol parsing, query generation, and complex classification. Model ID: `llama-3.3-70b-versatile`. Fast inference with excellent quality. |
| Fast/Cheap LLM | Llama 3.1 8B Instant | via Groq | Used for simpler classification tasks (query severity scoring, field type detection) where speed and low cost matter more than depth. Model ID: `llama-3.1-8b-instant`. Very fast. |
| Alternative Model | Llama Scout 17B | via Groq | Optional alternative for specific reasoning tasks. Model ID: `meta-llama/llama-4-scout-17b-16e-instruct`. One env var swap. |
| Embeddings Model | nomic-embed-text-v1.5 | sentence-transformers | Generates vector embeddings for CDISC standards and protocol documents. Runs entirely on CPU via the sentence-transformers library. No GPU, no API cost, ~500MB model download. |
| Vector Store | ChromaDB | 0.5.x | Local persistent vector database for RAG (Retrieval-Augmented Generation) over CDISC docs and protocol context. Queried by all three agents. |
| Agent Coordinator | Python Orchestrator | Custom | Lightweight Python class managing agent sequencing and inter-agent handoffs for the 3-agent MVP. Replaces CrewAI. Callable post-MVP when genuine autonomous delegation is needed. |

### 3.2 Backend Layer

| **Component** | **Tool / Library** | **Version** | **Purpose** |
|---|---|---|---|
| Language | Python | 3.11+ | Primary backend language for all AI, data processing, and API logic. |
| API Framework | FastAPI | 0.115.x | Async REST API framework. Generates OpenAPI docs automatically. Native WebSocket support for real-time agent activity feed. |
| Task Queue | Celery | 5.4.x | Async task execution for long-running agent jobs. Prevents API timeouts. |
| Message Broker | Redis | 7.x | Celery broker and result backend. Also used for caching and real-time pub/sub event streaming. |
| Primary Database | PostgreSQL | 16.x | Stores all trial metadata, agent outputs, query records, risk scores, and feedback logs. |
| ORM | SQLAlchemy | 2.x | Python ORM for PostgreSQL interactions. Async-compatible via asyncpg. |
| DB Migrations | Alembic | 1.13.x | Version-controlled database schema migrations. |
| Data Validation | Pydantic | 2.x | Request/response schema validation and settings management. |
| Data Processing | Pandas / NumPy | 2.x / 1.x | Clinical data ingestion, transformation, and statistical analysis. |
| Data Quality | Great Expectations | 0.18.x | Declarative data validation framework for defining and enforcing data quality rules (edit checks). |
| Synthetic Data | Faker + custom generators | 25.x | Generates realistic synthetic patient data for demo scenarios with seeded errors. |
| Document Parsing | PyMuPDF (fitz) + python-docx | Latest | Extracts text from protocol PDFs and DOCX files for LLM ingestion. |
| LLM Client | openai (Python SDK) | 1.x | OpenAI-compatible Python client used to call Groq. Works identically with Groq's API base URL override. |
| Embeddings Runtime | sentence-transformers | 3.x | Runs the nomic-embed-text-v1.5 embedding model locally on CPU. No GPU or API key needed. Integrated with LangChain via `HuggingFaceEmbeddings`. |
| ML Risk Model | scikit-learn | 1.5.x | Isolation Forest and Random Forest models for site risk scoring. |
| Explainability | SHAP | 0.46.x | Explains ML risk scores — tells the dashboard why a site was flagged. |
| Logging | structlog | 24.x | Structured JSON logging for all agent actions and API calls. |

### 3.3 Frontend Layer — Streamlit

> ### 🐍 Why Streamlit Simplifies the MVP
>
> Streamlit replaces the entire React/TypeScript stack with pure Python. There is no npm, no build step, no TypeScript compilation, no separate frontend Docker container to manage, and no CORS configuration — because Streamlit makes API calls to FastAPI server-side (Python to Python), not from the browser. A data scientist or backend engineer can build and modify the entire dashboard without ever touching JavaScript.
>
> **Trade-off:** Streamlit UIs are less customisable than React and have a simpler interaction model. For an MVP demo showcasing agent capabilities, this is an excellent trade — the UI is built in days, not weeks.

| **Component** | **Tool / Library** | **Version** | **Purpose** |
|---|---|---|---|
| UI Framework | Streamlit | 1.37.x | Multi-page Python web app framework. Renders the entire dashboard from Python scripts. Runs on port 8501, accessible directly in the browser. |
| HTTP Client (server-side) | httpx | 0.27.x | Streamlit pages call FastAPI endpoints server-side via httpx. No browser cross-origin requests — CORS middleware not needed anywhere in the stack. |
| Charts & Visualisation | Plotly | 5.x | Interactive charts rendered via `st.plotly_chart()`. Used for query trend lines, site risk bar charts, and agent activity timelines. |
| Data Tables | Streamlit built-in + `st.dataframe()` | — | Pandas DataFrames displayed as interactive sortable/filterable tables natively in Streamlit. No TanStack Table needed. |
| Real-time Polling | streamlit-autorefresh | 0.1.x | Automatically triggers `st.rerun()` on a configurable interval (e.g., every 5 seconds) to poll FastAPI for new agent events, replacing WebSocket complexity. |
| File Upload | `st.file_uploader()` | Built-in | Protocol PDF/DOCX upload for the eCRF Design Agent. Native Streamlit component, no custom dropzone needed. |
| Forms & Inputs | `st.form()`, `st.selectbox()`, `st.text_area()` | Built-in | Human review queue interactions — approve/reject decisions, query resolution inputs, confidence threshold settings. |
| Styling | `st.markdown()` + custom CSS | Built-in | Streamlit supports injecting custom CSS via `st.markdown(unsafe_allow_html=True)` for brand colours and layout tweaks. |
| State Management | `st.session_state` | Built-in | Streamlit's built-in session state dict manages UI state across reruns (selected trial, current page, pending review items). |
| Multi-page Navigation | Streamlit Pages (`pages/` directory) | 1.37.x | Each agent has its own `.py` file in the `pages/` folder. Streamlit auto-generates the sidebar navigation from file names. |
| Risk Heat Map | Plotly `px.density_heatmap` / `go.Heatmap` | 5.x | Site risk heat map rendered as an interactive Plotly heatmap with colour scale (green/amber/red). |
| SHAP Visualisation | SHAP + matplotlib + `st.pyplot()` | 0.46.x / 3.x | SHAP waterfall charts rendered via matplotlib and displayed with `st.pyplot()`. No D3.js needed. |

### 3.4 Infrastructure & DevOps Layer

| **Component** | **Tool / Library** | **Version** | **Purpose** |
|---|---|---|---|
| Containerisation | Docker + Docker Compose | 26.x / 2.x | Single `docker-compose up --build` starts all services. No frontend build container needed — Streamlit runs directly as a Python service. |
| Reverse Proxy | None required | — | Streamlit serves its own UI on port 8501. FastAPI serves the API on port 8000. No Nginx needed at any stage including the demo — both ports are exposed directly. |
| Metrics | Prometheus | 2.x | Scrapes agent performance metrics: task duration, Groq token usage, query volumes, Streamlit session counts. |
| Dashboards | Grafana | 11.x | Operational dashboards for system health, agent throughput, and error rates. |
| Secret Management | python-dotenv + Docker secrets | 1.0.x | `GROQ_API_KEY` and DB credentials in `.env` file, shared across api, worker, and streamlit containers. |
| Mock EDC/RAVE | Custom FastAPI mock server | — | Simulates Medidata RAVE API responses for demo. Seeded with synthetic trial data. |

---

## 4. High-Level System Architecture

The DM Agents platform is built as a layered, microservices-style architecture with five distinct layers. Each layer has a single responsibility and communicates with adjacent layers through well-defined interfaces. The architecture is designed to run entirely on a single machine for the MVP demo, while being structurally identical to a cloud-deployed production system.

### 4.1 Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│ PRESENTATION LAYER                                                   │
│                                                                      │
│  Streamlit Dashboard (Python, port 8501)                             │
│                                                                      │
│  pages/                                                              │
│  ┌─────────────┐ ┌──────────────┐ ┌────────────┐ ┌────────────┐      │
│  │ 1_ecrf.py   │ │2_queries.py  │ │3_risk.py   │ │4_review.py │     │
│  │ eCRF Design │ │Query Manager │ │Risk Monitor│ │Review Queue│      │
│  └─────────────┘ └──────────────┘ └────────────┘ └────────────┘     │
│                                                                      │
│  No JavaScript. No npm. No build step. Pure Python.                  │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ server-side Python httpx calls
                                   │ (NO browser CORS — Streamlit calls FastAPI
                                   │ from the server process, not the browser)
┌──────────────────────────────────▼───────────────────────────────────┐
│ API LAYER                                                            │
│                                                                      │
│  FastAPI Application Server (port 8000)                              │
│  No CORSMiddleware needed — all callers are server-side              │
│                                                                      │
│  /api/ecrf/*    /api/queries/*    /api/risk/*    /api/review/*       │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ Celery Tasks
┌──────────────────────────────────▼───────────────────────────────────┐
│ AGENT ORCHESTRATION LAYER                                            │
│                                                                      │
│  Python Orchestrator (lightweight agent sequencer)                   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │ LangGraph State Machine (per agent)                             │ │
│  │                                                                 │ │
│  │ ┌──────────────────┐ ┌──────────────────┐ ┌─────────────────┐   │ │
│  │ │  eCRF Design     │ │  Query Mgmt      │ │  Risk Monitor   │   │ │
│  │ │  Agent           │ │  Agent           │ │  Agent          │   │ │
│  │ │  (LangGraph)     │ │  (LangGraph)     │ │  (LangGraph)    │   │ │
│  │ └──────────────────┘ └──────────────────┘ └─────────────────┘   │ │
│  │ ┌─────────────────────────────────────────────────────────────┐ │ │
│  │ │ Validation Agent (cross-checks all agent outputs)           │ │ │
│  │ └─────────────────────────────────────────────────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │ Human Review Queue (Redis Pub/Sub + PostgreSQL)                 │ │
│  │ Approve / Reject / Escalate ── Feedback Logger                  │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ LLM API calls + local embeddings
┌──────────────────────────────────▼───────────────────────────────────┐
│ KNOWLEDGE & AI LAYER                                                 │
│                                                                      │
│  ┌───────────────────────┐  ┌──────────────────┐  ┌──────────────┐   │
│  │ Groq API              │  │ ChromaDB         │  │ scikit-learn │   │
│  │ (Cloud LLM Gateway)   │  │ (Vector Store)   │  │ ML Risk Model│   │
│  │                       │  │                  │  │              │   │
│  │ Llama 3.3 70B         │  │ CDISC Standards  │  │IsolationForst│   │
│  │ Llama 3.1 8B          │  │ Protocol Chunks  │  │RandomForest  │   │
│  │ Llama 4 Scout 17B (opt)│  │ Feedback Logs    │  │SHAP Explainer│   │
│  └───────────────────────┘  └──────────────────┘  └──────────────┘   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │ sentence-transformers (CPU-only local) ──► ChromaDB embeddings  │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ SQL + Cache
┌──────────────────────────────────▼───────────────────────────────────┐
│ DATA PERSISTENCE LAYER                                               │
│                                                                      │
│  ┌──────────────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ PostgreSQL 16        │  │ Redis 7      │  │ Mock EDC/RAVE API  │  │
│  │ trials, ecrf_fields  │  │ Task queue   │  │ (FastAPI, port 8002│  │
│  │ queries, risk_scores │  │ Cache        │  │ Pre-seeded synth   │  │
│  │ agent_logs, feedback │  │ Pub/Sub      │  │ data               │  │
│  └──────────────────────┘  └──────────────┘  └────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘

Browser accesses: http://localhost:8501 (Streamlit) and
http://localhost:8000/docs (FastAPI)

No Nginx. No React build. No CORS config. Three services total on the data path.
```

### 4.2 Layer-by-Layer Description

**Layer 1: Presentation Layer — Streamlit**

Streamlit runs as a Python process in its own Docker container on port 8501. The dashboard is structured as a multi-page Streamlit app: a home page (`app.py`) plus one `.py` file per agent in the `pages/` directory. Streamlit auto-generates sidebar navigation from the file names. Each page calls FastAPI via httpx, processes the JSON response with Pandas, and renders the result using Streamlit's built-in components (`st.dataframe`, `st.plotly_chart`, `st.metric`, `st.file_uploader`). The agent activity feed is implemented with `streamlit-autorefresh` polling FastAPI every 5 seconds — a simpler but visually effective equivalent to WebSockets for the demo.

**Layer 2: API Layer**

FastAPI runs on port 8000 and serves only as a backend API — it is never called directly from the browser. Streamlit's Python process makes server-side httpx calls to FastAPI, which means there are zero browser cross-origin requests at any point. No `CORSMiddleware` is needed, and no Nginx is needed at any stage — not in development, not for the demo. The FastAPI auto-generated Swagger docs at `http://localhost:8000/docs` remain available for developer inspection throughout the build.

**Layer 3: Agent Orchestration Layer**

This is the brain of the system. LangGraph manages each individual agent's execution as a directed state graph — every step is a node, every transition is an edge, and human-in-the-loop interrupt points pause execution until a human approves or rejects the output in the review queue. A lightweight Python Orchestrator class (roughly 80 lines of code) handles sequencing across the three agents — deciding which agent runs next and passing outputs between them. This deliberately replaces CrewAI for the MVP: CrewAI's autonomous delegation overhead is unnecessary when the sequence is predictable. The Human Review Queue is a first-class architectural component — agents cannot commit outputs to the database without either explicit human approval or a confidence score exceeding the auto-approval threshold.

**Layer 4: Knowledge & AI Layer**

Groq replaces the local Ollama server entirely. The LangChain LLM client points to Groq's OpenAI-compatible API endpoint with a model name override — the rest of the codebase is unchanged. Primary models used: Llama 3.3 70B for deep reasoning tasks (protocol parsing, query generation), Llama 3.1 8B for fast classification tasks (severity scoring), and optionally Llama Scout 17B for specific reasoning needs. Embeddings are generated locally by sentence-transformers running the `nomic-embed-text-v1.5` model on CPU — this is a small, fast library that needs no GPU and costs nothing. ChromaDB stores the resulting vectors for RAG retrieval. The scikit-learn ML stack handles quantitative risk scoring independently of the LLM.

**Layer 5: Data Persistence Layer**

PostgreSQL is the primary data store for all trial data, agent outputs, and system records. Redis serves triple duty: Celery task broker, LLM response cache (avoiding redundant LLM calls for identical inputs), and pub/sub channel for real-time WebSocket events. The Mock EDC/RAVE API is a FastAPI-based mock server pre-loaded with synthetic trial data — it exposes the same API endpoints that Medidata RAVE would in production, making the eventual integration a simple URL swap.

### 4.3 Agent Internal Architecture — Detailed

Each agent follows a standardised internal structure built with LangGraph. Understanding this pattern is critical for extending the system with new agents post-MVP.

```
Agent Internal State Machine (LangGraph Pattern)
─────────────────────────────────────────────────

[INPUT] ──► [CONTEXT RETRIEVAL] ──► [LLM REASONING]
             (ChromaDB RAG)           (Groq)
                                           │
                                           ▼
                                  [OUTPUT VALIDATION]
                                   (Validation Agent)
                                           │
                         ┌─────────────────┴──────────────────┐
                  confidence >= threshold?         confidence < threshold?
                         │                                     │
                         ▼                                     ▼
                  [AUTO-APPROVE]                  [HUMAN REVIEW QUEUE]
                         │                                     │
                         │                         [HUMAN: Approve/Reject]
                         │                                     │
                         └─────────────────┬───────────────────┘
                                           │
                                           ▼
                                 [COMMIT TO DATABASE]
                                           │
                                           ▼
                                  [FEEDBACK LOGGER]
                                  (stores human decision
                                  for future fine-tuning)
```

### 4.4 Database Schema (Core Tables)

The PostgreSQL schema is designed around the four core entities of the system: trials, agents, agent outputs, and human feedback. The schema is intentionally simple for MVP and expandable post-demo.

```sql
-- Core tables (simplified)
trials         : id, name, phase, therapeutic_area, status, created_at
protocols      : id, trial_id, filename, raw_text, parsed_at
ecrf_fields    : id, trial_id, field_name, domain, cdash_variable,
                 data_type, permissible_values, edit_checks, status
clinical_data  : id, trial_id, site_id, subject_id, visit, field, value, entered_at
queries        : id, trial_id, site_id, subject_id, field, query_text,
                 severity, status, suggested_resolution, resolution, closed_at
site_risk_scores : id, trial_id, site_id, score, risk_level, dimensions,
                   shap_values, scored_at
agent_tasks    : id, agent_type, input_hash, status, output, confidence,
                 tokens_used, duration_ms, created_at
review_queue   : id, task_id, reviewer_id, decision, comment, decided_at
feedback_log   : id, task_id, original_output, human_correction, source, created_at
```

---

## 5. Agent Design Specifications

### 5.1 Agent 1 — eCRF Design Agent

> **A1 | eCRF Design Agent**
> *Protocol → CDISC-mapped database structure + edit checks*

#### 5.1.1 Inputs

- Clinical trial protocol document (PDF or DOCX)
- Therapeutic area selection (e.g., Oncology, Cardiology, Neurology) — determines default CDASH domain selection
- Optional: Reference to prior eCRF from similar study (for similarity matching)

#### 5.1.2 Processing Pipeline

1. **Document ingestion:** PyMuPDF/python-docx extracts raw text. Text is chunked (500 tokens, 50-token overlap) and embedded with nomic-embed-text into ChromaDB.
2. **Domain detection:** LLM classifies protocol sections into CDISC domains: DM (Demographics), VS (Vital Signs), LB (Labs), AE (Adverse Events), EX (Exposure), EG (ECG), RS (Response), TU (Tumor).
3. **Field extraction:** For each domain, LLM extracts: field name, data type (Char/Num/Date), unit, permissible values, collection schedule, required flag.
4. **CDASH mapping:** ChromaDB retrieves the CDASH Implementation Guide for each domain. LLM maps each extracted field to the closest CDASH variable (e.g., `VSTEST = 'Diastolic Blood Pressure'`).
5. **Edit check generation:** LLM generates range checks (`VSORRESU`: numeric 0–300), logic checks (`AEENDTC >= AESTDTC`), and mandatory field rules.
6. **Validation:** Validation Agent cross-checks outputs against CDASH specification. Confidence score assigned.
7. **Human review:** Fields with confidence < 0.85 enter review queue. Human can accept, modify, or reject each field.

#### 5.1.3 Outputs

- JSON eCRF specification (machine-readable, ingested by Mock RAVE for database build)
- HTML eCRF preview (human-readable annotated form layout)
- CDASH mapping report (field → CDASH variable crosswalk)
- Edit check specification file (importable into RAVE ALS format)

#### 5.1.4 LLM Initialisation (Groq)

```python
# LLM setup --- works identically for all three agents
# Switch models by changing the model string only

from langchain_openai import ChatOpenAI
import os

# Primary: Llama 3.3 70B for deep reasoning (protocol parsing, query gen)
llm_primary = ChatOpenAI(
    model='llama-3.3-70b-versatile',
    base_url='https://api.groq.com/openai/v1',
    api_key=os.environ['GROQ_API_KEY'],
    temperature=0.1,  # Low temp for consistent structured outputs
)

# Fast: Llama 3.1 8B for classification tasks (severity scoring, field types)
llm_fast = ChatOpenAI(
    model='llama-3.1-8b-instant',
    base_url='https://api.groq.com/openai/v1',
    api_key=os.environ['GROQ_API_KEY'],
    temperature=0.0,
)

# Embeddings: local CPU model, no API key or GPU needed
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name='nomic-ai/nomic-embed-text-v1.5',
    model_kwargs={'device': 'cpu'},
    encode_kwargs={'normalize_embeddings': True}
)
```

#### 5.1.5 Key Prompt Pattern (LangChain)

```yaml
system: |
  You are an expert clinical data manager with 15 years of experience
  designing CDISC-compliant eCRF databases for {therapeutic_area} trials.
  Your task is to extract all data collection fields from the protocol
  section provided and map each field to its CDASH variable.

  CDASH CONTEXT (retrieved from vector store):
  {cdash_context}

  OUTPUT FORMAT: Return a JSON array of field objects matching this schema:
  [{field_name, domain, cdash_variable, data_type, permissible_values,
    required, edit_checks, confidence_score, reasoning}]

user: Extract all data fields from this protocol section:
  {protocol_chunk}
```

---

### 5.2 Agent 2 — Query Management Agent

> **A2 | Query Management Agent**
> *Raw clinical data → prioritised, resolved data queries*

#### 5.2.1 Inputs

- Clinical dataset CSV/Excel (from Mock RAVE API or direct upload)
- eCRF specification (edit check rules from Agent 1 or pre-defined)
- Historical query resolution database (ChromaDB — for resolution suggestions)

#### 5.2.2 Processing Pipeline

1. **Data ingestion:** Pandas reads the dataset. Each row is a subject visit observation.
2. **Automated edit check execution:** Great Expectations runs all edit check rules against the dataset. Violations are catalogued with subject ID, site, field, value, rule, and timestamp.
3. **Query generation:** For each violation, LLM generates a natural-language query text in standard clinical query format: *'Subject [ID], Visit [X], Field [Y]: Value [Z] exceeds the expected range of [A–B]. Please verify and correct.'*
4. **Severity classification:** LLM classifies each query as Critical (patient safety impact), Major (data integrity impact), or Minor (cosmetic/protocol deviation).
5. **Resolution suggestion:** ChromaDB retrieves the 5 most similar historical queries and their resolutions. LLM synthesises a probable resolution suggestion with a confidence score.
6. **Auto-close logic:** Queries where (a) the suggested resolution confidence > 0.90 AND (b) the resolution is a correction to a typographic error (e.g., 1200 → 120 for blood pressure) are auto-closed with the resolution applied and logged.
7. **Human review queue:** All Critical queries and auto-close candidates below threshold go to human review.

#### 5.2.3 Outputs

- Query records in PostgreSQL (status: `open` / `pending_review` / `auto_closed` / `closed`)
- Query listing CSV exportable for site submission
- Query analytics dashboard: open/closed by site, field, severity, trend over time
- Auto-resolution log: audit trail of all auto-closed queries with reasoning

---

### 5.3 Agent 3 — Risk Monitoring Agent

> **A3 | Risk Monitoring Agent**
> *Clinical site data → continuous risk scores + automated alerts*

#### 5.3.1 Inputs

- Clinical dataset aggregated by site (from Mock RAVE API, refreshed daily/weekly)
- Site configuration (expected enrolment, visit schedule, protocol version)
- Historical baseline metrics (from similar trials — used to calibrate the model)

#### 5.3.2 Risk Dimensions

| **Dimension** | **Description** | **Weight** | **Alert Threshold** |
|---|---|---|---|
| Data Completeness | % of required fields populated across all subjects at the site | 20% | < 90% |
| Query Rate | Number of open queries per 100 data points entered | 25% | > 5 queries/100 |
| Protocol Deviation Rate | Frequency of protocol deviations relative to site average | 20% | > 2x mean |
| Visit Compliance | % of scheduled visits completed on time | 15% | < 85% |
| Data Entry Timeliness | Mean days between clinical event and eCRF entry | 10% | > 5 days |
| Intra-site Variability | Abnormally low within-site data variance (possible fabrication signal) | 10% | < 2 SD from mean |

#### 5.3.3 ML Model Architecture

- **Primary model:** Isolation Forest (anomaly detection) — unsupervised, does not require labelled fraud data. Identifies sites whose multivariate feature profile is statistically anomalous.
- **Secondary model:** Random Forest classifier — trained on synthetic labelled site data (good site / at-risk site / fraudulent site). Provides a probabilistic risk score.
- **Ensemble:** Final risk score = weighted combination of Isolation Forest anomaly score and Random Forest probability.
- **Explainability:** SHAP values computed for every site score, showing which dimensions drove the risk rating. Displayed in the dashboard.
- **Retraining:** Model is retrained nightly (Celery beat job) on accumulated site data. Model drift tracked via performance metrics.

---

## 6. Infrastructure & Docker Compose Setup

The MVP runs as eight Docker containers during development and demo — the same compose file is used for both, with no overlay needed. A single `docker compose up --build` starts everything. The browser accesses Streamlit on port 8501 directly.

### 6.1 Service Topology

| **Service Name** | **Image / Build** | **Port(s)** | **Role** |
|---|---|---|---|
| streamlit | Custom Python build | 8501 | Streamlit dashboard. Multi-page app serving the full UI. Calls FastAPI server-side via httpx. |
| api | Custom Python build | 8000 | FastAPI application server. No CORS middleware needed — all callers are the Streamlit container or Celery workers. |
| worker | Same as api | — | Celery worker. Executes long-running agent tasks asynchronously. |
| scheduler | Same as api | — | Celery beat. Triggers scheduled risk scoring jobs (nightly risk model run). |
| postgres | postgres:16-alpine | 5432 | Primary relational database. Stores all trial data, agent outputs, and feedback logs. |
| redis | redis:7-alpine | 6379 | Celery task broker, LLM response cache, and pub/sub channel for agent events. |
| chromadb | chromadb/chroma:latest | 8001 | Vector database for RAG. Embeddings generated by sentence-transformers in the api container. |
| mock-rave | Custom Python build | 8002 | Mock Medidata RAVE API. Pre-seeded with synthetic trial data for 10 sites and 200 subjects. |
| grafana | grafana/grafana:11 | 3001 | Operational monitoring dashboards (system health, token usage, query volumes). |
| prometheus | prom/prometheus:latest | 9090 | Metrics scraping from api, worker, and streamlit containers. |

### 6.2 Docker Compose Configuration

**`docker-compose.yml` (single file — same for development and demo)**

```yaml
version: '3.9'

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: dm_agents
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASS}
    volumes: [postgres_data:/var/lib/postgresql/data]
    healthcheck: {test: pg_isready, interval: 5s}

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes

  chromadb:
    image: chromadb/chroma:latest
    volumes: [chroma_data:/chroma/chroma]

  api:
    build: {context: ./backend, dockerfile: Dockerfile}
    ports: ['8000:8000']  # Exposed for developer access to /docs --- not called by browser
    environment:
      DATABASE_URL: postgresql+asyncpg://${DB_USER}:${DB_PASS}@postgres/dm_agents
      REDIS_URL: redis://redis:6379
      CHROMA_URL: http://chromadb:8001
      MOCK_RAVE_URL: http://mock-rave:8002
      GROQ_API_KEY: ${GROQ_API_KEY}
    depends_on: [postgres, redis, chromadb]
    # Note: No CORSMiddleware needed --- Streamlit calls this container-to-container

  worker:
    build: {context: ./backend, dockerfile: Dockerfile}
    command: celery -A app.worker worker --loglevel=info --concurrency=4
    environment:
      DATABASE_URL: postgresql+asyncpg://${DB_USER}:${DB_PASS}@postgres/dm_agents
      REDIS_URL: redis://redis:6379
      GROQ_API_KEY: ${GROQ_API_KEY}
    depends_on: [redis, postgres]

  streamlit:
    build: {context: ./frontend, dockerfile: Dockerfile}
    ports: ['8501:8501']  # Browser accesses Streamlit here --- the only UI entrypoint
    environment:
      API_URL: http://api:8000  # Server-side call --- no CORS involved
    command: streamlit run app.py --server.port=8501 --server.address=0.0.0.0
    depends_on: [api]

  mock-rave:
    build: {context: ./mock-rave, dockerfile: Dockerfile}
    ports: ['8002:8002']

  prometheus:
    image: prom/prometheus:latest
    ports: ['9090:9090']
    volumes: ['./prometheus.yml:/etc/prometheus/prometheus.yml']

  grafana:
    image: grafana/grafana:11
    ports: ['3001:3000']
    environment: {GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_PASS}}
    depends_on: [prometheus]

volumes:
  postgres_data: {}
  chroma_data: {}
```

**Streamlit App Structure**

```
frontend/
├── app.py                   # Home page: system overview, agent status, key metrics
├── pages/
│   ├── 1_eCRF_Design.py     # Protocol upload, field table, CDASH mapping, review panel
│   ├── 2_Query_Manager.py   # Dataset upload, query table, analytics charts, export
│   ├── 3_Risk_Monitor.py    # Site heat map, SHAP chart, alert inbox, patient flags
│   └── 4_Review_Queue.py    # Consolidated review queue across all agents
├── utils/
│   ├── api_client.py        # httpx wrapper for all FastAPI calls
│   └── charts.py            # Reusable Plotly chart functions
├── Dockerfile
└── requirements.txt         # streamlit, httpx, plotly, pandas, streamlit-autorefresh
```

**Streamlit httpx API Client Pattern**

```python
# frontend/utils/api_client.py
import httpx, os

API_URL = os.environ['API_URL']  # http://api:8000 inside Docker

def get_queries(trial_id: str, status: str = None):
    params = {'trial_id': trial_id}
    if status: params['status'] = status
    r = httpx.get(f'{API_URL}/api/queries/', params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def trigger_ecrf_agent(trial_id: str, file_bytes: bytes, filename: str):
    r = httpx.post(
        f'{API_URL}/api/ecrf/run',
        files={'file': (filename, file_bytes)},
        data={'trial_id': trial_id},
        timeout=120  # LLM calls can take time
    )
    r.raise_for_status()
    return r.json()  # Returns Celery task_id

# Called inside a Streamlit page:
# task = trigger_ecrf_agent(trial_id, file.read(), file.name)
# st.session_state['ecrf_task_id'] = task['task_id']
```

### 6.3 Hardware Requirements for Demo

> ### 💻 Hardware Note
>
> With Groq replacing Ollama, there are **NO** local GPU or RAM requirements for the LLM. Any modern laptop can run the full stack. The only external dependency is a stable internet connection for Groq API calls.

| **Component** | **Requirement** | **Notes** |
|---|---|---|
| LLM inference | Internet connection only | All LLM calls go to Groq cloud API. No GPU, no 32GB RAM, no model downloads. |
| Embeddings (sentence-transformers) | 4GB RAM, any CPU | Model is ~500MB and runs locally. One-time download on first startup. |
| PostgreSQL + Redis + ChromaDB | 8GB RAM total | All three services combined use ~2–3GB RAM in practice. |
| Docker Desktop | 8GB RAM assigned | Default Docker Desktop memory limit may need increasing on Windows/Mac. |
| Minimum laptop spec | 8GB RAM, any modern CPU | A 2020+ MacBook Air, mid-range Windows laptop, or equivalent is sufficient. |
| Demo cost (Groq) | ~$0.50–2 for full demo | Groq rates are highly competitive. A 30-min demo uses roughly 3–8M tokens total. |

---

## 7. 8-Week Implementation Plan

The MVP is structured into six phases across eight weeks. Each phase has clearly defined deliverables, acceptance criteria, and dependencies. The plan assumes a team of 3–4 engineers working in parallel.

> ### 👥 Team Roles (Revised — 2–3 Engineers)
>
> **Engineer A (Backend / AI):** Python, FastAPI, LangGraph, Celery, ML modelling, Docker Compose
>
> **Engineer B (AI / Data / Streamlit):** LLM prompting, ChromaDB, data pipelines, synthetic data, Great Expectations, Streamlit dashboard pages
>
> **Engineer C (DevOps / 0.5, optional):** Prometheus/Grafana, CI scripting, demo environment setup
>
> *Note: With Streamlit, the frontend is built in Python by Engineer B alongside the AI/data work. No dedicated frontend engineer is needed. The full stack is Python end-to-end.*

---

### W1 — Phase 0: Environment Setup & Foundations

*Weeks 1 — Get all services running, scaffold codebase*

**Deliverables**

- `docker-compose.yml` with all 8 dev services starting cleanly including the Streamlit container
- PostgreSQL schema created via Alembic migration (all tables, indexes, constraints)
- FastAPI skeleton: project structure, settings, health check endpoint (`/health`) — no CORS middleware needed
- Streamlit app scaffolded: `app.py` home page + 4 empty `pages/` files with placeholder `st.title()` content, confirmed running on port 8501
- Groq API connectivity verified: test script calls Llama 3.3 70B and Llama 3.1 8B, logs response and token count
- sentence-transformers embedding model downloaded and verified: test script embeds a sample text and stores/retrieves from ChromaDB
- ChromaDB running with CDISC CDASH implementation guide documents ingested and queryable
- Mock RAVE API running and returning synthetic data for 10 sites, 3 arms, 200 subjects
- Synthetic data generator script producing 3 CSV datasets with seeded quality issues
- `.env.example` documenting all required environment variables (`GROQ_API_KEY`, `DB_USER`, `DB_PASS`)
- GitHub repository with branch strategy and README: install Docker, add `.env`, run `docker compose up` — full setup in under 15 minutes

**Acceptance Criteria**

- `curl http://localhost:8000/health` returns HTTP 200
- Groq test call to Llama 3.3 70B returns a valid JSON response and logs token usage
- sentence-transformers test script embeds a sentence and stores it in ChromaDB; similarity query returns it
- ChromaDB query for 'CDASH domain vital signs' returns relevant documents
- Synthetic dataset contains at least 50 intentional data quality issues
- All 8 Docker containers start without errors on a clean machine

---

### W2 — Phase 1: Core Backend & Agent Framework

*Week 2 — LangGraph skeleton, shared services, API foundation*

**Deliverables**

- LangGraph agent state machine scaffold: base `AgentState` class, checkpoint mechanism, human interrupt node
- Python Orchestrator class (~80 lines): manages sequential execution of agents, passes outputs between them, handles errors and retries
- Celery task definitions: `run_ecrf_agent`, `run_query_agent`, `run_risk_agent`
- Human review queue: PostgreSQL-backed queue with Redis pub/sub notification. REST endpoints: `GET /api/review`, `POST /api/review/{id}/decide`
- Feedback logger: captures every agent output + human decision into `feedback_log` table
- Streamlit home page (`app.py`): system overview panel with `st.metric` cards, agent status indicators, and `streamlit-autorefresh` polling the API every 5 seconds for live task updates
- API utils module (`api_client.py`): httpx wrapper for all FastAPI endpoints, shared across all Streamlit pages
- Authentication: simple API key middleware on FastAPI (sufficient for MVP demo)
- Validation agent base class: accepts/rejects outputs based on configurable confidence threshold
- Groq LLM factory: single module returning the correct `ChatOpenAI` instance (primary/fast/premium) based on task type

**Acceptance Criteria**

- `POST /api/tasks/test` triggers a Celery task; Streamlit home page shows the new task appearing within 5 seconds via autorefresh polling
- FastAPI Swagger docs accessible at `http://localhost:8000/docs` with all endpoints documented
- Streamlit app loads at `http://localhost:8501` with correct sidebar navigation and home page metrics

---

### W3 — Phase 2: eCRF Design Agent

*Week 3 — Full Agent 1 implementation*

**Deliverables**

- Document ingestion pipeline: PDF/DOCX upload endpoint, PyMuPDF extraction, chunking, ChromaDB storage
- Domain detection chain: LangChain chain identifying CDISC domains present in protocol
- Field extraction chain: per-domain field extraction with CDASH mapping and confidence scoring
- Edit check generation chain: range checks, logic checks, and mandatory field rules
- eCRF JSON output schema and serialiser
- Streamlit eCRF page (`1_eCRF_Design.py`): `st.file_uploader` for protocol upload, `st.progress` bar during agent run, `st.dataframe` showing extracted fields with CDASH mapping, colour-coded confidence scores, and inline approve/reject buttons using `st.form()`
- Human review endpoint + Streamlit review interaction: clicking Approve calls `api_client.approve_field()`, page reruns to show updated status
- Mock RAVE ALS importer: pushes approved eCRF fields to Mock RAVE API

**Acceptance Criteria**

- Upload a real oncology protocol (e.g., publicly available CTEP protocol) → system generates > 80 eCRF fields with CDASH mappings in < 120 seconds
- At least 75% of generated CDASH mappings are correct (validated against a manually curated gold standard)
- Human review screen shows pending fields; approving a field moves it to `ecrf_fields` table with `status=approved`

---

### W4 — Phase 3: Query Management Agent

*Week 4 — Full Agent 2 implementation*

**Deliverables**

- Dataset ingestion endpoint: CSV/Excel upload, Pandas parsing, storage to `clinical_data` table
- Great Expectations suite: automated edit check execution against ingested data
- Query generation chain: LLM generates query text for each violation (batched, 20 queries per LLM call)
- Severity classification chain: Critical/Major/Minor classification with reasoning
- Resolution suggestion chain: ChromaDB similarity search over historical queries + LLM synthesis
- Auto-close logic: configurable confidence threshold with full audit trail
- Streamlit query page (`2_Query_Manager.py`): `st.file_uploader` for CSV upload, `st.tabs` for Open/Pending/Closed query lists, `st.dataframe` with colour-coded severity column, query detail expander showing suggested resolution and accept button, Plotly bar chart for queries-by-site, CSV download via `st.download_button`
- Query management API: CRUD endpoints consumed by Streamlit pages

**Acceptance Criteria**

- Ingest synthetic dataset (200 subjects, 10 sites) → system identifies > 90% of seeded data quality issues within 60 seconds
- Query text is grammatically correct and follows standard clinical query format for all generated queries
- Auto-close correctly resolves obvious typographic errors with confidence > 0.90 in > 85% of cases

---

### W5 — Phase 4: Risk Monitoring Agent

*Week 5 — Full Agent 3 implementation + ML model*

**Deliverables**

- Feature engineering pipeline: computes 6 risk dimensions per site from `clinical_data` table
- Isolation Forest model: trained on synthetic baseline data, produces anomaly scores
- Random Forest classifier: trained on labelled synthetic site data, produces risk probabilities
- Ensemble scoring logic: weighted combination into final 0–100 risk score
- SHAP explainer: per-site feature importance values stored in `site_risk_scores` table
- Scheduled scoring job: Celery beat task runs risk scoring on demand for demo or nightly
- Alert generation: rules engine generates alert records when site thresholds are breached
- Streamlit risk page (`3_Risk_Monitor.py`): Plotly heatmap of 10 sites colour-coded by risk score (green/amber/red), site detail panel using `st.expander()` showing SHAP waterfall chart via `st.pyplot()`, alert inbox as `st.dataframe`, 'Run Risk Scoring Now' button for live demo trigger

**Acceptance Criteria**

- The two intentionally 'bad' sites in synthetic data (with seeded fraud and data quality issues) consistently score RED (score > 70) while clean sites score GREEN (score < 30)
- SHAP values are non-trivially computed and correctly identify the dominant risk driver for each flagged site

---

### W6 — Phase 5: Dashboard Polish & Integration

*Week 6 — Streamlit UI refinement and end-to-end wiring*

**Deliverables**

- Home page polish (`app.py`): `st.columns` layout with 4 key metric cards (active trial, pending reviews, open queries, sites at risk), `streamlit-autorefresh` agent activity log showing last 20 task events
- Review queue page (`4_Review_Queue.py`): consolidated cross-agent review list with priority sorting, approve/reject/escalate with comment box, feedback log viewer
- Settings page: `st.slider` for confidence thresholds, `st.selectbox` for LLM model choice, `st.toggle` for auto-close on/off
- Consistent sidebar: trial selector dropdown, last-run timestamps per agent, connection status indicators for API and Groq
- Error handling: `st.error()` banners when API calls fail, `st.spinner()` during long agent runs, graceful timeout messages with retry buttons
- Streamlit custom CSS: brand colour palette applied via `st.markdown(unsafe_allow_html=True)` for a polished, client-ready appearance
- End-to-end wiring validation: all four pages tested against live agent outputs from Phases 2–4

**Acceptance Criteria**

- All three agent workflows are completable end-to-end from the Streamlit UI without touching the API directly
- Streamlit autorefresh shows new agent events within 5 seconds of task completion
- Dashboard renders correctly on a 1920x1080 screen and a MacBook 14-inch screen

---

### W7-8 — Phase 6: Integration, Polish & Demo Prep

*Weeks 7–8 — End-to-end testing, demo scenario, documentation*

**Deliverables**

- End-to-end integration testing: scripted test runs all three agents sequentially on the demo dataset
- Demo scenario script: 30-minute guided walkthrough with talking points, simulated errors, and recovery demonstrations
- Performance optimisation: caching hot LLM prompts in Redis, batching query generation, async Groq calls
- Error handling: graceful degradation when Groq is slow (retry with exponential backoff), `st.error()` user messages
- Demo data seeding script: one-command database reset to demo-ready state (`./scripts/seed_demo.sh`)
- README and setup guide: install Docker, add `GROQ_API_KEY` to `.env`, run `docker compose up`, open `http://localhost:8501` — full demo setup under 15 minutes on any laptop with no npm, no build steps
- Grafana dashboard: system health, agent throughput, query volume, Groq token usage and cost tracking
- Client-facing slide deck summarising the architecture and demo highlights

**Acceptance Criteria (Demo Readiness Gate)**

- Complete demo scenario runs end-to-end without errors on a fresh Docker environment in < 45 minutes
- Three agents demonstrate distinct, visible value in the dashboard
- System handles the demo dataset (200 subjects, 10 sites) in < 5 minutes total processing time
- All review queue items can be approved/rejected from the UI

---

## 8. Sprint Schedule & Milestones

The following Gantt-style schedule allocates work across the 8-week timeline. Milestones (M) are go/no-go checkpoints where the team reviews progress before proceeding.

| **Week** | **Phase** | **Engineer A (Backend/AI)** | **Engineer B (AI/Data/Streamlit)** | **Milestone** |
|---|---|---|---|---|
| W1 | Phase 0 | FastAPI skeleton, DB schema, Celery, Docker Compose | Groq test, sentence-transformers test, CDISC ChromaDB ingestion, synthetic data gen, Streamlit scaffold | M0: All services running, Groq & Streamlit verified |
| W2 | Phase 1 | LangGraph scaffold, Python Orchestrator, review queue API | ChromaDB queries, feedback logger, validation agent, Groq LLM factory, Streamlit home page + api_client.py | M1: Core framework live, Streamlit polling API |
| W3 | Phase 2 | eCRF agent chains, RAVE importer, review API endpoints | Document ingestion, CDASH mapping RAG, edit checks, Streamlit eCRF page (upload + field table + review) | M2: eCRF agent demo-ready |
| W4 | Phase 3 | Query API, auto-close logic, GE integration | Query gen chains, resolution RAG, Streamlit query page (table + charts + export) | M3: Query agent demo-ready |
| W5 | Phase 4 | Risk API, alert engine, Celery beat scheduler | Feature engineering, ML models, SHAP, Streamlit risk page (heat map + SHAP + alerts) | M4: Risk agent demo-ready |
| W6 | Phase 5 | API polish, error handling, Groq retry logic, Redis caching | Streamlit review queue page, settings page, sidebar polish, CSS styling, cross-page wiring | M5: Full dashboard complete |
| W7 | Phase 6 | Integration tests, performance optimisation, seed script | Model validation, demo scenario rehearsal, Streamlit error handling | — |
| W8 | Phase 6 | Prometheus/Grafana, final fixes, README | Final demo rehearsals, slide deck, demo video backup | M6: Demo ready |

---

## 9. Demo Scenario Script

The demo follows a fictional Phase III oncology trial — APEX-301 — studying a novel kinase inhibitor in non-small cell lung cancer. The scenario is designed to showcase all three agents in a logical, narrative sequence that mirrors how a real data management team would use the platform.

> ### 🎬 APEX-301 Trial Context (Demo Scenario)
>
> **Trial:** APEX-301 — Phase III Randomised Controlled Trial of KI-4422 vs. Docetaxel in NSCLC
>
> **Sites:** 10 simulated clinical sites across 3 countries
>
> **Subjects:** 200 enrolled patients, randomised 1:1
>
> **Data issues seeded:** 147 data quality problems across 8 sites
>
> **Risk scenario:** Site 07 (Mumbai) has fabricated laboratory values; Site 03 (Berlin) has unusually low query rates but high protocol deviation rates

| **Step** | **Action** | **What the Demo Shows** | **Duration** |
|---|---|---|---|
| 1 | Upload APEX-301 protocol PDF | Agent Activity Feed lights up; system ingests, chunks, and embeds the protocol in real-time | 2 min |
| 2 | eCRF Design Agent runs | Watch the agent identify 9 CDISC domains, extract 94 fields, assign CDASH mappings, and generate 47 edit checks | 3 min |
| 3 | Human reviews flagged fields | Reviewer opens the review panel; 12 fields are low-confidence. Reviewer modifies 2 fields and approves the rest. | 3 min |
| 4 | Approved eCRF pushed to Mock RAVE | One click sends the approved eCRF spec to the Mock RAVE API; confirmation displayed | 1 min |
| 5 | Import synthetic APEX-301 dataset | Upload the pre-generated CSV; Query Agent begins processing 3,400 data points (200 subjects × ~17 fields) | 2 min |
| 6 | Query Agent output revealed | Dashboard shows 147 queries detected, 89 auto-generated query texts, 23 auto-closed with high confidence | 3 min |
| 7 | Reviewer manages query queue | Drill down into Site 07 queries — unusually high critical query rate becomes visible. Click a query; see suggested resolution. | 3 min |
| 8 | Run Risk Monitoring Agent | Click 'Run Risk Scoring'; within 30 seconds, the heat map populates — Site 07 turns RED, Site 03 turns AMBER | 2 min |
| 9 | Drill into Site 07 risk profile | SHAP waterfall chart shows 'Intra-site Variability' as the dominant risk driver — AI has identified the fabrication signal | 3 min |
| 10 | Review auto-generated alert | System has auto-generated an alert for Site 07 recommending a for-cause on-site audit. Reviewer approves alert. | 2 min |
| 11 | Feedback loop demonstration | Show the Feedback Log screen — every human decision across the demo is captured, ready for model retraining | 2 min |
| 12 | Grafana operational dashboard | Final view: system health, token usage, agent throughput — a glimpse of production operations | 1 min |

---

## 10. Risks, Mitigations & Assumptions

| **Risk** | **Likelihood** | **Impact** | **Mitigation** |
|---|---|---|---|
| Groq API latency spikes or downtime during demo | Low | High | Cache all demo prompt responses in Redis after first run. Pre-run the full demo scenario the morning of the demo to warm the cache. Have offline cached responses ready as last resort. |
| Groq cost unexpectedly high during development | Low | Low | Use Llama 3.1 8B for all development/testing. Switch to Llama 3.3 70B only for final demo rehearsals. Monitor token usage via Grafana. |
| LLM output quality inconsistent (hallucinated CDASH mappings) | Medium | Medium | Validation agent cross-checks against CDASH specification. Human review catches errors before commit. Gold standard test set benchmarks quality before demo. |
| Streamlit UI too basic or unpolished to impress enterprise client | Medium | Medium | Apply custom CSS via `st.markdown` for brand colours. Use Plotly (not default Streamlit charts) for all visualisations — Plotly charts look professional. Focus demo on agent intelligence, not UI aesthetics. |
| Streamlit autorefresh polling creates visible UI flicker during demo | Medium | Low | Set refresh interval to 5–10 seconds (not 1 second). Use `st.empty()` containers to update only changed elements rather than full page rerun. Pre-run demo so all results are cached and load instantly. |
| Synthetic data doesn't look realistic enough to impress client | Low | High | Use Synthea (open source patient generator) for base demographics and vitals. Layer clinical trial-specific fields on top. |
| 8-week timeline too aggressive with a 2-person team | Medium | High | Phase 5 (Streamlit polish) is the most compressible phase — a functional but plain UI is acceptable for the demo. Prioritise agent quality over UI aesthetics. |
| Docker Compose fails on client hardware during demo | Low | Very High | Run demo on a pre-provisioned cloud VM ($10/month VPS). Have a screen recording backup. Test on at least 3 different machines before demo day. |

### 10.1 Key Assumptions

- The demo machine has a reliable internet connection. Groq requires outbound HTTPS access to `api.groq.com`. A backup hotspot should be available on demo day.
- A Groq API key has been created and has sufficient credit balance before demo day ($5 pre-loaded is more than sufficient for the full demo scenario).
- The client has a clinical protocol document (or a sanitised equivalent) they can share for the live demo upload — or we use a publicly available CTEP protocol.
- The client understands this is an MVP and will not expect a production-grade React application — the focus of the demo is the agent intelligence, not the UI sophistication.
- Any modern laptop (8GB+ RAM, released 2019 or later) is sufficient. No GPU required. No Node.js or npm needed on the host machine.

---

## 11. Post-MVP Roadmap

The MVP demonstrates the core value proposition. The following roadmap shows the planned evolution from MVP demo to production-ready platform.

| **Phase** | **Timeframe** | **Key Additions** | **Technology Additions** |
|---|---|---|---|
| MVP (Demo) | Weeks 1–8 | 3 agents, mock RAVE, local deployment, synthetic data, Streamlit dashboard | LangGraph, LangChain, Groq API, sentence-transformers, ChromaDB, FastAPI, Streamlit |
| Phase 2: Integration | Months 3–6 | Live RAVE API, MedDRA/WHO Drug coding agent, SDTM gen, multi-user auth, CrewAI, React dashboard upgrade | OAuth2/SSO, RAVE SDK, MedDRA lookup API, Pandas SDTM mappers, CrewAI, React/TypeScript (replaces Streamlit for production UI) |
| Phase 3: Hardening | Months 6–12 | 21 CFR Part 11 audit trail, GxP validation, encrypted PHI storage, role-based access | AWS KMS / Azure Key Vault, OpenTelemetry, Vault (HashiCorp) |
| Phase 4: Scale | Year 2 | Multi-trial platform, fine-tuned clinical LLM, full IND/NDA submission support, BI layer | Kubernetes, fine-tuned Llama (RLHF), Apache Superset, Delta Lake |
| Phase 5: Intelligence | Year 2+ | Predictive trial design, biomarker identification, cross-trial signal detection | Graph neural networks, causal inference (DoWhy), federated learning |

> ### 🔭 The North Star Vision
>
> A production DM Agents platform where: (1) a protocol can be uploaded on Monday and a fully validated, RAVE-built database is ready for first patient entry by Friday, (2) data queries are auto-resolved in > 60% of cases without human intervention, (3) site risk scoring surfaces fraud signals weeks before a traditional SDV visit would catch them, and (4) every AI decision is fully auditable, traceable, and defensible to a regulatory inspector.
>
> The MVP Streamlit UI proves the concept. The Phase 2 React dashboard productionises the experience. The intelligence of the agents is what wins the client — the UI is scaffolding that evolves.
