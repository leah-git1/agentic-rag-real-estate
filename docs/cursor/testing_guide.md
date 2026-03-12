# Testing Guide

How to run and extend tests for the Real Estate Backend API.

---

## Test Stack

| Component | Version | Purpose |
|-----------|---------|---------|
| xUnit | 2.5.3 | Test framework |
| Moq | 4.20.72 | Mocking |
| Moq.EntityFrameworkCore | 8.0.1.7 | EF Core mock helpers |
| Microsoft.EntityFrameworkCore.InMemory | 8.0.24 | In-memory database |
| Coverlet | 6.0.0 | Code coverage |

---

## Project Structure

```
TestProject/
├── TestProject.csproj
├── DatabaseFixture.cs        # In-memory DB fixture for integration tests
├── *UnitTest.cs              # Unit tests (mocked dependencies)
└── *IntegrationTest.cs       # Integration tests (real repositories, in-memory DB)
```

**Note:** `TestProject` may not be in `WebApiShop.sln`. Run tests directly against `TestProject/TestProject.csproj`.

---

## Running Tests

```powershell
# From solution root
dotnet test TestProject/TestProject.csproj

# With verbose output
dotnet test TestProject/TestProject.csproj -v normal

# With coverage
dotnet test TestProject/TestProject.csproj --collect:"XPlat Code Coverage"
```

---

## Database Fixture

`DatabaseFixture` provides an isolated in-memory database per test class:

```csharp
public class DatabaseFixture : IDisposable
{
    public ShopContext Context { get; private set; }

    public DatabaseFixture()
    {
        var options = new DbContextOptionsBuilder<ShopContext>()
            .UseInMemoryDatabase(databaseName: Guid.NewGuid().ToString())
            .Options;
        Context = new ShopContext(options);
    }

    public void Dispose() => Context.Dispose();
}
```

- **Database:** In-memory (not SQL Server) for speed and isolation.
- **Scope:** One `Guid` per instance; each fixture gets a fresh DB.
- **Usage:** Inject via `IClassFixture<DatabaseFixture>` in integration tests.

---

## Unit Test Pattern

Unit tests mock repositories and services:

```csharp
[Fact]
public async Task GetUserById_ReturnsUser_WhenExists()
{
    var mockRepo = new Mock<IUsersRepository>();
    mockRepo.Setup(r => r.GetUserById(1))
        .ReturnsAsync(new User { UserId = 1, FullName = "Test" });

    var service = new UsersServices(mockRepo.Object, ...);
    var result = await service.GetUserById(1);

    Assert.NotNull(result);
    Assert.Equal("Test", result.FullName);
}
```

**Typical mocks:** `IUsersRepository`, `IPasswordService`, `IProductRepository`, `IMapper`, `IOrderRepository`, `ICategoryRepository`.

---

## Integration Test Pattern

Integration tests use real repositories with in-memory DB:

```csharp
public class OrderIntegrationTest : IClassFixture<DatabaseFixture>
{
    private readonly DatabaseFixture _fixture;

    public OrderIntegrationTest(DatabaseFixture fixture) => _fixture = fixture;

    [Fact]
    public async Task AddOrder_StoresOrder_InDatabase()
    {
        // Seed data, create repository with _fixture.Context
        // Call AddOrder, assert DB state
    }
}
```

---

## Existing Tests

| File | Type | Focus |
|------|------|-------|
| UserUnitTest | Unit | GetUserById, RegisterUser, LoginUser, GetAllUsers, DeleteUser; weak password rejection |
| OrdersUnitTest | Unit | GetOrderById, AddOrder, sum calculations |
| CategoriesUnitTest | Unit | GetAllCategories |
| ProductUnitTest | Unit | Product service logic |
| UserIntegrationTest | Integration | User flows with in-memory DB |
| OrderIntegrationTest | Integration | Order add, get, sum |
| CategoriesIntegrationTest | Integration | Category repository |
| ProductIntegrationTest | Integration | Product repository |

---

## Adding New Tests

### Unit Test

1. Create `TestProject/MyServiceUnitTest.cs`.
2. Reference `Services` project.
3. Mock `I*Repository`, `IMapper`, etc.
4. Instantiate service with mocks.
5. Assert behavior.

### Integration Test

1. Create `TestProject/MyIntegrationTest.cs`.
2. Implement `IClassFixture<DatabaseFixture>`.
3. Seed `_fixture.Context` with required entities.
4. Create repository: `new MyRepository(_fixture.Context)`.
5. Call methods, assert DB state via `_fixture.Context`.

### Controller Test (if needed)

Use `WebApplicationFactory` for full pipeline tests:

```csharp
var client = _factory.CreateClient();
var response = await client.GetAsync("/api/category");
response.EnsureSuccessStatusCode();
```

---

## Limitations

- **No WebApplicationFactory** in current setup; controller tests would need to add it.
- **In-memory vs SQL Server:** Some SQL Server–specific behavior may differ.
- **ShopContext constructor:** Must accept `DbContextOptions<ShopContext>` for InMemory (verify `ShopContext` supports it).

---

*Last updated: March 2026*
