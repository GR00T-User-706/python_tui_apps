# Time Punch Change Log

This file records meaningful changes to the Time Punch application and its authoritative design.

## 2026-09-07

### Documentation and Architecture Baseline

Added the canonical Time Punch authority and data-model specification:

- separated Employee from User Account;
- separated Position from System Role;
- defined Permission as WHAT an actor may do;
- defined Scope as WHERE a permission applies;
- defined Authority as WHO an actor may affect or overrule;
- defined Visibility separately from modification authority;
- separated business authority from technical/IT administration;
- established configurable organizational hierarchy and chain-of-command rules;
- prohibited self-escalation and unauthorized horizontal access;
- established compensation and pay-rate history as historical business data;
- established auditability for payroll, compensation, employee, account, permission, scope, punch, and privileged changes;
- established preservation of original punch events when corrections occur;
- distinguished employee availability from scheduled shifts;
- defined deactivation separately from permanent deletion;
- documented break-glass authority and the host/source/runtime trust boundary;
- established the authorization decision model around actor, action, target, context, permission, scope, authority, and audit requirements.

Added repository-level `agents.md` defining operating rules for AI agents and automation, including:

- inspect before modifying;
- work only within authorized scope;
- preserve unrelated work;
- do not invent requirements or repository state;
- do not perform speculative broad refactors;
- enforce security below the UI layer;
- preserve data integrity and use transactions for coupled changes;
- maintain change records;
- validate meaningful changes;
- do not claim tests or results that were not actually performed;
- treat host/root/source/deployment control as a separate higher trust boundary.

### GitHub Direct-Write Authorization

The user explicitly authorized direct GitHub modification for creation of these authoritative documentation files.
