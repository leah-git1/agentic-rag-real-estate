# Contributing Guide

How to add new features and extend the Real Estate Backend API.

---

## Adding a New Feature: Step-by-Step

Follow this checklist when implementing a new capability (e.g., new entity, endpoint, or business rule).

---

### 1. Entity (if new domain object)

1. Create `Entities/MyEntity.cs` with properties.
2. Add `DbSet<MyEntity>` to `Repository/ShopContext.cs`.
3. Configure in `OnModelCreating` (keys, FKs, constraints).
4. Update `WebApiShop/SCRIPT.txt` or create EF migration for schema changes.

---

### 2. DTOs

1. Create request/response DTOs in `DTOs/`:
   - `MyEntityCreateDTO`, `MyEntityUpdateDTO` (for write)
   - `MyEntityDTO` or `MyEntitySummaryDTO` (for read)
2. Add AutoMapper profiles in `Services/AutoMapping.cs`:
   ```csharp
   CreateMap<MyEntity, MyEntityDTO>();
   CreateMap<MyEntityCreateDTO, MyEntity>();
   ```

---

### 3. Repository

1. Create `Repository/IMyEntityRepository.cs` with method signatures.
2. Create `Repository/MyEntityRepository.cs` implementing the interface.
3. Use `ShopContext` for EF Core queries.
4. Register in `Program.cs`:
   ```csharp
   builder.Services.AddScoped<IMyEntityRepository, MyEntityRepository>();
   ```

---

### 4. Service

1. Create `Services/IMyEntityService.cs` with method signatures.
2. Create `Services/MyEntityService.cs` implementing the interface.
3. Inject `IMyEntityRepository`, `IMapper`, and other dependencies.
4. Implement business logic; map entities ↔ DTOs via AutoMapper.
5. Register in `Program.cs`:
   ```csharp
   builder.Services.AddScoped<IMyEntityService, MyEntityService>();
   ```

---

### 5. Controller

1. Create `WebApiShop/Controllers/MyEntityController.cs`.
2. Add `[Route("api/[controller]")]` and `[ApiController]`.
3. Inject `IMyEntityService`, `ILogger<MyEntityController>`.
4. Add actions with `[HttpGet]`, `[HttpPost]`, etc.
5. Return `ActionResult<T>`, use `CreatedAtAction` for POST, `NotFound()` for missing resources.

---

### 6. Middleware (if needed)

1. Create `WebApiShop/Middleware/MyMiddleware.cs`.
2. Implement `Invoke`/`InvokeAsync` with `RequestDelegate _next`.
3. Add extension method (e.g., `UseMyMiddleware`).
4. Register in `Program.cs` in the correct order (see [Architecture](architecture_and_flow.md)).

---

### 7. Tests

1. **Unit tests:** `TestProject/MyEntityUnitTest.cs` – mock repository, test service logic.
2. **Integration tests:** `TestProject/MyEntityIntegrationTest.cs` – use `DatabaseFixture`, test repository with in-memory DB.
3. Run: `dotnet test TestProject/TestProject.csproj`

---

## Naming Conventions

| Layer | Convention | Example |
|-------|------------|---------|
| Entity | Singular noun | `Product`, `OrderItem` |
| DTO | Suffix `DTO`, `CreateDTO`, `UpdateDTO` | `ProductCreateDTO` |
| Repository interface | `I{Entity}Repository` | `IProductRepository` |
| Repository class | `{Entity}Repository` | `ProductRepository` |
| Service interface | `I{Entity}Service` or `I{Entity}Services` | `IProductService` |
| Service class | `{Entity}Service` | `ProductService` |
| Controller | `{Entity}Controller` | `ProductController` |
| Route | `api/[controller]` (lowercase) | `api/product` |

---

## Code Style

- **Async:** Use `async Task` / `async Task<T>` for I/O operations.
- **Logging:** Use `ILogger` with structured logging: `_logger.LogInformation("User {Id} created", id)`.
- **Exceptions:** Let `ErrorHandlingMiddleware` catch; use specific messages for `BadRequest`, `Conflict`.
- **Null checks:** Return `NotFound()` when entity not found; avoid returning null from controllers when possible.

---

## Project References

```
WebApiShop → Services
Services → Repository, DTOs
Repository → Entities, DTOs
DTOs → (standalone or minimal)
Entities → (standalone)
TestProject → DTOs, Entities, Repository, Services
```

Do not add circular references. DTOs and Entities should have no dependencies on Services or Repository.

---

## Common Pitfalls

1. **Forgot to register service/repository** in `Program.cs` → `InvalidOperationException` at runtime.
2. **Wrong middleware order** → Admin check or error handling may not run as expected.
3. **Missing AutoMapper profile** → Mapping exception when service returns DTO.
4. **SQL Server–specific query in repository** → May fail with InMemory in tests; use generic LINQ where possible.
5. **Hardcoded connection string** → Use `appsettings.json` and environment-specific overrides.

---

## Checklist Before PR

- [ ] All new code has corresponding tests (unit and/or integration).
- [ ] No secrets or credentials in code.
- [ ] Logging added for important operations.
- [ ] API documented (Swagger or this `api_reference.md`).
- [ ] `dotnet build` succeeds.
- [ ] `dotnet test` passes.

---

*Last updated: March 2026*
