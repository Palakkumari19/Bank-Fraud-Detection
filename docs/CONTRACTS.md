# Phase 1 · Monitoring contract v1

Given observed candidate transfer e at UTC time t and accessible history H strictly
before t, later rank accounts and return connected evidence for human investigation.
Maximize target account recall within K daily reviews while tracking network recovery,
benign alerts and delay. No automated action. Fraud concerns misuse, AML concerns
possible concealment. Labels describe simulated episodes only.

Functional requirements are reproducible parties, access events, a funded ledger,
three scenario families and benign controls, followed in later phases by ordered
replay, explainable ranking and case review. Non-functional requirements are exact
money, auditable IDs, separate truth, bounded memory, deterministic seeds and
fail-closed validation. See [evaluation](EVALUATION.md) and [roadmap](ROADMAP.md).

## Data dictionary and logical model

SQLite v1 uses STRICT tables. Within one run all IDs are positive integers, opaque
join keys only. All fields required unless marked optional. Times are integer Unix
seconds UTC. The following lists give columns in export order. First column is PK
unless a composite key is specified. Arrows indicate FKs.

| Table | Fields and meaning |
|---|---|
| customers | id, kind (individual or business) |
| accounts | id, customer → customers, opened (time), opening (nonnegative paise) |
| beneficiaries | sender and recipient → accounts (composite PK), added (time saved). Distinct endpoints. A payment need not use a saved payee. |
| devices | id, registered (first observed time). Registration is a device event, not proof of ownership. |
| logins | id, account → accounts, device → devices, ts (attempt), success (0/1) |
| transfers | id, ts (completion), sender and recipient → accounts, amount (positive paise), currency (INR). No self transfers. |
| private episodes | id, family, variant, suspicious (0/1), start and end (first and last transfer inclusive) |
| private legs | transfer_id (PK), episode → episodes. One planted episode per marked transfer. |
| private members | episode → episodes and account (composite PK), role (target, peer or control) |
| private access | login (PK), episode → episodes. Links supporting sessions. |

Cross-file keys resolve against the same run only. Validate them offline. Absence
of membership means background activity. Keep run configuration separate from
event files. Never expose episode schedules, seed, generator profiles, row IDs as
predictors or post-run balances. A future reader must project allowed fields and
apply as-of filters to every table including logins and saved payees.

Reject duplicates, missing references, use before opening or registration,
nonpositive amounts and insufficient funds. Debit and credit together. Initial
funds are the only source of value. Use integer INR paise (100 per rupee) within
signed 64-bit bounds. External adapters must retain original paid and received
values, currencies, scales, timestamp resolution and timezone provenance. Never
round through floats or sum incompatible currencies. Quarantine ambiguous inputs.

Read by (ts,id). IDs only break ties for storage. For scoring freeze state for
each timestamp and update after all candidates. Late arrivals require audited
replay. V1 is idealized with immediate availability. For example A pays B at
09:00, B pays C at 09:10 and C pays A at 09:15. Expected candidate evidence at
09:15 is all three edges. Tying the first two removes strict path eligibility.

## Proposed PostgreSQL extension, Phase 6

```mermaid
erDiagram
  CUSTOMERS ||--o{ ACCOUNTS : owns
  ACCOUNTS ||--o{ BENEFICIARIES : saves
  ACCOUNTS ||--o{ BENEFICIARIES : destination
  ACCOUNTS ||--o{ TRANSFERS : sends
  ACCOUNTS ||--o{ TRANSFERS : receives
  ACCOUNTS ||--o{ LOGINS : accesses
  DEVICES ||--o{ LOGINS : originates
  ACCOUNTS ||--o{ RISK_HISTORY : scored
  RISK_HISTORY ||--o{ ALERTS : triggers
  ALERTS ||--o{ EVIDENCE : explains
  TRANSFERS ||--o{ EVIDENCE : supports
  LOGINS ||--o{ EVIDENCE : supports
  ALERTS ||--o{ CASE_ALERTS : linked
  CASES ||--o{ CASE_ALERTS : contains
  CASES ||--o{ CASE_NOTES : records
```

Extend the [architecture tables](ARCHITECTURE.md) with the customer, beneficiary,
login and device relations above. Scope every PK and FK by run_id → runs.
Add risk_history(id PK, account FK, as_of, version, score between 0 and 1),
unique(account, as_of, version), and risk_id FK to alerts. Use case_notes(id PK,
case_id FK, author, created_at, nonempty body) for narrative and case_actions for
status changes. Evidence belongs to an alert through a revision. Allow either a
transfer FK or login FK with an exclusive-or check. Use restrictive deletes.

Index both transfer endpoints separately with time and ID, login by account/time
and device/time, beneficiaries by recipient, accounts by customer, notes by case/time,
evidence by referenced event and case_alerts by alert. Composite PKs cover forward
lookups. This costs writes but avoids scanning histories. Separate customers from
accounts for multiple products. Junction tables avoid repeated lists. Store immutable
opening balances and derive current balances to avoid conflicting copies. Versioned
risk snapshots preserve decisions even as history grows.
