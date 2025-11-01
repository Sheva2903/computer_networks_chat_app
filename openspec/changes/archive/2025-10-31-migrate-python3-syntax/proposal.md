# Migrate Python 2.7 Syntax to Python 3

## Why

The WeApRous project currently uses Python 2.7 syntax, which reached end-of-life in January 2020. Python 2.7 is no longer maintained, lacks security updates, and is incompatible with modern Python tooling and libraries. Migrating to Python 3 will:

1. **Enable modern Python features**: Type hints, f-strings, async/await, improved exception handling
2. **Ensure security and maintenance**: Access to ongoing security patches and bug fixes
3. **Improve compatibility**: Work with current Python ecosystem, IDEs, and development tools
4. **Future-proof the codebase**: Align with industry standards and best practices
5. **Educational value**: Teach students modern Python syntax used in professional environments

## What Changes

This change migrates all Python 2.7-specific syntax to Python 3-compatible syntax:

- **Print statements** → `print()` function calls
  - `print "message"` → `print("message")`
  - `print key, value` → `print(key, value)`
  
- **Import statements** → Python 3 module names
  - `from urlparse import urlparse` → `from urllib.parse import urlparse`
  - `from collections import MutableMapping` → `from collections.abc import MutableMapping`

- **String encoding/decoding** → Explicit bytes/str handling
  - Ensure `.encode()` and `.decode()` calls are consistent
  - Handle socket data as bytes properly

- **Dictionary iteration** → Python 3 methods
  - `.items()` already Python 3 compatible (no `.iteritems()` found)

- **Exception handling** → Modern syntax (already compatible)

### Files Affected

**Core daemon modules:**
- `daemon/utils.py` - Import statement changes
- `daemon/dictionary.py` - Import statement changes  
- `daemon/proxy.py` - Print statement changes
- `daemon/backend.py` - Already Python 3 compatible
- `daemon/httpadapter.py` - Already Python 3 compatible
- `daemon/request.py` - Already Python 3 compatible
- `daemon/response.py` - Already Python 3 compatible
- `daemon/weaprous.py` - Already Python 3 compatible

**Entry point scripts:**
- `start_proxy.py` - Print statement and import changes
- `start_sampleapp.py` - Print statement changes
- `start_backend.py` - Already Python 3 compatible

**Configuration:**
- `openspec/project.md` - Update tech stack documentation

## Impact

- **Affected specs**: `core-syntax` (new capability covering Python version compatibility)
- **Affected code**: 5 files with syntax changes, 1 documentation file
- **Breaking change**: **BREAKING** - Requires Python 3.6+ interpreter
- **Migration path**: Users must switch from `python` to `python3` command
- **Student experience**: Students learn modern Python syntax
- **Backward compatibility**: Code will no longer run on Python 2.7
- **Testing impact**: All manual testing must be performed with Python 3

## Dependencies

None - this is a standalone syntax migration with no external dependencies.

## Risks and Mitigation

**Risk**: Breaking existing student workflows that use Python 2.7
- **Mitigation**: Update documentation and starter scripts to use `python3` explicitly
- **Mitigation**: Include clear error messages if Python 2 is detected

**Risk**: Subtle behavior differences between Python 2 and 3
- **Mitigation**: Thorough manual testing of all entry points after migration
- **Mitigation**: Focus on socket byte/string handling which differs most

**Risk**: Students may have Python 2 installed but not Python 3
- **Mitigation**: Add Python version check to entry scripts
- **Mitigation**: Provide clear installation instructions in README
