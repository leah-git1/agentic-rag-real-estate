# Architecture & Design

## Architectural Pattern
The system follows a **Layered Architecture** with clear separation of concerns:

```
┌─────────────────────────────────────┐
│     Presentation Layer              │
│  (Controllers + Middleware)         │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│     Business Logic Layer            │
│         (Services)                  │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│     Data Access Layer               │
│       (Repositories)                │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│     Data Layer                      │
│  (Entities + DbContext)             │
└─────────────────────────────────────┘
```

## Layer Responsibilities

### 1. Presentation Layer (WebApiShop)
**Controllers**: Handle HTTP requests/responses
- `UsersController` - User authentication and management
- `ProductController` - Property listings and management
- `OrderController` - Booking/reservation management
- `CategoryController` - Property categories
- `ProductImageController` - Property image management
- `PropertyInquiryController` - Property-specific inquiries
- `AdminController` - Admin operations and general inquiries
- `RatingController` - Analytics and tracking
- `PasswordController` - Password validation

**Middleware**:
- `ErrorHandlingMiddleware` - Global exception handling
- `AdminAuthorizationMiddleware` - Admin route protection
- `RatingMiddleware` - Request tracking and analytics

### 2. Business Logic Layer (Services)
Implements business rules and orchestrates operations:
- `UsersServices` - User registration, login, profile management
- `ProductService` - Product CRUD, search, availability checking
- `OrderService` - Order creation, status management, date validation
- `CategoryService` - Category management
- `ProductImageService` - Image upload and management
- `PropertyInquiryService` - Property inquiry handling
- `AdminService` - Admin statistics and inquiry management
- `EmailService` - Email notifications
- `PasswordService` - Password strength validation
- `RatingService` - Request analytics

**AutoMapping**: Handles DTO ↔ Entity transformations

### 3. Data Access Layer (Repository)
Abstracts database operations:
- Interface-based repository pattern
- Each entity has dedicated repository (IRepository/Repository)
- `ShopContext` - EF Core DbContext

### 4. Data Layer (Entities)
Domain models representing database tables:
- `User` - System users (customers and admins)
- `Product` - Real estate properties
- `Order` - Property bookings/purchases
- `OrderItem` - Individual items in an order (with date ranges)
- `Category` - Property categories
- `ProductImage` - Additional property images
- `PropertyInquiry` - Property-specific inquiries
- `AdminInquiry` - General admin inquiries
- `Rating` - Request tracking data

### 5. Data Transfer Layer (DTOs)
Separate DTOs for different operations:
- Create DTOs (e.g., `ProductCreateDTO`)
- Update DTOs (e.g., `ProductUpdateDTO`)
- View DTOs (e.g., `ProductSummaryDTO`, `ProductDetailsDTO`)
- Response DTOs (e.g., `PageResponseDTO<T>`)

## Design Patterns

### 1. Repository Pattern
- Abstracts data access logic
- Enables unit testing with mocks
- Example: `IProductRepository` → `ProductRepository`

### 2. Dependency Injection
All services and repositories registered in `Program.cs`:
```csharp
builder.Services.AddScoped<IProductService, ProductService>();
builder.Services.AddScoped<IProductRepository, ProductRepository>();
```

### 3. DTO Pattern
Separates internal domain models from API contracts:
- Prevents over-posting attacks
- Allows different views of same entity
- Simplifies versioning

### 4. Middleware Pipeline
Custom middleware for cross-cutting concerns:
```
Request → ErrorHandling → AdminAuth → Rating → Controllers
```

### 5. Service Layer Pattern
Business logic isolated from controllers and data access

## Data Flow Example: Creating an Order

```
1. Client → POST /api/order
2. OrderController.AddOrder(OrderCreateDTO)
3. → OrderService.AddOrder()
   - Validates product availability
   - Checks date conflicts
   - Calculates total amount
4. → OrderRepository.AddOrder()
   - Saves to database
5. ← Returns OrderDTO
6. ← HTTP 201 Created
```

## Key Design Decisions

### 1. Layered Architecture
**Why**: Clear separation of concerns, testability, maintainability

### 2. Interface-Based Repositories
**Why**: Enables mocking for unit tests, loose coupling

### 3. AutoMapper
**Why**: Reduces boilerplate mapping code, consistent transformations

### 4. Custom Middleware
**Why**: Centralized error handling, authentication, and logging

### 5. DTO Separation
**Why**: Security (prevent over-posting), flexibility, API contract stability

### 6. Async/Await Throughout
**Why**: Improved scalability and performance for I/O operations

## Database Design Principles

### 1. Normalization
Tables are normalized to 3NF to reduce redundancy

### 2. Foreign Key Relationships
- User → Products (Owner relationship)
- User → Orders
- Order → OrderItems → Products
- Product → Category
- Product → ProductImages

### 3. Soft Deletes
Some entities use status flags rather than hard deletes (e.g., `IsAvailable`)

### 4. Audit Fields
Timestamps for tracking: `CreatedDate`, `OrderDate`, `CreatedAt`

## Scalability Considerations

### Current Architecture
- Stateless API (horizontal scaling ready)
- Database connection pooling
- Async operations for I/O

### Future Enhancements
- Caching layer (Redis)
- Message queue for emails (RabbitMQ/Azure Service Bus)
- CDN for static images
- Read replicas for database
- API Gateway for microservices migration

## Security Architecture
See [SECURITY.md](SECURITY.md) for detailed security design.
