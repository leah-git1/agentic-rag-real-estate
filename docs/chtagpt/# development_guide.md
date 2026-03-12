# development_guide.md

# Development Guide

This document explains how to extend and maintain the backend.

## Adding a New Feature

Typical workflow:

1. Define the entity model (if needed)
2. Create DTO classes
3. Create repository interface
4. Implement repository
5. Create service interface
6. Implement business logic
7. Add controller endpoints
8. Register dependencies in DI container
9. Write tests

## DTO Naming Conventions

Create DTO


EntityCreateDTO


Update DTO


EntityUpdateDTO


Response DTO


EntityDTO


## Dependency Injection

Services and repositories should be registered in `Program.cs`.

Example:


builder.Services.AddScoped<ICategoryService, CategoryService>();
builder.Services.AddScoped<ICategoryRepository, CategoryRepository>();


## Best Practices

- Keep controllers thin
- Move logic to services
- Use repositories for database queries
- Use DTOs for API contracts
- Write tests for service logic