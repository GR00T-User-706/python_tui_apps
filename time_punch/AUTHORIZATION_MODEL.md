# Time Punch: Canonical Authority, Identity, Scope, and Data Model

**Status:** Canonical design authority

**Applies to:** `time_punch/`

**Purpose:** This document defines what the major concepts in Time Punch mean, how they relate to one another, and how authority must be enforced. It is the authoritative conceptual reference for future implementation work.

If implementation conflicts with this document, do not silently redefine the concept. Either correct the implementation or explicitly revise this document as part of an authorized architectural change.

---

# 1. Core Principle

Time Punch must never collapse employment, organizational position, authentication, technical administration, permissions, scope, and authority into one field or one concept.

The system distinguishes:

- **Person/Employee:** who works for the organization;
- **Position:** what job the person performs;
- **Organizational hierarchy:** where that position sits in the chain of command;
- **User Account:** what identity can authenticate to the software;
- **System role:** a reusable collection of technical/application capabilities;
- **Permission:** a specific action the account may perform;
- **Scope:** the set of records or organizational territory to which a permission applies;
- **Authority level:** the person's position in the organizational chain of authority;
- **Audit:** the historical record of significant actions and changes.

These concepts are related, but they are not interchangeable.

---

# 2. The Mental Model

Use this model when designing or reviewing authorization:

```text
PERMISSION = WHAT may I do?
SCOPE      = WHERE may I do it?
AUTHORITY  = WHO may I affect or overrule?
AUDIT      = WHO did WHAT, to WHOM, WHEN, and WHY?
```

An authorization decision is therefore not simply:

```text
if role == "manager": allow()
```

It must consider the actor, requested action, target, scope, authority relationship, and any additional approval or risk requirements.

---

# 3. Employee

An **Employee** is a business/personnel record.

The employee record represents the person's relationship with the organization, not their ability to log into the software.

An employee may contain, as the system develops:

```text
Employee
├── Employee ID
├── Employee Number
├── Legal Name
├── Display Name
├── Contact Information
├── Employment Status
├── Hire Date
├── Termination Date
├── Position
├── Department
├── Location / Locations
├── Supervisor
├── Pay Type
├── Current Pay Rate
├── Compensation History
├── Availability
├── Scheduling Information
└── Linked User Account(s), where applicable
```

An employee may exist without a login account.

A login account may exist without being linked to an employee.

These are intentional states.

---

# 4. User Account

A **User Account** is an authentication and application-access identity.

A user account contains information such as:

```text
User Account
├── Account ID
├── Login Identity
├── Authentication Credential
├── System Role(s) / Capabilities
├── Active Status
├── Linked Employee, optional
└── Account Audit Information
```

The account answers:

> Who is authenticating to the software, and what application capabilities are associated with that identity?

An account is not automatically an employee.

For example:

```text
Account #1
Login: root
Employee: Not linked
Purpose: Technical/application administration
```

is valid.

Likewise:

```text
Employee #42
Name: Jane Smith
Login Account: #17
```

is valid.

---

# 5. Employee Login Identity

For ordinary employee clock-in use, the employee's name is the human-facing login identity.

The employee should not be forced to maintain a separate arbitrary username merely to use the time clock.

The normal employee authentication flow is intended to be:

```text
Select Employee Name
        ↓
Enter Employee PIN
        ↓
Authenticate
        ↓
Access only authorized employee functions
```

Employee PINs and administrator/system passwords are separate authentication mechanisms with different usability requirements.

Employee authentication must still be securely hashed/stored and must never be stored as plaintext.

---

# 6. Position Is Not Role

A **Position** describes a person's job in the organization.

Examples in a restaurant:

```text
Server
Host
Bartender
Cook
Back-of-House Cook
Shift Manager
Assistant Manager
General Manager
Area Manager
District Manager
Regional Manager
Owner
```

Examples in landscaping:

```text
Crew Member
Senior Crew Member
Crew Lead
Foreman
Field Supervisor
Operations Manager
General Manager
Owner
```

These are positions, not software permissions.

Never create an enormous `Role` enumeration containing every possible job title.

A position may contribute to authority, but it does not by itself define every software permission.

---

# 7. Organizational Hierarchy

The organization has an explicit chain of authority.

A possible restaurant hierarchy is:

```text
Owner
  ↓
Regional Manager
  ↓
District Manager
  ↓
Area Manager
  ↓
General Manager
  ↓
Assistant Manager
  ↓
Shift Manager
  ↓
Staff
```

A different organization may use a different hierarchy.

Therefore the hierarchy must be configurable rather than hard-coded to restaurant terminology.

The hierarchy answers:

> Who is above whom for this organization and organizational context?

Authority normally flows downward, not upward.

A lower authority level must not be able to modify, promote, demote, or otherwise control a higher authority level merely because it has a general management permission.

---

# 8. Authority Level

Every position that participates in the organizational chain may have an authority level or equivalent ordering.

Example:

```text
Owner             100
Regional Manager   90
District Manager   80
Area Manager       70
General Manager    60
Assistant Manager  50
Shift Manager      40
Employee           10
```

The numbers are illustrative, not canonical values.

The important rule is relative ordering:

```text
Higher authority > lower authority
```

A lower authority must not be able to change the authority configuration of a higher authority unless a separately defined higher-level override mechanism explicitly permits it.

---

# 9. Permission

A **Permission** describes an action.

Examples:

```text
EMPLOYEE_VIEW
EMPLOYEE_CREATE
EMPLOYEE_EDIT
EMPLOYEE_DEACTIVATE
EMPLOYEE_DELETE

PUNCH_VIEW
PUNCH_EDIT
PUNCH_VOID

SCHEDULE_VIEW
SCHEDULE_EDIT

PAY_RATE_VIEW
PAY_RATE_EDIT
PAYROLL_VIEW
PAYROLL_EDIT
PAYROLL_APPROVE

ACCOUNT_VIEW
ACCOUNT_CREATE
ACCOUNT_DISABLE
ACCOUNT_EDIT

ROLE_VIEW
ROLE_ASSIGN

AUDIT_VIEW
SYSTEM_CONFIG
SYSTEM_MAINTENANCE
DEVICE_MANAGEMENT
```

Permissions should be granular enough that technical administration does not automatically grant business authority.

---

# 10. Scope

**Scope defines WHERE a permission applies.**

Examples:

```text
Entire Organization
Region A
District 12
Area 4
Location 101
Department: Kitchen
Department: Front of House
Assigned Employees
Direct Reports
```

A person may have broad visibility but narrow modification scope.

For example:

```text
Regional Manager

Can VIEW:
    Most or all of the organization

Can MODIFY:
    Employees and operations within Region A

Cannot MODIFY:
    Regional Manager's superior
    Owner
    Other regions outside assigned scope
```

Scope is not permission.

A user may have a permission but no authority over a particular target because the target is outside the user's scope.

---

# 11. Visibility Is Not Modification

The ability to see information does not imply the ability to change it.

For example, an IT administrator may legitimately have:

```text
PAYROLL_VIEW
EMPLOYEE_VIEW
AUDIT_VIEW
```

while not having:

```text
PAY_RATE_EDIT
PAYROLL_EDIT
PAYROLL_APPROVE
```

This is intentional.

Technical personnel may need broad visibility to diagnose and maintain the application without receiving business authority over compensation or payroll.

Likewise, an owner may have organization-wide visibility while operational changes remain delegated to managers.

---

# 12. Business Authority vs Technical Authority

Time Punch must distinguish business authority from technical authority.

## Business authority

Examples:

```text
Owner
Regional Manager
District Manager
General Manager
Manager
```

Business authority governs employees, compensation, scheduling, payroll, organizational decisions, and similar business functions according to scope and permission.

## Technical authority

Examples:

```text
IT Administrator
System Administrator
Application Administrator
```

Technical authority governs the operation of the software and infrastructure.

Technical administrators may require broad application visibility and maintenance capabilities while intentionally lacking authority to modify business records such as employee pay.

A technical administrator must not receive business permissions merely because the account has a powerful technical role.

---

# 13. Owner Authority

The owner represents the highest normal business authority in an owner-controlled organization.

The owner's organizational scope may encompass the entire organization.

The owner may have authority to view or overrule business decisions throughout the organization according to the organization's policy.

However, this does not mean the application should bypass auditing for the owner.

Owner actions remain auditable.

If a board of directors, legal structure, multiple owners, or other governance model exists, the organization's governance model may supersede the simple owner-at-the-top example.

---

# 14. Managerial Chain of Command

A lower management level cannot automatically modify a higher management level.

Example:

```text
Regional Manager → District Manager
    allowed where permission and scope permit

District Manager → General Manager
    allowed where permission and scope permit

General Manager → Shift Manager
    allowed where permission and scope permit

Shift Manager → Employee
    allowed where permission and scope permit

District Manager → Regional Manager
    denied by hierarchy unless explicitly authorized by a higher-level override
```

The exact hierarchy is organization-specific.

The authorization engine must evaluate the actual configured hierarchy rather than assume a fixed list of titles.

---

# 15. No Self-Escalation

No ordinary user may grant themselves additional authority.

An employee must not be able to:

```text
promote self
change self to manager
change self to administrator
expand self's scope
grant self permissions
change self's pay
approve self's pay change
modify self's audit record
```

A manager must not be able to promote themselves above their authority level.

A manager must not be able to grant themselves administrator or owner authority.

Role, permission, and scope changes must be authorized by an appropriate higher authority or designated administrative policy.

---

# 16. No Horizontal Escalation

A user must not gain access to another peer's protected data merely because both users occupy the same general role.

For example:

```text
Employee A
    must not automatically access
Employee B's payroll
```

unless the system explicitly grants that capability and scope.

Likewise, a manager assigned to one district must not automatically gain modification authority over another district merely because both are managed under the same company.

---

# 17. Compensation

Employee compensation is business data and must be treated as historical financial information.

Employee records should support:

```text
Pay Type
Current Pay Rate
Effective Date
Compensation History
```

Do not treat pay rate as a disposable field whose previous values disappear when the current value changes.

A compensation history should preserve changes such as:

```text
$18.00/hour
Effective 2026-01-01

$19.50/hour
Effective 2026-06-01

$21.00/hour
Effective 2027-01-01
```

Payroll calculations must be able to determine which compensation rate applied to the hours being calculated.

---

# 18. Payroll

Payroll should eventually be modeled independently from the current employee record.

A payroll period may include:

```text
Payroll Period
├── Start Date
├── End Date
├── Status
├── Employee
├── Regular Hours
├── Overtime Hours
├── Applicable Pay Rate
├── Gross Pay
├── Deductions
├── Taxes
├── Net Pay
├── Approval Information
└── Audit Information
```

A closed payroll period must not silently change merely because the employee's current pay rate changes later.

Historical payroll must remain reproducible and auditable.

---

# 19. Time Punches and Corrections

A punch is an event in the historical timekeeping record.

The system must expect human mistakes.

Examples include:

```text
Forgot to clock out
Forgot to clock in
Clocked in for multiple days
Incorrect punch time
Duplicate punch
Missing punch
```

The system should detect suspicious or anomalous conditions when practical.

Example:

```text
CLOCK IN
Monday 07:00

CLOCK OUT
Wednesday 07:00

Duration: 48 hours
Status: Requires Review
```

A correction should not destroy the evidence of the original event.

The audit trail should record:

```text
Original value
Corrected value
Who corrected it
When it was corrected
Reason
Authorization context
```

---

# 20. Availability vs Schedule

These are different concepts.

## Availability

Answers:

> When is the employee available to work?

Example:

```text
Monday     08:00-17:00
Tuesday    08:00-17:00
Wednesday  Unavailable
Thursday   12:00-20:00
Friday     08:00-17:00
```

## Schedule

Answers:

> When has management actually scheduled the employee?

Example:

```text
Monday
08:00-16:30
Location: Store 101
Position: Server
```

Availability must not be mistaken for a scheduled shift.

---

# 21. Employee Lifecycle

The employee lifecycle is:

```text
Create
  ↓
Active
  ↓
Deactivate
  ↓
Inactive
  ↓
Reactivate
  ↓
Active
```

Deactivation is **not deletion**.

Deactivation should normally:

```text
Employee.active = false
Linked Account.active = false
```

while preserving:

```text
Employee record
Account record
Punch history
Payroll history
Compensation history
Audit history
```

Reactivation restores permitted access without recreating the historical identity.

---

# 22. Permanent Deletion

Permanent deletion is a separate administrative operation.

It must not be confused with deactivation.

Permanent deletion should:

- require appropriate authority;
- require explicit confirmation;
- be protected against casual invocation;
- account for linked records and foreign keys;
- be auditable where legally and technically possible.

If organizational or legal requirements require retaining historical payroll or personnel records, permanent deletion must be restricted accordingly.

Deletion policy is therefore not simply a UI feature. It is a data-retention policy decision.

---

# 23. Audit Trail

Significant business and security changes must be auditable.

At minimum, audit events should eventually cover:

```text
Employee creation
Employee edits
Employee activation/deactivation
Employee deletion
Account creation
Account activation/deactivation
Password/PIN reset
Role changes
Permission changes
Scope changes
Pay-rate changes
Payroll changes
Punch corrections
Punch voids
Administrative actions
Break-glass actions
Security-sensitive configuration changes
```

A useful audit record contains:

```text
Actor
Action
Target
Previous Value
New Value
Timestamp
Reason / Justification
Authorization Context
Result
```

Audit records must be protected against ordinary users modifying or deleting their own evidence.

---

# 24. Anomaly Detection

The system should eventually recognize unusual operations rather than blindly accepting every technically valid value.

Examples:

```text
$18/hour → $180/hour

2-hour shift → 48-hour shift

Employee → Administrator

Local manager → organization-wide scope
```

Anomaly detection should normally trigger review or additional authorization rather than silently assuming the change is legitimate.

A legitimate exceptional action must remain possible for an appropriately authorized actor.

---

# 25. Break-Glass Authority

A break-glass mechanism may exist for extraordinary recovery or emergency situations.

Break-glass authority is not an excuse to bypass accountability.

Break-glass actions must be:

- explicitly identified;
- strongly restricted;
- audited;
- associated with a reason;
- visible to appropriate higher authority;
- used only when ordinary authorization is insufficient.

---

# 26. Source and Runtime Trust Boundary

Application permissions cannot protect against an actor who controls the trusted execution environment at a sufficiently high level.

An actor with control over:

```text
Host root access
Database files
Application source
Deployment pipeline
Runtime environment
```

may be able to modify the system outside its normal application authorization model.

This is a higher trust boundary.

Time Punch must not falsely claim that application-level permissions can prevent a fully privileged system administrator from modifying the software itself.

Instead, the application should make normal misuse difficult, privilege escalation resistant, and privileged intervention observable.

---

# 27. Authorization Formula

The conceptual authorization function is:

```text
authorize(
    actor,
    action,
    target,
    context
)
```

The authorization engine should evaluate, as applicable:

```text
1. Who is the actor?
2. Is the actor authenticated?
3. What permission is required?
4. Does the actor possess that permission?
5. What is the actor's scope?
6. Is the target inside that scope?
7. What is the target's authority level?
8. Is the target above, equal to, or below the actor?
9. Is this action permitted against that authority level?
10. Does the action require additional approval?
11. Is the requested change anomalous or unusually risky?
12. What audit record must be created?
```

The interface must never be the sole enforcement point.

---

# 28. Interface Rule

TUI, CLI, GUI, API, and future interfaces must use the same underlying authorization and business services.

The interface may hide unavailable actions for usability.

The backend must still reject unauthorized actions if the interface is bypassed.

For example, this is insufficient:

```python
if user.role == "manager":
    show_pay_button()
```

The actual service must enforce the operation independently.

---

# 29. Example: Restaurant

A restaurant might configure:

```text
OWNER
    Scope: Entire Organization
    Business authority: Highest

REGIONAL MANAGER
    Scope: Region A
    Authority: Below Owner

DISTRICT MANAGER
    Scope: District 12
    Authority: Below Regional Manager

GENERAL MANAGER
    Scope: Location 101
    Authority: Below District Manager

SHIFT MANAGER
    Scope: Assigned Shift / Location
    Authority: Below General Manager

SERVER
    Scope: Own employee record
    Authority: Operational staff
```

Separately:

```text
IT ADMINISTRATOR
    Technical scope: Entire application
    Payroll visibility: Possible
    Payroll modification: Not automatically granted
```

The IT administrator can troubleshoot the payroll subsystem without being the person who determines employee compensation.

---

# 30. Example: Landscaping

The same software could instead configure:

```text
OWNER
    ↓
OPERATIONS MANAGER
    ↓
FIELD SUPERVISOR
    ↓
FOREMAN
    ↓
CREW LEAD
    ↓
CREW MEMBER
```

The underlying authorization architecture does not change.

Only the organization's positions, hierarchy, scopes, and assigned capabilities change.

---

# 31. Canonical Separation

The following table is authoritative:

| Concept | Answers | Example |
|---|---|---|
| Employee | Who works here? | Jane Smith |
| Position | What job do they perform? | General Manager |
| User Account | Who can authenticate? | Account #17 |
| Authentication | How do they prove identity? | PIN/password |
| Permission | What may they do? | PAY_RATE_EDIT |
| Scope | Where may they do it? | District 12 |
| Authority | Who may they affect/overrule? | Lower authority only |
| Visibility | What may they see? | Organization-wide payroll view |
| Audit | What happened and who did it? | Manager changed rate from $18 to $20 |
| Technical authority | Who maintains the software? | IT Administrator |
| Business authority | Who governs the business? | Owner |

Do not merge these concepts merely to simplify implementation.

---

# 32. Future Implementation Direction

The application should evolve toward these modular domains:

```text
identity/
    authentication
    accounts

people/
    employees
    employment
    positions

organization/
    departments
    locations
    hierarchy
    supervisors

authorization/
    permissions
    roles
    scopes
    authority evaluation

compensation/
    pay rates
    compensation history

scheduling/
    availability
    shifts

punches/
    clock events
    corrections

payroll/
    periods
    calculations
    approvals
    historical records

audit/
    audit events
    privileged actions
```

The exact directory structure may evolve, but the conceptual separation must remain.

---

# 33. Non-Negotiable Security Requirements

The following must remain true:

1. An employee cannot promote themselves.
2. An employee cannot grant themselves permissions.
3. An employee cannot expand their own scope.
4. A manager cannot automatically modify a higher authority.
5. A user cannot access another user's protected records merely by changing an ID.
6. Hidden UI controls are not treated as security.
7. Authorization is enforced below the interface layer.
8. Technical administration does not automatically equal business authority.
9. Pay-rate changes are auditable.
10. Payroll history is preserved.
11. Punch corrections preserve evidence of the original event.
12. Deactivation does not destroy historical records.
13. Permanent deletion is distinct from deactivation.
14. Privileged operations are auditable.
15. Break-glass operations are auditable.
16. Historical records must not silently change because current employee data changed.
17. No authentication credential is stored in plaintext.
18. The system must not claim application-level security can defeat control of the host, source tree, database, or runtime environment.

---

# 34. Final Design Principle

Time Punch is not merely a clock-in application.

It is intended to become an employee, timekeeping, organizational authority, compensation, scheduling, and payroll platform.

The architecture must therefore model authority explicitly instead of hiding it inside vague roles.

The core rule is:

```text
IDENTITY tells us WHO.

POSITION tells us WHAT JOB.

HIERARCHY tells us WHO IS ABOVE WHOM.

PERMISSION tells us WHAT ACTION IS ALLOWED.

SCOPE tells us WHERE THAT ACTION APPLIES.

AUTHORIZATION determines WHETHER THIS SPECIFIC ACTION IS ALLOWED.

AUDIT records WHAT ACTUALLY HAPPENED.
```

That separation is the foundation for every future Time Punch feature.
