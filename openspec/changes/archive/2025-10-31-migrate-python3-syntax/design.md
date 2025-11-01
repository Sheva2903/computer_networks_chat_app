## Context

The WeApRous project was initially developed for Python 2.7, which has reached end-of-life. The migration to Python 3 is primarily a syntax update rather than an architectural change. The project uses only Python standard library modules, minimizing compatibility concerns.

**Key constraints:**
- Educational codebase - changes must be clear and pedagogical
- No external dependencies to update
- Socket-based I/O requires careful bytes/string handling
- Must maintain existing architecture and patterns
- Student TODO sections must remain intact

**Stakeholders:**
- Course instructors (ensure educational value maintained)
- Students (must be able to run code on modern Python)
- TAs (need to test and grade submissions)

## Goals / Non-Goals

**Goals:**
- Achieve Python 3.6+ compatibility (minimum version with good f-string support)
- Update all print statements to print() functions
- Update all Python 2 stdlib imports to Python 3 equivalents
- Add version checks to prevent Python 2 execution
- Maintain identical runtime behavior and output
- Keep code readable and educational

**Non-Goals:**
- Introducing new Python 3-only features (f-strings, type hints, dataclasses)
- Refactoring existing code structure or logic
- Adding new functionality or capabilities
- Updating coding style beyond syntax requirements
- Supporting Python 2/3 dual compatibility (shims, six library, etc.)
- Optimizing performance or adding async/await

## Decisions

### Decision 1: Target Python 3.6 as Minimum Version
**Rationale**: Python 3.6 (released 2016) provides stable modern features and is widely available on university systems. It's old enough to be reliable but new enough to have f-strings and other modern syntax if we want to use them later.

**Alternatives considered:**
- Python 3.5: Missing f-strings, type hints less mature
- Python 3.8+: May not be available on older university systems
- Python 3.11+: Too recent, would limit student access

### Decision 2: Convert All Print Statements in One Change
**Rationale**: Print statement syntax is the most visible Python 2 feature. Converting all at once ensures consistency and makes the migration clear. Partial migration would create confusion.

**Alternatives considered:**
- Gradual file-by-file migration: Would create inconsistent codebase during transition
- Using `from __future__ import print_function`: Adds complexity and still requires Python 2 compatibility

### Decision 3: Use `urllib.parse` Instead of `urlparse`
**Rationale**: Direct standard library module, no need for compatibility wrappers. The `urlparse` module was reorganized into `urllib.parse` in Python 3.

**Alternatives considered:**
- Using external library like `six`: Adds dependency for minimal benefit
- Implementing custom URL parsing: Unnecessary reinvention

### Decision 4: Add Explicit Version Checks to Entry Scripts
**Rationale**: Provides clear error messages if students accidentally use Python 2. Better than cryptic syntax errors.

**Implementation:**
```python
import sys
if sys.version_info < (3, 6):
    print("Error: This application requires Python 3.6 or higher")
    print("You are running Python {}.{}".format(sys.version_info.major, sys.version_info.minor))
    sys.exit(1)
```

**Alternatives considered:**
- Relying on syntax errors: Confusing for students
- Using setuptools python_requires: Adds packaging complexity
- Shebang only: Not reliable across platforms

### Decision 5: Keep Socket Byte/String Handling As-Is
**Rationale**: The existing code already uses `.encode()` and `.decode()` explicitly, which is Python 3 compatible. No changes needed beyond verification.

**Alternatives considered:**
- Rewriting to use bytes throughout: Would change behavior unnecessarily
- Adding type annotations: Out of scope for this migration

### Decision 6: Update `collections.MutableMapping` Import Path
**Rationale**: In Python 3.3+, abstract base classes moved from `collections` to `collections.abc`. The old import path is deprecated and will be removed in Python 3.10+.

**Alternatives considered:**
- Try/except import fallback: Unnecessary complexity for educational code
- Using dict subclass instead: Would change implementation pattern

## Risks / Trade-offs

### Risk 1: Breaking Student Development Environments
**Impact**: High - Students with only Python 2 installed cannot run code
**Likelihood**: Medium - Many modern systems have Python 3 by default

**Mitigation**:
1. Clear error messages with version checks
2. Updated documentation with Python 3 installation instructions
3. Announcement to students before migration
4. Testing on common platforms (Ubuntu, Windows, macOS)

### Risk 2: Subtle Behavioral Differences
**Impact**: Medium - Integer division, string types, dictionary ordering
**Likelihood**: Low - Code doesn't use Python 2-specific behaviors heavily

**Mitigation**:
1. Comprehensive manual testing of all entry points
2. Focus testing on socket I/O (most likely issue area)
3. Review all `.encode()` and `.decode()` calls
4. Test with actual HTTP requests through proxy

**Known safe areas:**
- No integer division found (`/` vs `//`)
- No `unicode` type usage
- Dictionary `.items()` already Python 3 compatible
- Exception handling already uses `as` syntax

### Risk 3: Third-Party Tool Compatibility
**Impact**: Low - Course infrastructure may assume Python 2
**Likelihood**: Low - Project uses only standard library

**Mitigation**:
1. Coordinate with course infrastructure team
2. Update any grading scripts or automated tests
3. Provide migration timeline to stakeholders

### Trade-off: Not Using Modern Python 3 Features
**Decision**: Keep changes minimal - only syntax compatibility

**Pros**:
- Smaller change scope and risk
- Easier review and testing
- Code remains similar to original for comparison
- Students focus on networking concepts, not Python features

**Cons**:
- Missing opportunity to demonstrate modern Python
- Code less idiomatic by 2025 standards
- Would need future refactor for type hints, f-strings, etc.

**Justification**: The primary goal is maintaining a working educational codebase. Modern features can be introduced incrementally in future changes once baseline Python 3 compatibility is stable.

## Migration Plan

### Phase 1: Preparation (Before Implementation)
1. Backup current working Python 2.7 version
2. Document current behavior with test cases
3. Set up Python 3.6+ test environment
4. Review all socket I/O for bytes/string handling

### Phase 2: Code Changes (Implementation)
1. Import statements (lowest risk)
2. Print function calls (most visible)
3. Version checks (safety net)
4. Documentation updates

### Phase 3: Testing (Validation)
1. Unit-level: Each entry script runs without syntax errors
2. Integration: Full request/response cycles work
3. System: Proxy routing and multi-backend scenarios
4. Edge cases: Error handling, malformed requests

### Phase 4: Deployment
1. Update project README with Python 3 requirement
2. Notify students via course platform
3. Merge changes to main branch
4. Monitor for issues in first week

### Rollback Plan
If critical issues discovered:
1. Revert to Python 2.7 version from backup
2. Identify specific issue in Python 3 code
3. Fix and re-test before second deployment attempt

**Rollback triggers:**
- Core functionality broken (proxy doesn't forward)
- Silent data corruption (byte/string issues)
- Widespread student environment issues (>25% cannot run)

## Open Questions

1. **Should we support Python 2/3 dual compatibility temporarily?**
   - Leaning NO - adds complexity, Python 2 is EOL
   - Decision: Pure Python 3 migration, no compatibility shims

2. **What Python 3 features should be introduced in follow-up changes?**
   - Candidates: f-strings for formatting, type hints for documentation
   - Decision: Defer to separate proposals after base migration stable

3. **Should starter scripts use `python3` shebang or `python`?**
   - Platform dependent - most modern systems alias `python` → `python3`
   - Decision: Use `#!/usr/bin/env python3` explicitly for clarity
   - Students can run with `python3 script.py`

4. **Do we need a requirements.txt file?**
   - Currently no external dependencies
   - Decision: Not needed for this change, revisit if dependencies added later
