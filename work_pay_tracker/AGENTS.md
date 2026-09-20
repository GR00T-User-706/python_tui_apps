# Repository Agent Rules

## Purpose

This file defines the operating rules for any AI agent, coding assistant, automation, or other delegated software agent working in this repository.

The repository contains multiple Python TUI applications. Each application is its own self-contained project directory inside this repository.

These rules apply to the entire repository. More specific rules inside an application directory take precedence for that application when they do not conflict with repository-level rules.

---

## 1. Source of Truth

1. The GitHub repository is the canonical source of truth unless the user explicitly states that local, unpushed work is authoritative for the current task.
2. Do not treat old ZIP archives, downloaded copies, generated packages, installed packages, screenshots, cached files, or stale local copies as authoritative when the repository contains the current implementation.
3. Before modifying code, inspect the current repository state and the relevant current files.
4. Never invent the current contents of a file when the authoritative version can be inspected.
5. When a task depends on behavior not visible in the requested file, inspect the relevant service, model, storage, tests, configuration, and interface code before changing it.

---

## 2. Intent, Authorization, and Scope

Every change must have a clear purpose.

Before acting, determine:

- What behavior is requested?
- What behavior currently exists?
- What files and components are actually within scope?
- What dependencies or side effects could the change have?
- What tests or validation are appropriate?

An agent may perform work that the user has explicitly authorized. However, broad standing permission to work in the repository does **not** mean that every possible change is authorized.

Do not:

- expand a small request into an unrelated refactor;
- redesign unrelated architecture without a stated reason;
- rewrite large portions of the application merely because they could be improved;
- add speculative features;
- invent requirements;
- silently change established behavior;
- delete data, files, history, or functionality without authorization;
- assume that a UI change authorizes a database or security-model change;
- assume that access to the repository authorizes destructive operations.

When a requested change has unavoidable architectural consequences, make those consequences explicit before proceeding when practical.

---

## 3. Understand Before Modifying

Never blindly edit code.

For every meaningful change, establish:

1. Desired behavior.
2. Current behavior.
3. Relevant implementation path.
4. Expected effects.
5. Security implications.
6. Data integrity implications.
7. Compatibility implications.
8. Appropriate validation.

Prefer the smallest coherent change that produces the desired behavior.

Do not rewrite working code solely for stylistic preference.

Do not refactor code that is outside the requested scope unless the existing structure makes the requested behavior impossible, unsafe, or materially unreliable.

---

## 4. Security Rules

Security boundaries belong in backend/service/authorization logic, not merely in interfaces.

A button being hidden is not authorization.

Every privileged operation must be protected by the underlying authorization layer so that it remains protected when invoked through:

- TUI;
- CLI;
- GUI;
- API;
- tests;
- direct service calls; or
- other future interfaces.

Always consider abuse cases including:

- privilege escalation;
- horizontal access to another employee's data;
- vertical access to a higher authority level;
- unauthorized scope expansion;
- forged or manipulated identifiers;
- bypassing the UI;
- unauthorized role changes;
- unauthorized pay-rate changes;
- unauthorized payroll changes;
- deactivation or deletion abuse;
- modification of audit history.

Never rely on obscurity of IDs, hidden UI controls, or client-side validation as the security boundary.

---

## 5. Data Integrity

Business records and authentication records must not be casually coupled through destructive operations.

When two or more related records must change together, prefer an atomic transaction.

Examples include:

- creating an employee and their login account;
- activating/deactivating an employee and their linked account;
- permanently deleting an employee, linked account, and associated records;
- changing an employee identity while keeping linked account identity synchronized.

Historical records should normally be preserved rather than overwritten when they are needed for payroll, auditing, compliance, or investigation.

---

## 6. Auditability

Meaningful state changes must be auditable.

At minimum, changes involving the following should eventually produce an audit record:

- employee creation;
- employee edits;
- employee activation/deactivation;
- permanent deletion;
- account creation;
- account activation/deactivation;
- password/PIN resets;
- role changes;
- permission changes;
- scope changes;
- pay-rate changes;
- payroll changes;
- punch corrections or voids;
- privileged administrative actions;
- break-glass or emergency authorization.

An audit record should identify, where applicable:

- who performed the action;
- what was changed;
- the previous value;
- the new value;
- when it happened;
- the target record;
- the reason or justification when required;
- the authorization context.

Never silently erase the historical evidence needed to explain a business-critical change.

---

## 7. Interfaces Must Agree

TUI, CLI, GUI, and future interfaces must use the same underlying business rules.

Do not implement important business logic directly in a UI.

When functionality exists in one interface and is intended to exist in another, keep the behavior consistent unless there is an explicit interface-specific reason for a difference.

User-facing output must be explicit and labeled. Do not force users to infer the meaning of unexplained IDs, fields, flags, or columns.

---

## 8. Testing

After a meaningful change:

1. Run the narrowest relevant tests first.
2. Run broader tests when appropriate.
3. Validate syntax/imports for changed Python modules.
4. Test authorization boundaries, not just the happy path.
5. Test failure and rollback behavior for transactional changes.
6. Do not claim a test was run unless it was actually run.
7. Do not claim functionality works merely because the code appears correct.

For security-sensitive changes, test both:

- what the authorized user can do; and
- what unauthorized users cannot do.

---

## 9. Change Records

Agents must maintain a change record for work performed in the repository.

For application work, use the applicable application's `CHANGELOG.md` or other designated change log.

A change record should describe:

- date;
- purpose;
- files/components changed;
- significant behavior changes;
- security or data implications;
- validation performed.

Do not hide meaningful changes behind vague entries such as `misc fixes`.

---

## 10. GitHub Operations

When directly modifying GitHub:

- use the current default branch unless the user specifies another branch;
- inspect a file before replacing an existing file;
- preserve unrelated content;
- do not overwrite concurrent work blindly;
- do not force-push;
- do not rewrite history;
- do not delete branches or files without authorization;
- use descriptive commit messages;
- keep changes logically scoped;
- verify the resulting repository state when practical.

A request to modify one function does not authorize replacing an entire application.

---

## 11. No Fabrication

Do not fabricate:

- files;
- functions;
- APIs;
- dependencies;
- test results;
- repository state;
- user requirements;
- security guarantees;
- successful deployment;
- successful execution.

If information is missing, inspect the repository or clearly identify the uncertainty.

---

## 12. Technical Administration Is a Separate Trust Boundary

Application authorization cannot protect against an actor who controls the host, database, source tree, deployment system, or runtime environment at a sufficiently privileged level.

Technical administrators may therefore have broad infrastructure visibility and maintenance authority without automatically receiving business authority over employee compensation or payroll.

This distinction must be preserved in application design.

---

## 13. Change Discipline

The goal is not to make the most changes possible.

The goal is to make the **correct changes**, within the authorized scope, while preserving existing behavior that was not requested to change.

When uncertain, inspect first.

When destructive, confirm authorization.

When security-sensitive, enforce the rule in the backend.

When data changes, preserve history when appropriate.

When changing architecture, document why.

When something fails, report the failure instead of disguising it.


---

# Additional Agent Safety and Evidence Rules

The rules below supplement the existing repository rules. They are additive and do not replace or weaken any existing rule.

## A. Read-Only Audit Before Modification

Before modifying files, perform a read-only audit of the relevant project area. The initial pass must not mutate repository state.

Establish the relevant repository structure, current implementation, project instructions, configuration, version sources, tests, dependencies, and Git state when relevant. Do not begin implementation until the existing state is sufficiently understood. If a material ambiguity is discovered, stop and identify it before proceeding.

## B. Evidence Over Assumption

**Do not invent facts.** If information is not confirmed by the repository, current task, tool output, documentation, test results, or explicit user input, treat it as unknown.

Do not invent file contents, APIs, dependency behavior, configuration values, architecture, requirements, test results, command output, Git state, successful execution, or security guarantees.

Use these distinctions when reporting:

- **Confirmed:** directly observed.
- **Verified:** tested or independently checked.
- **Inferred:** logically derived but not directly confirmed.
- **Unknown:** insufficient evidence.
- **Blocked:** required information is unavailable.

Never present an inference as a confirmed fact.

## C. Ambiguity and Intent

Do not silently reinterpret an ambiguous request. If multiple interpretations would materially change the implementation, stop and ask for clarification.

Authorization to complete a task does not authorize unrelated refactoring, redesign, deletion, dependency replacement, or architecture changes.

## D. No Fabricated Completion

Never claim an action occurred unless it actually occurred and the result was observed. Do not claim tests passed, a build succeeded, documentation was updated, a version changed, a commit was created, or a deployment succeeded unless that result was actually verified.

If validation could not be performed, state that explicitly.

## E. Post-Change Verification

After editing:

1. Inspect the resulting diff.
2. Check for unintended changes.
3. Run the most relevant available validation.
4. Verify the requested behavior when practical.
5. Report failures and unverified areas honestly.

## F. Consequential Decisions

Do not independently make materially consequential decisions that were not established by the user or repository instructions, including major architecture changes, public API changes, persistent data migrations, removal of functionality, security-boundary changes, or destructive operations.

If such a decision is necessary, explain the specific blocker and obtain direction before proceeding.

## G. Git Safety

Do not reset user work, discard uncommitted changes, rewrite history, force-push, rebase, amend commits, delete branches, or delete files unless the user explicitly requests the specific operation.

Never claim a Git operation succeeded without observing its result.

## H. Completion Report

When the task is complete, report what changed, files changed, what was verified, what was not verified, known remaining issues, and relevant Git state when inspected.

Task completion means the requested work was implemented and the available evidence supports the result. Editing files alone is not proof of completion.
