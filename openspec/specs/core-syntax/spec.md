# core-syntax Specification

## Purpose
TBD - created by archiving change migrate-python3-syntax. Update Purpose after archive.
## Requirements
### Requirement: Python 3.6+ Compatibility
The WeApRous system SHALL be compatible with Python 3.6 and higher versions, ensuring all syntax, imports, and runtime behavior conform to Python 3 standards.

#### Scenario: Python 3 Interpreter Execution
- **WHEN** any WeApRous entry script is executed with Python 3.6+
- **THEN** the script SHALL run without syntax errors or import failures
- **AND** the runtime behavior SHALL match Python 2.7 behavior functionally

#### Scenario: Python 2 Rejection
- **WHEN** any WeApRous entry script is executed with Python 2.x
- **THEN** the script SHALL exit immediately with a clear error message
- **AND** the error message SHALL indicate Python 3.6+ is required
- **AND** the error message SHALL display the current Python version

### Requirement: Print Function Usage
All print statements SHALL use Python 3 print() function syntax throughout the codebase.

#### Scenario: Print Function Calls
- **WHEN** code needs to output to console
- **THEN** it SHALL use `print(message)` function syntax
- **AND** NOT use `print message` statement syntax
- **AND** multiple values SHALL be comma-separated: `print(value1, value2)`

#### Scenario: Formatted Print Output
- **WHEN** code needs to print formatted strings
- **THEN** it SHALL use `.format()` method with print() function
- **EXAMPLE**: `print("[Proxy] Host: {}".format(hostname))`
- **AND** output content SHALL remain identical to Python 2 version

### Requirement: Python 3 Standard Library Imports
All import statements SHALL use Python 3 standard library module names and paths.

#### Scenario: URL Parsing Import
- **WHEN** code needs to parse URLs
- **THEN** it SHALL import: `from urllib.parse import urlparse`
- **AND** NOT import: `from urlparse import urlparse`
- **AND** the `urlparse()` function SHALL work identically to Python 2

#### Scenario: Collections ABC Import
- **WHEN** code needs abstract base classes from collections
- **THEN** it SHALL import: `from collections.abc import MutableMapping`
- **AND** NOT import: `from collections import MutableMapping`
- **AND** the `MutableMapping` class SHALL work identically to Python 2

### Requirement: Bytes and String Handling
Socket I/O and HTTP operations SHALL correctly handle bytes and string types according to Python 3 semantics.

#### Scenario: Socket Receive as Bytes
- **WHEN** receiving data from socket with `.recv()`
- **THEN** the return value SHALL be of type `bytes`
- **AND** SHALL be decoded to `str` using `.decode()` before string operations
- **EXAMPLE**: `msg = conn.recv(1024).decode()`

#### Scenario: Socket Send as Bytes
- **WHEN** sending data through socket with `.sendall()`
- **THEN** the input value SHALL be of type `bytes`
- **AND** string values SHALL be encoded using `.encode()` before sending
- **EXAMPLE**: `conn.sendall(response.encode('utf-8'))`

#### Scenario: HTTP Content Type Consistency
- **WHEN** building HTTP responses
- **THEN** headers SHALL be bytes type when combined with bytes body
- **OR** proper encoding SHALL be applied before concatenation
- **AND** client SHALL receive valid HTTP response format

### Requirement: Version Detection
Entry point scripts SHALL detect and validate Python interpreter version before execution.

#### Scenario: Minimum Version Check
- **WHEN** entry script (`start_backend.py`, `start_proxy.py`, `start_sampleapp.py`) begins execution
- **THEN** it SHALL check `sys.version_info`
- **AND** SHALL verify version is >= (3, 6)
- **AND** SHALL exit with status code 1 if version check fails

#### Scenario: Version Error Message
- **WHEN** Python version check fails
- **THEN** SHALL print: "Error: This application requires Python 3.6 or higher"
- **AND** SHALL print: "You are running Python X.Y" with actual version
- **AND** SHALL call `sys.exit(1)` to terminate

### Requirement: Backward Compatibility Removed
The system SHALL NOT support Python 2.7 execution or maintain Python 2/3 dual compatibility.

#### Scenario: No Python 2 Support
- **WHEN** attempting to run any module with Python 2
- **THEN** version check SHALL fail with clear error
- **OR** Python 2 interpreter SHALL encounter syntax error in print statements
- **AND** no compatibility shims or `from __future__` imports SHALL be used

#### Scenario: Clean Python 3 Syntax
- **WHEN** reviewing codebase
- **THEN** all syntax SHALL be idiomatic Python 3
- **AND** no Python 2 legacy patterns SHALL remain
- **AND** no compatibility libraries (six, future) SHALL be imported

### Requirement: Educational Clarity
Python 3 migration SHALL maintain code clarity and educational value for students.

#### Scenario: Minimal Syntax Changes
- **WHEN** migrating to Python 3
- **THEN** changes SHALL be limited to compatibility requirements
- **AND** SHALL NOT introduce advanced Python 3 features (f-strings, type hints, async)
- **AND** code structure and logic SHALL remain identical

#### Scenario: Student TODO Preservation
- **WHEN** syntax migration is applied
- **THEN** all student TODO comments SHALL remain unchanged
- **AND** incomplete sections SHALL still require student implementation
- **AND** educational progression SHALL not be affected

#### Scenario: Consistent Patterns
- **WHEN** students read migrated code
- **THEN** all print() calls SHALL use consistent style
- **AND** all imports SHALL follow Python 3 conventions
- **AND** code SHALL serve as example of modern Python syntax

