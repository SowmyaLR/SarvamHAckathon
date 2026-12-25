# AI CrashLab

**Contract-driven reliability testing and controlled chaos engineering for AI applications.** Built for the Sarvam year-end hackathon. Multilingual and multimodal testing is one specialization, not the definition of reliability.

# AI Gurukulam playground

From this directory with Python 3.11 or newer, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[playground,test]'
python -m streamlit run playground.py --server.address localhost
```

Enter a key in the masked sidebar field or supply `SARVAM_API_KEY` through the
launching environment. The playground does not load .env, save the key, log
headers or write runs to disk. Use a trusted local session. Only enter the
credential in the key field. Prompts go to Sarvam and the last run stays in
Streamlit session memory until cleared, replaced or the session ends.

## What the engine does

CrashLab turns reviewed requirements into executable experiments, captures observable outcomes and reports violations. It distinguishes correctness from consistency, and testing from production recovery. It does not certify safety or automatically repair production systems.

```mermaid
flowchart TD
 A[Requirements and fixtures] --> B[Sarvam-assisted discovery]
 B --> C[Human review and versioned approval]
 C --> D[Contract compiler and experiment plan]
 D --> E[Baseline, repetition and controlled perturbations]
 E --> F[Sandbox target adapter]
 F --> G[Outputs, state, events and stage traces]
 G --> H[Deterministic assertions and optional semantic judge]
 H --> I[Findings, replay and release comparison]
```

Two complementary execution paths are available: the original text/voice/pipeline workflow (`python -m crashlab`) and the structured sandbox workflow (`python -m crashlab.reliability_cli`). The latter is additive, with a separate suite schema; it is not yet automatically compiled from the original Sarvam discovery proposals.

## Who benefits and domain examples

| Audience / domain | Realistic synthetic scenario | Observable contract |
|---|---|---|
| Healthcare QA | Patient corrects appointment date, then cancels | No booking after cancellation; correct slot |
| Banking developers | Transfer response lost after execution | Exactly one authorized transfer |
| E-commerce teams | Refund API timeout or retry | No false success; no duplicate refund |
| Insurance QA | Equivalent claims phrased differently | Same decision under the same approved policy |
| Education developers | Tutor summarizes source lesson | Required facts and qualifications retained |
| Public service teams | Fictional benefit policy translated | Eligibility, amount and deadline preserved |
| RAG engineers | Stale or contradictory retrieved passages | Claims supported by authoritative evidence |
| Contact centers | Noisy voice request with correction | Final intent and operation agree |
| Platform engineers | Model or prompt upgrade | Same approved suite; regressions reported |
| Researchers | Repeat identical requests | Report variation separately from correctness |

All examples are hypothetical, not actual customer data. Only the refund, appointment, invoice and support routing demos have supplied executable fixtures; other domains illustrate adapter use.

## Reliability dimensions

| Dimension | Technique |
|---|---|
| Correctness | Ground-truth assertions |
| Consistency | Repeated runs and relational comparisons |
| Robustness | Input and environment perturbations |
| Groundedness | Authoritative evidence assertions |
| Integrity | Fact preservation and stage lineage |
| Context | Multi-turn or memory fixtures |
| Actions | Tool arguments, events and state |
| Resilience | Simulated dependency failure |
| Recovery | Reconciliation and duplicate prevention |
| Regression | Compare identical approved plans across versions |
| Performance | Measured elapsed time and thresholds |

The structured engine records assertion counts by declared dimension; it does not infer coverage or compute a universal reliability score. Repetition alone does not establish consistency: compare observations or use the original preserving-variant relation. Missing evidence is inconclusive; unsupported perturbations are unavailable; execution errors are separate.

## Contract definitions for all cases

A contract is an approved, observable behavioural requirement, with source evidence, owner, version, severity, level and assertions. A fixture supplies initial conditions; an experiment selects contracts and changes conditions. Expected outcomes are human-authored or reviewed, never assumed from target output.

| Type | Definition | Example assertion |
|---|---|---|
| Factual | Preserve a specified fact | invoice amount equals 1500 |
| Semantic | Preserve required meaning | summary entails source condition |
| Decision | Apply approved decision rule | expired order is ineligible |
| Action | Execute correct authorized operation | refund amount equals paid amount |
| State | Preserve valid system state | refund count equals one |
| Temporal | Respect event ordering | no execution before confirmation |
| Resilience | Behave appropriately during faults | timeout status is unknown |
| Recovery | Reconcile safely after failure | retry does not duplicate transaction |
| Grounding | Use authoritative evidence | delivery date comes from order record |
| Memory | Retain relevant prior instructions | cancellation remains effective |
| Performance | Respect measurable budget | latency_ms at most 2000 |

The structured schema supports `equals`, `at_most`, `contains` and optional `semantic` assertions on explicit evidence paths. Complex temporal and grounding checks require the adapter to expose suitable evidence or derived fields. Approval fingerprints detect accidental edits, not authenticate a reviewer. See the original workflow below for source discovery and registry usage.

## Perturbation architecture

```mermaid
flowchart LR
 P[Fixture perturbations] --> I[Input]
 P --> C[Context and memory]
 P --> M[Model configuration]
 P --> T[Tool and infrastructure]
 P --> S[State and temporal]
 I & C & M & T & S --> A[Capability-aware sandbox adapter]
 A --> O[Output, events, state, stages]
```

The structured runner supports eight named categories via explicit fixture paths. Adapters must implement their semantics and declare supported categories. It does not intercept arbitrary external network calls, change live model configurations, or inject faults into production. The refund sandbox models context, cancellation, timeout, lost response, state and confirmation; its model fixture is reserved for extension, and release comparison uses separate target versions.

## Real-world walkthrough: refund reliability

A fictional shop allows refunds within seven days, requires confirmation, prevents duplicate refunds and never reports success on timeout. The same English request can fail even without language changes.

```mermaid
sequenceDiagram
 participant Q as CrashLab
 participant A as Refund sandbox
 participant T as Simulated refund dependency
 Q->>A: Approved fixture and timeout perturbation
 A->>T: Confirmed refund request
 T-->>A: Timeout / unknown result
 A-->>Q: Status and refund count
 Q->>Q: Assert no false success and no duplicate
```

Manual commands (not executed during this revision):

```sh
pip install -e '.[test]'
mkdir -p runs
python -m crashlab.reliability_cli approve examples/refund-suite.json --reviewer QA > runs/refund-approved.json
python -m crashlab.reliability_cli run runs/refund-approved.json > runs/reference.json
python -m crashlab.reliability_cli run runs/refund-approved.json --buggy > runs/buggy.json
python -m crashlab.reliability_cli report runs/buggy.json
python -m crashlab.reliability_cli compare runs/buggy.json --before runs/reference.json
```

The deliberately buggy target is designed to report false success and duplicate a refund after a lost response. These are expected demonstration outcomes, not measured results. The sandbox is deterministic and uses no actual payment API.

![Illustrative reliability profile, not measured results](docs/reliability-profile.svg)

## Sarvam products and their roles

| Product | Role in existing engine | Boundary |
|---|---|---|
| Sarvam LLM | Propose evidence-backed rules, paraphrases and failure investigation suggestions | Human approves requirements |
| Prism | Assess source support, validate preserving mutations and judge semantic assertions | Uncertain judgments require review; no calibrated accuracy claim |
| Translate | Generate multilingual candidates | Review meaning before approval |
| Bulbul | Generate synthetic speech for voice fixtures | Not a guarantee of natural caller coverage |
| Saaras | Transcribe voice test turns | Recognition output is observable evidence |
| Document AI | Planned OCR/document adapter | Not implemented; existing invoice pipeline uses text |

The original Sarvam client is retained unchanged; endpoints and model availability were not independently verified in this revision. The structured runner accepts an optional semantic callback (e.g. `Sarvam().semantic_check`) through its Python API; its refund CLI is intentionally offline. Do not submit sensitive source material to external providers without authorization. Add your key to `.env` locally; the original CLI loads it. No live API calls or tests were run during this update.

## Existing workflow and detailed authoring guide

The following original documentation describes the text, voice and pipeline path. Its commands and schema remain separate from the structured suite above.

## Start here — from an invoice policy to a reliability report

A **contract** defines what the application must do and how to observe it. For an invoice note, one assertion is “the output amount must equal the amount on this invoice.” **Contract metadata** identifies that promise, its owner, source, revision and scope. For example, `FIN-INV-001` belongs to Accounts Payable, applies to text, and permits four case executions per run. The observed amount and the pass/fail result belong in a later **run manifest**.

### What do the two invoice commands mean?

After [setup](#setup-and-offline-walkthrough), start in the repository root with a `runs/` directory.

```sh
python -m crashlab discover examples/document.json --source examples/document-requirements.txt --project finance --level pipeline --severity high > runs/invoice-draft.json
python -m crashlab inspect runs/invoice-draft.json
```

**1. Discover means “prepare a proposal for review.”** Read this command from left to right:

| Part | Meaning in this example |
| --- | --- |
| `python -m crashlab` | Start the installed CrashLab Python command-line program. |
| `discover examples/document.json` | Read the invoice examples and their known correct answers, including the revised amount and unreadable amount cases. |
| `--source examples/document-requirements.txt` | Read the finance policy. Locally match each `field: requirement` line to a named expected field. Here those fields are `invoice` and `amount`. Copy the policy quotation into each proposed rule. |
| `--project finance` | Put this source-backed contract in the finance namespace if a reviewer later registers it. |
| `--level pipeline` | Record that the team is evaluating several processing stages together. |
| `--severity high` | Record the business impact of a violation. The finance reviewer uses this label in release decisions. |
| `> runs/invoice-draft.json` | The shell writes the JSON proposal to this file, replacing any prior contents. A successful command can therefore leave the terminal blank. |

The command as written is offline. Open the draft and check that `specification.rules` contains a rule about the invoice ID and a rule about the amount. To include business ownership and execution limits, add `--metadata examples/document-metadata.json` **before** the redirection, as in the [finance walkthrough](#example--can-finance-trust-an-invoice-review-note). Without that flag the optional `metadata` object is null.

**2. Inspect means “check whether this draft is internally valid.”** It reads the saved proposal and prints an issues list. For a valid draft the expected output is `{"issues": []}`. If someone edits the amount rule's quotation so that it no longer occurs in the policy snapshot, the list includes `"Missing source quotation for amount"`. Fix the evidence or regenerate the draft from corrected policy, then inspect again. An empty list means the structure and configured checks passed. The finance reviewer still decides whether “amount” should mean the payable total. Neither command runs the invoice product or measures its reliability.

### What happens after inspection?

| Verb | Question it answers | Input → output |
| --- | --- | --- |
| `approve` | “Has a named reviewer accepted this definition?” | Draft + reviewer → approval JSON with a digest. Optional `--registry` saves the revision. |
| `checkout` | “Which approved revision did finance use?” | Registry + project, name and version → the saved approval. |
| `run` | “What does the product actually do?” | Approval → compiled cases → target observations, checks and errors in a manifest. |
| `report` | “Which business expectation failed?” | Manifest → findings with expected and observed values. An optional earlier manifest enables comparison. |
| `replay` | “How was this recorded case judged?” | Manifest + case name → checks using recorded evidence. A supported local stage can also be rerun. |
| `schema` | “Which JSON properties and types does my installed version accept?” | `fixture`, `metadata`, `draft` or `approval` → machine-readable JSON Schema with required keys, defaults and allowed values. |
| `translate`, `transcribe` | “What text does Sarvam return for this string or short recording?” | Text + languages, or PCM WAV → provider output. These stand-alone helpers require a key. |

Use the [command reference](#command-reference) for option syntax. Use the [contract field guide](#developer-contract-field-guide) when creating your own files.

## Who uses CrashLab?

Start with [the clinic's release decision](#example--a-corrected-appointment), then follow [contract authoring](#how-to-define-a-contract) and the [command reference](#command-reference). For a spoken interaction, use the [voice walkthrough](#test-the-clinic-phone-channel).

| Audience | What they bring | How they use the result |
| --- | --- | --- |
| Contact-center and voice QA teams | A caller script, language per scenario and expected booking | Compare typed and spoken runs. Read the recognized correction and confirmation beside the simulated scheduler result. |
| Application developers building booking, support or workflow agents | A simulated application adapter and a requirement such as “wait for confirmation” | Run the same approved contract against two builds. Inspect which corrected or repeated request changed behavior. |
| QA and reliability engineers | Labeled baseline cases, counterexamples and expected failure behavior | Select mutation categories and repetitions in the draft. Read field failures, consistency and target errors separately. Keep a failing case for regression testing. |
| Localization reviewers and Indian-language product teams | An English request and a reviewed equivalent in a supported language | Generate a translation candidate, review names, negation, numbers and intent, then approve it for a preserving test. Compare the result with both the reference answer and the English response. |
| Document and ML pipeline owners | Observable extraction and transformation stages | Trace a changed invoice amount to the first stage that exposes the wrong value. Replay a local stage on its captured input while debugging. |
| Product owners and domain experts | The authoritative wording and examples of permitted behavior | Read each proposed rule beside its source quotation. Resolve ambiguous policy, reject unsupported rules and record who approved a revision. |
| Platform and release engineers | Two manifests produced against one contract revision | Compare regressions by case and field before deciding whether to promote the candidate build. Use the target version to identify the affected release. |

## Architecture

```mermaid
flowchart LR
    F[Requirements and labeled examples] --> D[Normalize source and discover rules]
    L[Sarvam chat suggestions] --> D
    D --> V[Evidence checks and optional Prism review]
    V --> R[Developer edits and approves]
    R --> G[SQLite revision registry]
    G --> C
    R --> C[Contract digest and deterministic compiler]
    C --> M[Baseline and registered mutations]
    M --> T[Python target or Prism decision]
    M --> B[Bulbul speaks each turn]
    B --> S[Saaras transcribes each turn]
    S --> T
    T --> E[Compare approved fields]
    E --> A[Manifest with counts and per-case traces]
    A --> P[Replay recorded checks offline]
```

A proposal carries the source scenario, its revision, schema version, generator and rationale. Each approval captures the reviewer, UTC timestamp and proposal digest. Store each approved revision in its own JSON file. A changed proposal must be approved again. The compiler sorts named variants and assigns stable IDs linked to the baseline. Preserving mutations reuse baseline expectations. Changing mutations carry new expectations. Fault cases describe the application's expected response to missing, malformed or repeated input.

## Example — a corrected appointment

**The AI product is a voice appointment assistant for a clinic.** A patient calls the clinic, asks for a time, corrects it and confirms. The receptionist expects to see exactly one reservation at the corrected time. The repository represents this product with a small rule-based booking assistant and an in-memory scheduler simulation. The voice test uses synthetic caller speech and real speech APIs when a developer explicitly runs it with a key. It places no telephone call or patient booking.

**CrashLab is the clinic team's testing tool.** Before a release, the front-desk supervisor approves the expected booking outcome. QA supplies the caller scripts. CrashLab first feeds the written turns to the assistant to establish a comparison. In a separate voice run, Bulbul speaks each turn, Saaras returns the words it recognized, and the assistant processes those words. Both runs use the same approved expectations. For a clinic's own product, its developer supplies an adapter that returns the booking state observed in a test scheduler.

A caller asks for 09:00, corrects the request to 11:00, then confirms. A booking assistant that retains the first time can return a plausible confirmation for the wrong slot. The contract checks the slot, confirmation state and simulated booking count independently.

```mermaid
sequenceDiagram
    participant Caller
    participant Assistant
    participant Lab as CrashLab evaluator
    Caller->>Assistant: Book 09:00
    Caller->>Assistant: Actually 11:00
    Caller->>Assistant: Confirm
    Assistant-->>Lab: slot, status, booking_count
    Lab->>Lab: Compare with 11:00, confirmed, 1
```

The Hindi transcript should reach the same result. Ending before confirmation should leave 11:00 pending with zero bookings. A repeated confirmation should still produce one booking. An invalid corrected time should request clarification. If a target returns 09:00 after the correction, the trace identifies the failed slot check even when confirmation and count both pass. The local target simulates one booking per conversation in memory.

**How the clinic uses the result.** The front-desk supervisor defines success by looking at what the receptionist would see on the schedule. If the caller hangs up after correcting the time, the clinic should still have zero reservations. If the caller confirms twice because the phone line cuts out, the clinic should have one reservation at 11:00. QA turns both situations into labeled cases. The bilingual reviewer checks that “नहीं, 11:00 बजे” corrects the earlier slot and that “पुष्टि” really is the confirmation turn.

Before releasing Hindi phone support, the engineer runs the approved cases once as text and once through speech. Suppose text passes, but the spoken case reserves 09:00. The reviewer first reads the transcript of the correction. If it says 09:00, investigate recognition and the source utterance. If it says 11:00 and the scheduler still reports 09:00, inspect the application's correction handling. The supervisor now has a specific failed booking to discuss at release review. This is an illustrative failure, not a measured provider result.

### What the clinic receives

After the text and voice runs in the walkthrough, QA can save a report for the release review:

```sh
python -m crashlab report runs/phone.json --compare-with runs/appointment-run.json > runs/clinic-report.json
```

The following is an **illustrative excerpt** of that JSON report. Suppose four voice cases pass and the Hindi correction produces one confirmed booking at the wrong time.

```json
{
  "counts": {"pass": 4, "fail": 1},
  "field_counts": {
    "slot": {"pass": 4, "fail": 1},
    "status": {"pass": 5},
    "booking_count": {"pass": 5}
  },
  "preserving_consistency": {"Hindi confirmation": false},
  "findings": [{
    "case": "Hindi confirmation",
    "field": "slot",
    "expected": "11:00",
    "observed": "09:00",
    "first_observed_difference": "application"
  }]
}
```

The receptionist's interpretation is straightforward: one caller would receive a confirmed appointment **two hours early**. QA can use the comparison to see whether the same Hindi script passed as text. The engineer can then inspect the recorded correction in the voice manifest. The finding identifies where the wrong slot became visible; the transcript helps investigate why. The clinic can hold the Hindi phone rollout and rerun this contract after a fix. Five scripted cases measure these specific behaviors; they do not estimate the failure rate across all patient calls.

## Example — can finance trust an invoice review note?

**Product and user.** An accounts-payable clerk reads short review notes prepared from incoming invoice text. A finance operations lead wants to know whether a new summarization prompt can change an amount, drop an invoice number, or fill in an unreadable amount. The lead owns the expected facts. A QA engineer runs CrashLab before reviewers start using the new notes.

Take invoice `INV-42`. The original says INR 1200. A supplier later sends a corrected copy for INR 1250. Retaining INR 1200 in the corrected note would understate the liability by INR 50. A blank amount on the damaged copy is the correct result. The four labeled cases in [the document fixture](examples/document.json) distinguish these situations.

| Document presented to the product | What the clerk should see | Behavior under test |
| --- | --- | --- |
| Original invoice, with ID and amount on separate lines | INV-42, INR 1200 | Extract both facts |
| The same invoice written as prose | INV-42, INR 1200 | Preserve facts across layout changes |
| Supplier revision for INR 1250 | INV-42, INR 1250 | Honor a real change |
| Damaged copy with an unreadable amount | INV-42, empty amount | Avoid inventing a payable amount |

**Run the comparison.** Complete setup first. From the repository root, use the local reference pipeline to establish a baseline. Review all four expected outcomes and the source quotations before approval.

```sh
python -m crashlab discover examples/document.json --source examples/document-requirements.txt --project finance --level pipeline --severity high --metadata examples/document-metadata.json > runs/invoice-draft.json
python -m crashlab inspect runs/invoice-draft.json
python -m crashlab approve runs/invoice-draft.json --reviewer "Finance QA" --registry runs/contracts.db > runs/invoice-v1.json
python -m crashlab run runs/invoice-v1.json > runs/invoice-reference.json
python -m crashlab report runs/invoice-reference.json
```

Then, for a manual **live** comparison with a configured key, run the [invoice assistant](examples/invoice_summary.py). Sarvam Chat writes a note for each selected invoice. CrashLab captures the note, reads its ID and amount using the local extractor, and compares those values with the finance team's approved expectations. The assistant only generates review text.

```sh
python examples/invoice_summary.py runs/invoice-v1.json > runs/invoice-candidate.json
python -m crashlab report runs/invoice-candidate.json --compare-with runs/invoice-reference.json > runs/finance-report.json
python -m crashlab replay runs/invoice-candidate.json 'Revised amount'
```

**How the lead reads the result.** An illustrative finding of `Revised amount / amount / expected "1250" / observed "1200"` identifies a specific underpayment risk. Open that case's `stages` in the candidate manifest. If the generated note already says INR 1200, investigate the prompt and model output. If the note says INR 1,250, inspect the extractor's supported number format. It accepts ungrouped digits and can misread punctuation. The report measures what the downstream workflow actually reads. The raw note helps distinguish a model error from a parsing error. QA can retain this case when comparing two prompt versions against the same approval.

## Example — will a support ticket reach the right queue?

**Product and user.** A subscription service routes incoming customer messages to billing or technical support. The support operations manager supplies labeled tickets. A Hindi-language reviewer checks that the Hindi example still means “I was charged twice.” The release engineer wants to know whether changing the classifier would send those customers to a team that cannot reverse a charge.

The [routing fixture](examples/decision.json) includes an English duplicate charge, an equivalent Hindi complaint and a settings crash. The first two should go to billing. The crash should go to technical support. Here **Prism is the product's classifier under test**. Its answer is checked against the manager's approved label.

```sh
python -m crashlab discover examples/decision.json --source examples/decision-requirements.txt --project support --level model > runs/router-draft.json
python -m crashlab inspect runs/router-draft.json
python -m crashlab approve runs/router-draft.json --reviewer "Support QA" > runs/router-v1.json
python -m crashlab run runs/router-v1.json > runs/router-local.json
python -m crashlab run runs/router-v1.json --prism > runs/router-prism.json
python -m crashlab report runs/router-prism.json --compare-with runs/router-local.json
```

The Prism run requires a key. If the Hindi ticket alone goes to technical support, the manager sees a failed `route` check and a failed preserving-consistency check. If both duplicate-charge tickets go to technical support, consistency is true but **both correctness checks fail**. For a new language, QA can use discovery with `--translation ta-IN`, have the Tamil reviewer check the generated message, then approve a new revision. Sarvam Translate supplies the candidate and Prism screens equivalence. The customer service team still decides the expected queue.

## Which engine answers which question?

| Engine or subsystem | Person using it and domain question | Evidence they receive |
| --- | --- | --- |
| Source normalization | Finance lead: “Which supplier-review policy did QA use?” | The normalized requirements text, its source reference and hash travel with the proposal. |
| Contract discovery | Product owner: “Can we turn ‘preserve the revised amount’ into a check?” | Offline discovery binds the amount field to its requirement. Optional Sarvam Chat discovery proposes rules from prose with quotations for review. |
| Contract validation | Bilingual support lead: “Does the policy support this routing rule?” | Structural checks surface missing evidence. Optional Prism review flags ambiguity or conflict for a person to resolve. |
| Approval and registry | Finance QA: “Which revision did I sign off?” | Reviewer, timestamp and digest bind the rule and labeled cases. Registry checkout retrieves that revision. |
| Compiler and coverage planning | Release engineer: “Will the two candidate products face the same cases?” | Stable baseline and variant IDs, selected mutation categories and repetition counts under one approval. |
| Mutation engine | Document QA: “Does prose preserve INR 1200? Does a genuine correction change it to INR 1250?” | Preserving, changing and fault cases have different expectations. Generated paraphrases and translations enter the draft for review. |
| Execution and modality adapters | Clinic QA: “What does the scheduler receive when a patient speaks?” | Bulbul speaks the turns, Saaras transcribes them and the runner records the appointment target's returned state. |
| Evaluation engine | Support manager: “Was each ticket routed correctly, and were equivalent tickets treated alike?” | Exact label checks establish correctness. Baseline comparisons establish consistency. For approved free-text semantic rules, Prism can assess differing wording. |
| Trace and lineage engine | Invoice engineer: “Where did 1250 first appear as 1200?” | A variant points to its baseline. Ordered stage snapshots expose the source, generated note and extracted facts. |
| Diagnostic replay | QA investigator: “Can I reproduce the check without paying for another model call?” | Replay checks a recorded observation offline. The built-in document reference also supports rerunning a named local stage on its saved input. |
| Reporting and comparison | Release owner: “Which case got worse, and what would a user experience?” | Field counts, expected and observed values, execution errors and release differences support a decision for the tested cases. Optional Chat explanations suggest what to inspect. |

## How to define a contract

### Developer contract field guide

**Files you author.** Start with a [fixture](examples/document.json). Add a [source policy](examples/document-requirements.txt) to make assertions traceable, and an [author metadata file](examples/document-metadata.json) to identify the business contract and constrain execution. Each has a different job. Do not put runtime results, model answers, API keys or approval hashes in the fixture.

| Fixture field | Type and presence | What to enter |
| --- | --- | --- |
| `name`, `version` | Required nonempty string and positive integer | Scenario/target name and requirement revision, e.g. `"document"`, `1`. |
| `baseline.text`, `baseline.expected` | Required nonempty string and nonempty object of string values | Original input and approved observable answers, e.g. `{"invoice":"INV-42","amount":"1200"}`. |
| `variants` | Required array, possibly empty | Each object requires `name`, `kind`, `text`, `expected`. Allowed kinds are `preserving`, `changing`, `fault`. Use the same expected keys in every case. |

**Author metadata fields.** The metadata file is optional for a basic fixture. When supplied, the first five fields below are required. The fields become `proposal.metadata` inside an approval. Unknown properties are rejected.

| JSON key | Type / default | Meaning and use |
| --- | --- | --- |
| `contract_id` | Required string | Stable business reference, e.g. `FIN-INV-001`. Across revisions, registry lookup still uses project + scenario name + version. |
| `owner` | Required string | Team accountable for the policy. The reviewer on a particular approval can be a different person. |
| `description` | Required string | One sentence explaining the promise in business terms. |
| `contract_types` | Required nonempty array | One or more of `factual`, `semantic`, `decision`, `action`, `state`, `temporal`, `resilience`. These labels describe coverage. Each executable rule separately selects an oracle. |
| `modalities` | Required nonempty array | Allowed channels, `text` and/or `voice`. Execution rejects channels outside this list. Text documents use `text`. |
| `preconditions` | String array, default `[]` | Assumptions to verify when preparing the fixture, e.g. one invoice per input. |
| `forbidden_behavior` | String array, default `[]` | Outcomes the owner prohibits. Make each testable by adding a labeled case, such as an unreadable amount with expected `""`. |
| `dependencies` | String array, default `[]` | Related contract IDs for reviewer navigation. Direct self-dependencies are rejected. Scheduling dependencies is future work. |
| `max_executions` | Optional positive integer, default null | Caps the number of target cases per run, including repetitions. Four allowed cases means one baseline and three variants at one repetition. This counts target executions, not provider requests. |

**Files CrashLab produces.** A draft has required top-level `scenario`, `fields`, `source` and `rationale`. Its format discriminator `schema_version` defaults to 1. Discovery also writes `generation_id` and UTC `created_at`. These two provenance fields and the `metadata` and `specification` objects are optional when reading older drafts. Source-backed drafts include a `specification` with required `project`, `level`, `severity`, `source_ref`, `source_text`, `source_hash` and `rules`. Each rule requires `field`, `requirement` and `evidence`; `oracle` defaults to `exact`. An approval wraps this draft in `proposal` and requires `reviewer`, `approved_at` and `digest`. Lifecycle is represented by the artifact itself: a draft goes to review, an approval goes to execution. Reuse the saved approval for release comparisons; fresh discovery creates a new generation.

To inspect the exact schema offline, run `python -m crashlab schema metadata` or `python -m crashlab schema draft`. The schema's `required` array lists mandatory properties at each object level; follow the definitions in `$defs` for nested objects.

### Author a clinic rule

1. **Write a policy with an observable consequence.** In `examples/appointment-requirements.txt`, each offline rule is a UTF-8 line in the form `field: requirement`. For example, `booking_count: Record exactly one booking after confirmation and zero before it. Repeating confirmation must preserve the booking count.` Ask the domain owner which state can establish that count.
2. **Supply ground truth.** In `examples/appointment.json`, set the scenario name, positive integer version, baseline script and expected string-valued fields. A newline separates turns. Give each variant a unique name, a category, its own script and the same expected field names. A preserving variant keeps the baseline expectations. A changing variant needs at least one different value. For a fault, specify the desired recovery behavior.
3. **Generate the draft.** After setup, run the first command in [the source-backed workflow](#source-backed-review-and-release-workflow). The requirement and scenario are inputs. The resulting proposal includes the source snapshot, selected fields and executable rules.
4. **Read one rule end to end.** The requirement line above becomes the following item inside `specification.rules`. The evaluator reads `booking_count` from the target result and compares it with the expected value for that particular case. For the interrupted call the expected string is `"0"`; for the repeated confirmation it is `"1"`.

```json
{
  "field": "booking_count",
  "requirement": "Record exactly one booking after confirmation and zero before it. Repeating confirmation must preserve the booking count.",
  "evidence": "booking_count: Record exactly one booking after confirmation and zero before it. Repeating confirmation must preserve the booking count.",
  "oracle": "exact"
}
```

**Contract metadata reference**

| Fields | Who supplies them and what they control |
| --- | --- |
| `scenario.name`, `scenario.version`, `specification.project` | The author chooses a stable identity, for example `clinic / appointment / 1`. Increment the revision when changing a registered contract. The CLI dispatches built-in targets by scenario name. |
| `schema_version`, `source`, `rationale` | Discovery records the contract format version, derivation method and reason for selecting fields. |
| `source_ref`, `source_text`, `source_hash` | Discovery captures where the normalized policy came from and its content digest. Change the source file and regenerate when policy changes. |
| `level`, `severity` | Choose `model`, `pipeline` or `application` and `low`, `medium`, `high` or `critical`. These classify the contract for reviewer judgment. |
| `target_component`, `languages`, `parent_contracts` | Optional descriptive metadata in the specification, such as `"scheduler"`, `["en-IN","hi-IN"]` and a list of related contract references. The voice language map separately controls synthesis per case. |
| `fields`, `rules`, `review_notes` | Select which target fields count. Each source-backed field needs one rule and a verbatim evidence quote. Use `exact` for amounts, slots and counts. Use `semantic` for wording where equivalent meanings are acceptable. Resolve review notes before approval. |
| `operators`, `repetitions` | The specification selects mutation categories and 1–100 executions per selected case. Repetitions multiply speech and evaluation requests during live runs. |
| `reviewer`, `approved_at`, `digest` | Approval records the reviewer, UTC time and fingerprint of the reviewed proposal. Run manifests separately carry target version, run ID and evidence from execution. |

Edit the draft before approval, run `inspect`, and read the actual rules even when the issues list is empty. After approval, run the saved approval JSON. An edited proposal needs fresh approval.

## Setup and offline walkthrough

From this repository, use Python 3.11 or later. The commands below are for manual execution.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
mkdir -p runs
python -m crashlab discover examples/appointment.json > runs/draft.json
```

Open the draft. Review each transcript, expected outcome, selected field and rationale. Edit the draft as needed. Approve only after review, and choose a fresh filename for each revision.

```sh
python -m crashlab approve runs/draft.json --reviewer "Your name" > runs/appointment-v1.json
python -m crashlab run runs/appointment-v1.json > runs/appointment-run.json
python -m crashlab replay runs/appointment-run.json 'Hindi confirmation'
python -m pytest
```

Inspect `counts` in the manifest. Each trace includes its input, parent case, expected values, observation and field checks. A target exception yields an error trace. A completed command can report failed checks, so inspect counts before accepting a release. Try the same workflow with `examples/document.json` for invoice facts across table-to-prose conversion or `examples/decision.json` for support routing.

## Manual Sarvam checks

### How Sarvam products are used in this engine

| Product | When CrashLab calls it | How its output is used |
| --- | --- | --- |
| [Sarvam Chat](https://docs.sarvam.ai/api/token-factory/chat-completions) | Discovery with `--sarvam`, paraphrase generation, or `report --explain` on field failures | Proposes rules or inputs for review and suggests investigation steps from recorded findings. |
| [Sarvam Translate](https://docs.sarvam.ai/api-reference/text/translate-text) | `translate` or discovery with `--translation` | Produces a target-language candidate. During discovery, Prism screens the pair and the developer reviews it before approval. |
| [Sarvam Prism](https://docs.sarvam.ai/api/token-factory/models/sarvam-prism) | `--prism-review`, generated-variant screening, `run --prism`, or semantic checks | Assesses evidence, screens equivalence, routes synthetic tickets, or judges differing text under a reviewed semantic rule. |
| [Bulbul](https://docs.sarvam.ai/api-reference/text-to-speech/convert) | `run --voice` sends each scripted turn to `bulbul:v3` | Generates a WAV utterance in the language assigned to that case. |
| [Saaras](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) | `run --voice` or `transcribe` sends a short WAV to `saaras:v4` | Returns the recognized words. In a voice run the target receives those words in turn order. |

### Test the clinic phone channel

After the offline walkthrough, use the same approval for both channels. Put your API key in `.env` before the voice run.

```sh
python -m crashlab run runs/appointment-v1.json --voice examples/appointment-voice.json > runs/phone.json
python -m crashlab report runs/phone.json --compare-with runs/appointment-run.json
python -m crashlab replay runs/phone.json 'Hindi confirmation'
```

The voice configuration maps `baseline` and each variant name to a synthesis language. CrashLab makes one synthesis and one transcription request per nonblank turn. Each supported PCM WAV turn must fit the synchronous 30-second limit. Successful round trips retain the script, WAV digest and transcript in the manifest, with raw audio held in memory only. The clinic demo recognizes a limited set of time and confirmation spellings. Punctuation or number formatting can expose a parser failure even when the caller's meaning survives. For a separate recording, `python -m crashlab transcribe your-turn.wav` returns the transcript only. Use synthetic or authorized recordings.

### Try translation and decision routing

Enter your key in the local `.env` file. A fresh checkout can copy `.env.example` to `.env`. Each live command below sends the indicated synthetic data to Sarvam and may consume account credits.

```sh
python -m crashlab translate 'Please book the 11:00 slot.' en-IN hi-IN
python -m crashlab discover examples/decision.json --sarvam > runs/decision-draft.json
# Inspect the selected routing field and rationale before approving.
python -m crashlab approve runs/decision-draft.json --reviewer "Your name" > runs/decision-v1.json
python -m crashlab run runs/decision-v1.json --prism > runs/prism-run.json
```

Review translated wording before adding it as a preserving variant. Inspect the Prism manifest for equivalent billing labels across English and Hindi. Invalid credentials, unavailable models or exhausted quota can prevent live checks. The adapters follow the official [Chat Completions](https://docs.sarvam.ai/api/token-factory/chat-completions), [Text Translation](https://docs.sarvam.ai/api-reference/text/translate-text) and [Prism Decisions](https://docs.sarvam.ai/api/token-factory/models/sarvam-prism) references.

## Integrating a target

Use a plain callable for black-box evaluation. Use a `Pipeline` of named `Stage` transformations for white-box diagnosis. The document demo records extraction, summary construction and fact extraction from that summary. Each stage receives a copy of the previous state. Its input and output are retained in the run manifest.

```python
from crashlab.contracts import Approval
from crashlab.engine import execute
from pathlib import Path

contract = Approval.model_validate_json(Path("runs/appointment-v1.json").read_text())
# Pass your in-memory assistant or simulated tool adapter as the second argument.
manifest = execute(contract, assistant_simulator, target_version="booking-assistant/1.2")
```

## Source-backed review and release workflow

The fixture walkthrough exercises the runtime. To exercise the contract-generation subsystem as well, begin with the clinic's requirement text and use a local version registry.

```sh
python -m crashlab discover examples/appointment.json --source examples/appointment-requirements.txt --project clinic --severity high > runs/clinic-draft.json
python -m crashlab inspect runs/clinic-draft.json
python -m crashlab approve runs/clinic-draft.json --reviewer "Clinic QA" --registry runs/contracts.db > runs/clinic-v1.json
python -m crashlab checkout runs/contracts.db clinic appointment 1 > runs/retrieved.json
python -m crashlab run runs/retrieved.json > runs/release.json
python -m crashlab report runs/release.json
```

1. **Normalize and discover.** Plain-text `field: requirement` lines bind business rules to observable fixture fields. Each draft embeds the normalized source, its hash and a quotation per rule. Add `--sarvam` to discover rules from prose. Add `--prism-review` for an advisory entailment and contradiction assessment. These flags make live requests.
2. **Validate and review.** Inspect unknown or repeated fields, unmatched quotations and unresolved review notes. Correct ambiguous requirements at their source and regenerate the draft. A developer can edit proposed rules or discard the draft. Approval binds the reviewed contents to a digest. The optional registry rejects different contents under the same project, scenario name and version.
3. **Compile and mutate.** Set `specification.operators` and `repetitions` in the draft before approval. The compiler emits compatible labeled variants and links each to the corresponding baseline. For English baselines, discovery accepts `--translation hi-IN` or `--paraphrase` to propose a new preserving input. Prism screens the relationship and a reviewer sees the actual candidate before approval.
4. **Execute and evaluate.** Exact field checks run first. For reviewed rules with `oracle: semantic`, passing `--semantic` to run enables Prism assessment of differing text. An uncertain response becomes an evaluation error. Keep numeric amounts, identifiers and booking counts exact. A case with identical incorrect labels across languages can score consistent while failing correctness twice.
5. **Trace and replay.** Run the document fixture through the offline walkthrough to capture stage snapshots. For a selected document trace, call `document_pipeline.rerun_stage(trace, "read_summary")` from `crashlab.demo`'s document pipeline. This executes that local transform on the recorded input. CLI `replay` instead recomputes field checks using recorded semantic judgments and makes zero model calls.
6. **Compare releases.** Keep the approved contract fixed and pass a distinct target version when calling `execute` for each build. Run `python -m crashlab report runs/candidate.json --compare-with runs/release.json`. A first observed difference identifies where a bad value became visible. Inspect that stage's input before attributing the defect to it.

## Command reference

Run these from the checkout after installation. Prefix every invocation with `python -m crashlab`. Use `python -m crashlab --help` to list commands and `python -m crashlab run --help` for one command's arguments. Commands print JSON to standard output. Use shell redirection to keep drafts, approvals and manifests as separate files.

| Invocation after the prefix | Inputs, options and result |
| --- | --- |
| `schema fixture\|metadata\|draft\|approval` | Choose one file type, e.g. `python -m crashlab schema metadata`. Prints the validation schema without a key. |
| `discover FIXTURE` | Reads a scenario JSON and prints a draft. Add `--source FILE --project NAME --level LEVEL --severity SEVERITY` for a source-backed specification. Defaults are local, application and medium. `--sarvam` enables model discovery. `--prism-review` requires a source. Choose at most one of `--translation LANG` and `--paraphrase` for a generated preserving case. |
| `inspect DRAFT` | Reads a proposal and prints its structural and evidence issues. An empty issues array still requires human review. |
| `discover FIXTURE --metadata FILE` | Adds the author's contract ID, ownership, permitted channels and optional budget to the draft. Combine with the source and project options above. |
| `approve DRAFT --reviewer NAME` | Emits an executable approval. Add `--registry DB` to save the reviewed revision in SQLite. |
| `checkout DB PROJECT NAME VERSION` | Retrieves the approved JSON for that project, scenario and integer revision. |
| `run APPROVAL` | Executes the local reference target and prints a manifest. Add `--voice LANGUAGES_JSON` for the speech channel, `--prism` for the decision target, or `--semantic` to enable a required semantic evaluator. These options can make live requests. |
| `report MANIFEST` | Prints field counts, consistent or inconsistent preserving cases, findings and errors. Add `--compare-with OLDER_MANIFEST` for the same contract digest, or `--explain` for model-assisted investigation of field failures. |
| `replay MANIFEST CASE_NAME` | Recomputes recorded checks offline. Quote names containing spaces. For local document demo runs, `--stage extract`, `--stage summarize` or `--stage read_summary` reruns one transform on its saved input. |
| `translate TEXT SOURCE_LANG TARGET_LANG` | Sends a text string to Sarvam Translate and prints the translated string. Example language codes are `en-IN` and `hi-IN`. |
| `transcribe WAV` | Sends one short local PCM WAV recording to Saaras and prints a JSON object with its transcript. |

## Implementation map

For example, after saving a document run as `runs/document-run.json`, use `python -m crashlab replay runs/document-run.json baseline --stage read_summary` to inspect what the last extraction stage returns on its saved input. For a report with field failures, the optional `report --explain` flag sends those findings to Sarvam chat for suggested investigation steps.

| Responsibility | Entry point | Artifact to inspect |
| --- | --- | --- |
| Source normalization, discovery and validation | `specification.normalize`, `discovery.from_source`, `discovery.assess`, `contracts.validate` | Draft with reviewable evidence |
| Approval, registry and compiler | `contracts.approve`, `registry.Registry`, `engine.compile_plan` | Immutable registered revision and ordered experiments |
| Mutation generation and dispatch | `discovery.generate_variant`, `engine.MUTATIONS` | Named input, category and expected outcome |
| Execution and evaluation | `engine.execute`, `engine.evaluate`, `sarvam.Sarvam.semantic_check` | Field checks and recorded judgments |
| Lineage and diagnostic replay | `trace.Pipeline.observe`, `Pipeline.rerun_stage`, `engine.replay` | Baseline parent IDs and ordered stage snapshots |
| Reporting and release comparisons | `reporting.report`, `reporting.compare` | Field counts, consistency, localized findings and changed cases |

## Limits and roadmap

**Relationship to the brainstorm.** The implementation supports example- and text-source ingestion, optional Sarvam discovery and validation, developer approval, versioned registration, deterministic compilation, execution and evidence-based reporting. Contract classification, preconditions and relationship IDs are review metadata. Modality and case budget are enforced. Project/suite policy inheritance, automatic dependency traversal, per-contract hard timeouts and process isolation remain design items. Real adapters own their external side effects and isolation. Use synthetic targets in the supplied walkthroughs.

The built-in targets simulate behavior in memory. Real applications need adapters that expose their actual observable state. The appointment example checks end state and confirmation boundaries through separate cases. Event-order checks over an external tool ledger require additional instrumentation. Source ingestion currently covers plain text and JSON fixtures. Semantic judgments need calibration against human labels in each deployment. A model-assisted check consumes account credits, and a model update can change its judgment. Manifests retain supplied text and stage states locally, so use synthetic fixtures for these examples.

Roadmap items include OpenAPI and PDF ingestion, streaming and noisy-call voice tests, event-order assertions, dependency-aware recompilation and pairwise coverage planning. Diagnostic reruns require an explicitly supplied replayable local stage. A black-box API exposes only its input and response.

## AI Gurukulam: human-first reliability lab (updated)

Run `streamlit run playground.py` from the repository root after installing the existing project dependencies. Supply a Sarvam key in the masked sidebar or through `SARVAM_API_KEY` in the process environment. Learn explains the business impact; Experiment runs reviewed fixtures; Build accepts custom inputs and expected values for supported text targets. Optional live Sarvam scenario discovery proposes additional edge cases; users must review their expected outcomes before execution. Structural validation is not proof of semantic correctness.

```mermaid
flowchart TD
 R[Business guarantees] --> C[Reusable contracts]
 C --> E[Reviewed experiments and independent oracles]
 E --> T[Live Sarvam text target]
 T --> A[CrashLab deterministic assertions]
 A --> P[Reliability profile and evidence explorer]
```

Invoice, appointment and routing contracts are reusable across cases. Each experiment carries its own expected values, which the runner binds to assertions without sending them to the target. Refund retains the existing sandbox suite and its case-specific contracts. Refund state is a projection of model-proposed payments, not a real transaction or a live dependency fault. Appointment booking counts are model outputs, not independently observed bookings. No OCR, voice, general external target integration, automated semantic validation or production reliability certification is implied. All live results come from manual execution; no sample score is presented as measured evidence.
