# architecture.md

# System Architecture

The backend uses a **Layered Architecture** pattern.

## Architectural Layers


Client Application
│
▼
API Controllers
│
▼
Service Layer
│
▼
Repository Layer
│
▼
Database


## Request Lifecycle

1. Client sends HTTP request.
2. Controller receives the request.
3. Controller calls a Service.
4. Service executes business logic.
5. Service calls a Repository.
6. Repository interacts with the database.
7. Data is returned through the layers.
8. Controller returns a response DTO.

## Dependency Direction

Dependencies flow **downward only**:


Controllers → Services → Repositories → Database


Lower layers must never depend on higher layers.

## Key Architecture Benefits

### Separation of Concerns

Each layer has a clearly defined responsibility.

### Maintainability

Code is easier to maintain and update.

### Testability

Business logic can be tested without controllers or database.

### Scalability

New features can be added with minimal disruption.

### Flexibility

Database implementation could be swapped with minimal changes to business logic.