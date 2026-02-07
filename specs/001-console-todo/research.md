# Research: Phase I - Console Todo App

**Date**: 2026-02-07
**Branch**: `001-console-todo`
**Status**: Complete

## Research Tasks

### 1. Python Project Structure Best Practices

**Decision**: Use UV for package management with src-layout

**Rationale**:
- UV is required by hackathon (Constitution Technology Stack)
- src-layout prevents import confusion and supports proper packaging
- Clean separation enables future phases to import core logic

**Alternatives Considered**:
- Flat layout: Rejected - import issues, harder to package
- Poetry: Rejected - Constitution mandates UV

### 2. In-Memory Storage Pattern

**Decision**: Use a dictionary with auto-incrementing integer keys

**Rationale**:
- O(1) lookup by task ID
- Simple implementation with no dependencies
- Easy to replace with database in Phase II (same interface)
- Counter maintains ID uniqueness even after deletions

**Alternatives Considered**:
- List with index as ID: Rejected - IDs change on deletion
- UUID keys: Rejected - User unfriendly for CLI input
- SQLite: Rejected - Overkill for Phase I, adds dependency

### 3. CLI Menu Framework

**Decision**: Custom menu using standard library only

**Rationale**:
- No external dependencies (Phase I requirement)
- Full control over UX
- Simple input() + match/case pattern sufficient
- Easy to test with mocked stdin/stdout

**Alternatives Considered**:
- Click: Rejected - External dependency
- Rich: Rejected - External dependency, nice-to-have not required
- argparse: Rejected - Better for single commands, not interactive menus

### 4. Testing Strategy

**Decision**: pytest with unit and integration test separation

**Rationale**:
- pytest is industry standard, excellent fixture support
- Unit tests for models and services (fast, isolated)
- Integration tests for CLI flows (slower, end-to-end)
- Supports TDD workflow required by Constitution

**Alternatives Considered**:
- unittest: Rejected - More verbose, less feature-rich
- nose2: Rejected - Less community support than pytest

### 5. Task Entity Design

**Decision**: Dataclass with immutable ID, mutable title/description/completed

**Rationale**:
- Dataclass provides clean __init__, __repr__, __eq__
- Immutable ID prevents accidental modification
- Created_at timestamp supports future sorting/filtering
- Compatible with SQLModel in Phase II (similar patterns)

**Alternatives Considered**:
- Plain dict: Rejected - No type hints, no validation
- NamedTuple: Rejected - Fully immutable, can't update tasks
- Pydantic BaseModel: Rejected - External dependency for Phase I

### 6. Error Handling Pattern

**Decision**: Custom exception classes with user-friendly messages

**Rationale**:
- Separation between internal errors and user-facing messages
- CLI layer catches and displays appropriate feedback
- Service layer can be reused in API without message changes

**Alternatives Considered**:
- Return codes: Rejected - Less Pythonic, harder to handle
- Generic exceptions: Rejected - No semantic meaning

### 7. Input Validation Strategy

**Decision**: Validation at CLI boundary, business rules in service

**Rationale**:
- CLI validates format (non-empty, length limits)
- Service validates business rules (unique constraints if any)
- Clean separation per Clean Architecture principle
- Same service can serve API with its own validation layer

**Alternatives Considered**:
- All validation in model: Rejected - Couples model to UI concerns
- All validation in CLI: Rejected - Business rules leak to UI

## Technology Decisions Summary

| Component | Decision | Justification |
|-----------|----------|---------------|
| Package Manager | UV | Hackathon requirement |
| Project Layout | src-layout | Best practice for packaging |
| Storage | Dict with int keys | O(1) lookup, simple, replaceable |
| CLI Framework | Standard library | No dependencies |
| Testing | pytest | Industry standard, TDD support |
| Task Model | Dataclass | Clean, typed, Phase II compatible |
| Errors | Custom exceptions | Clean separation of concerns |
| Validation | Boundary pattern | Clean Architecture compliance |

## Open Questions

None - All technical decisions resolved.

## Next Steps

Proceed to Phase 1: Design & Contracts
- Create data-model.md with Task entity definition
- Create CLI interface contract
- Create quickstart.md with setup instructions
