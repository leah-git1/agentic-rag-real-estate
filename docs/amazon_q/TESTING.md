# Testing Guide

## Test Project Overview
**Location**: `TestProject/`  
**Framework**: xUnit 2.5.3  
**Mocking**: Moq 4.20.72  
**In-Memory DB**: Microsoft.EntityFrameworkCore.InMemory 8.0.24

## Test Structure

### Test Files
```
TestProject/
├── CategoriesUnitTest.cs          # Category service unit tests
├── CategoriesIntegrationTest.cs   # Category integration tests
├── ProductUnitTest.cs             # Product service unit tests
├── ProductIntegrationTest.cs      # Product integration tests
├── OrdersUnitTest.cs              # Order service unit tests
├── OrderIntegrationTest.cs        # Order integration tests
├── UserUnitTest.cs                # User service unit tests
├── UserIntegrationTest.cs         # User integration tests
└── DatabaseFixture.cs             # Shared test database setup
```

## Running Tests

### Command Line
```bash
# Run all tests
dotnet test

# Run specific test file
dotnet test --filter "FullyQualifiedName~CategoriesUnitTest"

# Run with detailed output
dotnet test --logger "console;verbosity=detailed"

# Run with coverage
dotnet test /p:CollectCoverage=true
```

### Visual Studio
1. Open Test Explorer (Test → Test Explorer)
2. Click "Run All" or select specific tests
3. View results in Test Explorer window

## Unit Tests

### Purpose
Test individual service methods in isolation using mocked dependencies.

### Example: Product Service Unit Test
```csharp
[Fact]
public async Task GetProductById_ReturnsProduct_WhenProductExists()
{
    // Arrange
    var mockRepo = new Mock<IProductRepository>();
    var mockMapper = new Mock<IMapper>();
    
    var product = new Product { ProductId = 1, Title = "Test" };
    var productDto = new ProductDetailsDTO { ProductId = 1, Title = "Test" };
    
    mockRepo.Setup(r => r.GetProductById(1)).ReturnsAsync(product);
    mockMapper.Setup(m => m.Map<ProductDetailsDTO>(product)).Returns(productDto);
    
    var service = new ProductService(mockRepo.Object, mockMapper.Object);
    
    // Act
    var result = await service.GetProductById(1);
    
    // Assert
    Assert.NotNull(result);
    Assert.Equal(1, result.ProductId);
    Assert.Equal("Test", result.Title);
}
```

### Unit Test Patterns

#### 1. Arrange-Act-Assert (AAA)
```csharp
// Arrange: Set up test data and mocks
var mockRepo = new Mock<IRepository>();
mockRepo.Setup(r => r.GetById(1)).ReturnsAsync(entity);

// Act: Execute the method under test
var result = await service.GetById(1);

// Assert: Verify the outcome
Assert.NotNull(result);
```

#### 2. Mocking Dependencies
```csharp
var mockRepo = new Mock<IProductRepository>();
var mockMapper = new Mock<IMapper>();
var mockLogger = new Mock<ILogger<ProductService>>();

var service = new ProductService(
    mockRepo.Object, 
    mockMapper.Object, 
    mockLogger.Object
);
```

#### 3. Verifying Method Calls
```csharp
mockRepo.Verify(r => r.AddProduct(It.IsAny<Product>()), Times.Once);
```

## Integration Tests

### Purpose
Test complete workflows with real database (in-memory) and actual dependencies.

### Database Fixture
```csharp
public class DatabaseFixture : IDisposable
{
    public ShopContext Context { get; private set; }
    
    public DatabaseFixture()
    {
        var options = new DbContextOptionsBuilder<ShopContext>()
            .UseInMemoryDatabase(databaseName: "TestDatabase")
            .Options;
            
        Context = new ShopContext(options);
        SeedData();
    }
    
    private void SeedData()
    {
        // Add test data
        Context.Categories.Add(new Category { CategoryId = 1, CategoryName = "Test" });
        Context.SaveChanges();
    }
    
    public void Dispose()
    {
        Context.Dispose();
    }
}
```

### Example: Integration Test
```csharp
public class ProductIntegrationTest : IClassFixture<DatabaseFixture>
{
    private readonly ShopContext _context;
    
    public ProductIntegrationTest(DatabaseFixture fixture)
    {
        _context = fixture.Context;
    }
    
    [Fact]
    public async Task AddProduct_SavesProductToDatabase()
    {
        // Arrange
        var repo = new ProductRepository(_context);
        var product = new Product { Title = "New Product", Price = 1000 };
        
        // Act
        var result = await repo.AddProduct(product);
        
        // Assert
        Assert.NotNull(result);
        Assert.True(result.ProductId > 0);
        
        var saved = await _context.Products.FindAsync(result.ProductId);
        Assert.NotNull(saved);
        Assert.Equal("New Product", saved.Title);
    }
}
```

## Test Categories

### 1. User Tests
**Unit Tests**:
- User registration validation
- Login credential verification
- Password hashing
- User update logic

**Integration Tests**:
- Complete registration flow
- Login with database lookup
- User CRUD operations

### 2. Product Tests
**Unit Tests**:
- Product filtering logic
- Search algorithm
- Availability calculation
- Price validation

**Integration Tests**:
- Product creation with images
- Product search with database
- Availability checking with orders

### 3. Order Tests
**Unit Tests**:
- Order total calculation
- Date validation logic
- Status transitions

**Integration Tests**:
- Complete order creation
- Date conflict detection
- Order history retrieval

### 4. Category Tests
**Unit Tests**:
- Category validation
- Mapping logic

**Integration Tests**:
- Category CRUD operations
- Product-category relationships

## Test Data Management

### In-Memory Database
```csharp
var options = new DbContextOptionsBuilder<ShopContext>()
    .UseInMemoryDatabase(databaseName: Guid.NewGuid().ToString())
    .Options;
```

**Benefits**:
- Fast execution
- No external dependencies
- Isolated tests

**Limitations**:
- Doesn't test SQL-specific features
- No constraint validation

### Test Data Builders
```csharp
public class ProductBuilder
{
    private Product _product = new Product();
    
    public ProductBuilder WithTitle(string title)
    {
        _product.Title = title;
        return this;
    }
    
    public ProductBuilder WithPrice(decimal price)
    {
        _product.Price = price;
        return this;
    }
    
    public Product Build() => _product;
}

// Usage
var product = new ProductBuilder()
    .WithTitle("Test Villa")
    .WithPrice(5000)
    .Build();
```

## Mocking Strategies

### 1. Repository Mocking
```csharp
var mockRepo = new Mock<IProductRepository>();
mockRepo.Setup(r => r.GetProducts()).ReturnsAsync(productList);
mockRepo.Setup(r => r.GetProductById(It.IsAny<int>())).ReturnsAsync(product);
```

### 2. AutoMapper Mocking
```csharp
var mockMapper = new Mock<IMapper>();
mockMapper.Setup(m => m.Map<ProductDTO>(It.IsAny<Product>()))
          .Returns((Product src) => new ProductDTO { ProductId = src.ProductId });
```

### 3. Logger Mocking
```csharp
var mockLogger = new Mock<ILogger<ProductService>>();
// No setup needed unless verifying log calls
```

## Test Coverage Goals

### Minimum Coverage
- **Services**: 80%+
- **Repositories**: 70%+
- **Controllers**: 60%+

### Critical Paths (100% Coverage)
- Authentication/Authorization
- Order creation and validation
- Payment calculations
- Date conflict detection

## Testing Best Practices

### 1. Test Naming Convention
```csharp
[Fact]
public async Task MethodName_ExpectedBehavior_Condition()
{
    // Example:
    // GetProductById_ReturnsNull_WhenProductDoesNotExist
}
```

### 2. One Assert Per Test (Preferred)
```csharp
[Fact]
public async Task AddProduct_ReturnsProduct()
{
    var result = await service.AddProduct(dto);
    Assert.NotNull(result);
}

[Fact]
public async Task AddProduct_AssignsId()
{
    var result = await service.AddProduct(dto);
    Assert.True(result.ProductId > 0);
}
```

### 3. Use Theory for Multiple Inputs
```csharp
[Theory]
[InlineData(1, "Apartment")]
[InlineData(2, "Villa")]
[InlineData(3, "Studio")]
public async Task GetCategoryById_ReturnsCorrectCategory(int id, string name)
{
    var result = await service.GetCategoryById(id);
    Assert.Equal(name, result.CategoryName);
}
```

### 4. Isolate Tests
- Each test should be independent
- Use separate database instances
- Reset state between tests

### 5. Test Edge Cases
```csharp
[Fact]
public async Task GetProductById_ReturnsNull_WhenIdIsNegative()

[Fact]
public async Task AddOrder_ThrowsException_WhenDatesOverlap()

[Fact]
public async Task SearchProducts_ReturnsEmpty_WhenNoMatches()
```

## Manual Testing

### API Testing with Swagger
1. Run application: `dotnet run`
2. Navigate to `https://localhost:5001/swagger`
3. Test endpoints interactively

### Postman Collection
Create collection with:
- User registration/login
- Product CRUD
- Order creation
- Admin operations

### Test Scenarios

#### Scenario 1: User Registration and Login
1. POST `/api/users` - Register new user
2. POST `/api/users/login` - Login
3. Verify `IsAdmin` flag in response

#### Scenario 2: Property Booking
1. GET `/api/product` - Browse properties
2. GET `/api/product/check-availability` - Check dates
3. POST `/api/order` - Create booking
4. GET `/api/order/user/{userId}` - View order history

#### Scenario 3: Admin Operations
1. Login as admin
2. GET `/api/admin/statistics` - View stats
3. PUT `/api/order/{id}/status` - Update order status
4. POST `/api/category` - Create category

## Performance Testing

### Load Testing Tools
- Apache JMeter
- k6
- Artillery

### Example k6 Script
```javascript
import http from 'k6/http';
import { check } from 'k6';

export let options = {
  vus: 10,
  duration: '30s',
};

export default function() {
  let res = http.get('https://localhost:5001/api/product');
  check(res, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
}
```

## Security Testing

### 1. Authentication Bypass
- Attempt admin endpoints without `IsAdmin` header
- Expected: 403 Forbidden

### 2. SQL Injection
- Send malicious input in search queries
- Expected: Parameterized queries prevent injection

### 3. XSS Prevention
- Submit HTML/JavaScript in text fields
- Expected: Properly encoded in responses

### 4. Password Strength
- Test weak passwords
- Expected: Validation rejects weak passwords

## Continuous Integration

### GitHub Actions Example
```yaml
name: .NET Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Setup .NET
      uses: actions/setup-dotnet@v1
      with:
        dotnet-version: 8.0.x
    - name: Restore dependencies
      run: dotnet restore
    - name: Build
      run: dotnet build --no-restore
    - name: Test
      run: dotnet test --no-build --verbosity normal
```

## Troubleshooting Tests

### Tests Fail Intermittently
- Check for shared state between tests
- Use unique database names for each test
- Ensure proper cleanup in Dispose methods

### In-Memory Database Issues
- Verify EF Core InMemory package is installed
- Check database name uniqueness
- Ensure proper DbContext disposal

### Mocking Issues
- Verify mock setup matches actual method signature
- Use `It.IsAny<T>()` for flexible matching
- Check return types match expected types
