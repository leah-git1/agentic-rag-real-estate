# project_structure.md

# Project Structure

## Solution Layout


Real-Estate-Backend
│
├── WebApiShop
│ ├── Controllers
│ ├── Program.cs
│ ├── appsettings.json
│
├── Services
│ ├── Interfaces
│ ├── Implementations
│
├── Repository
│ ├── Interfaces
│ ├── Implementations
│
├── Entities
│ ├── Domain models
│
├── DTOs
│ ├── Request DTOs
│ ├── Response DTOs
│
├── TestProject
│ ├── Unit tests
│
└── docs


## Layer Responsibilities

### API Layer (WebApiShop)

Responsible for:

- Handling HTTP requests
- Routing
- Returning HTTP responses
- Model binding
- API validation
- Swagger integration

### Service Layer

Responsible for:

- Business logic
- Data validation
- System rules
- Orchestrating repository calls

Services isolate the business rules from controllers.

### Repository Layer

Responsible for:

- Database communication
- CRUD operations
- Entity Framework interaction
- Query optimization

Repositories prevent database logic from leaking into services.

### Entities Layer

Contains domain models representing database tables.

Entities typically include:

- Primary keys
- Relationships
- Core domain fields

### DTO Layer

DTOs (Data Transfer Objects) control how data enters and exits the API.

Benefits:

- Prevents exposing internal entities
- Prevents over-posting attacks
- Creates a stable API contract

### Test Layer

Contains automated tests.

Possible test types:

- Unit tests for services
- Integration tests for controllers