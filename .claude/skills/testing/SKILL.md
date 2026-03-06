---
name: testing
description: Write and run tests, coverage analysis, test strategies
---

# Testing Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Writing unit, integration, or end-to-end tests
- Running test suites (pytest, jest, vitest)
- Analyzing test coverage
- Designing test strategies for new features
- Debugging failing tests
- Setting up test infrastructure

## Key Capabilities
- **Pytest**: Fixtures, parametrize, async tests, conftest, markers
- **Jest/Vitest**: React component testing, mocking, snapshots
- **Coverage**: Line coverage, branch coverage, identifying gaps
- **Test Design**: Arrange-Act-Assert, edge cases, boundary testing
- **Mocking**: Dependency injection, monkeypatching, mock servers
- **CI Integration**: Running tests in CI, test parallelization

## Jehuty-Specific Testing

### Backend (Pytest)
```bash
cd backend
pytest -v                          # Run all tests
pytest app/tests/test_agents.py -v # Specific test file
pytest -k "test_spawn" -v          # Pattern match
pytest --cov=app --cov-report=html # Coverage report
```

### Frontend (Jest/Vitest)
```bash
cd frontend
npm test                # Run all tests
npm test -- --watch     # Watch mode
npm test -- --coverage  # With coverage
```

## Best Practices
- Test behavior, not implementation details
- Use descriptive test names: `test_spawn_agent_with_invalid_model_returns_400`
- One assertion per test when possible (multiple related assertions OK)
- Use fixtures for shared setup, avoid test interdependence
- Mock external dependencies (APIs, file system, databases)
- Cover happy path, error cases, and edge cases
- Keep tests fast — slow tests don't get run

## Test Patterns
- **Unit tests**: Isolated function/method testing with mocked dependencies
- **Integration tests**: Test component interactions (API → service → DB)
- **Smoke tests**: Quick sanity checks that core paths work
- **Regression tests**: Reproduce a bug, verify the fix, keep the test
