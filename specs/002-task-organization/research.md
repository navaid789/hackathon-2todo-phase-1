# Research: Phase I Intermediate - Task Organization

**Feature**: `002-task-organization`
**Date**: 2026-02-07

## R1: Priority Enum Design

**Decision**: Use Python `enum.Enum` with integer-weighted values for sort ordering.

**Rationale**: Python's built-in `enum` module provides type safety, string conversion, and iteration — all needed for priority management. Integer weights (HIGH=1, MEDIUM=2, LOW=3) enable natural sorting where higher priority sorts first.

**Alternatives considered**:
- String constants ("high", "medium", "low") — Rejected: no type safety, error-prone comparisons
- Integer-only (1, 2, 3) — Rejected: less readable, no display label built in
- StrEnum — Considered but Enum with properties gives more control over display and weight

## R2: Tag Storage Strategy

**Decision**: Store tags as `list[str]` directly on the Task dataclass.

**Rationale**: For in-memory Phase I, a simple list of strings is sufficient. Tags are normalized on input (lowercase, stripped, max 30 chars, max 10 per task). No need for a Tag entity or many-to-many relationship until persistence is added.

**Alternatives considered**:
- `set[str]` — Rejected: sets don't preserve insertion order, and deduplication can be done at validation time
- Separate Tag class — Rejected: over-engineering for in-memory storage
- `frozenset` — Rejected: immutable, makes add/remove operations awkward

## R3: Due Date Handling

**Decision**: Use `datetime.date` (not `datetime.datetime`) for due dates. Parse with `datetime.strptime` and validate format `YYYY-MM-DD`. Derive display status at view time.

**Rationale**: Due dates are calendar-based (no time component needed). Status (OVERDUE, DUE_TODAY, UPCOMING, NO_DUE_DATE) is computed by comparing `due_date` with `date.today()`, not stored as a field.

**Alternatives considered**:
- `datetime.datetime` — Rejected: unnecessary precision, complicates input
- String storage with format validation — Rejected: loses date comparison capabilities
- Stored status field — Rejected: would need constant recalculation, stale data risk

## R4: Search Implementation

**Decision**: Case-insensitive substring matching across title and description fields.

**Rationale**: Simple and intuitive for a console app. Uses Python's `str.lower()` for case normalization and `in` operator for substring matching. Sufficient for the expected scale (up to 50 tasks).

**Alternatives considered**:
- Regex search — Rejected: over-complex for user-facing console search
- Fuzzy matching — Rejected: requires external library, violates standard-library-only constraint
- Index-based search — Rejected: unnecessary for small in-memory dataset

## R5: Filter Architecture

**Decision**: Single `filter_tasks()` method accepting optional keyword arguments for each filter criterion. Returns a new list (never mutates).

**Rationale**: Composable approach — caller can combine multiple filters in one call. Keeps the API clean and avoids a complex filter object hierarchy.

**Alternatives considered**:
- Filter object pattern — Rejected: over-engineering for 4 filter types
- Chained method calls — Rejected: less intuitive API, more complex implementation
- Separate methods per filter — Rejected: can't combine filters in a single call

## R6: Sort Architecture

**Decision**: Single `sort_tasks()` method accepting sort key (enum/string) and order (asc/desc). Uses Python's built-in `sorted()` with key functions.

**Rationale**: Python's `sorted()` is stable and efficient for small datasets. Key functions map cleanly to task attributes. Null handling (e.g., tasks without due dates) is handled by placing them at the end.

**Alternatives considered**:
- Multiple sort methods — Rejected: code duplication
- SQL-like query builder — Rejected: over-engineering for in-memory list
- Custom comparator class — Rejected: `sorted()` with key function is more Pythonic

## R7: Menu Layout

**Decision**: Expand from 6 to 9 menu options. Keep original 5 CRUD operations at positions 1-5. Add Search (6), Filter (7), Sort (8), and move Exit to 9.

**Rationale**: Groups related operations logically. Existing muscle memory for options 1-5 is preserved. New features are discoverable at the end.

**Alternatives considered**:
- Submenu approach — Rejected: adds navigation depth, less discoverable
- Keep Exit at 6, insert new before — Rejected: breaks existing user muscle memory
- Two-column layout — Rejected: harder to parse in a terminal
