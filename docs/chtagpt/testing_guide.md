# testing_guide.md

# Testing Guide

Automated tests are located in the **TestProject** directory.

## Types of Tests

### Unit Tests

Unit tests focus on:

- Service logic
- Validation
- Business rules

Repositories are typically mocked.

### Integration Tests

Integration tests validate:

- Controller behavior
- Request/response handling
- API routing
- Database interaction

## Running Tests

Execute:


dotnet test


## Testing Best Practices

- Test business logic in isolation
- Mock repositories when testing services
- Use integration tests for API endpoints
- Ensure tests are deterministic
- Avoid dependencies on external systems