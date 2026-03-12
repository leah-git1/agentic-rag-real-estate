# Architecture and Flow

A comprehensive overview of the Real Estate Backend API architecture, folder structure, and data flow.

---

## 1. High-Level Architecture

The backend follows a **layered architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────┐
│                         HTTP Request                             │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Middleware Pipeline                         │
│  ErrorHandling → AdminAuthorization → Rating → StaticFiles       │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Controllers (WebApiShop)                     │
│  Users, Products, Orders, Categories, Admin, etc.                │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Services (Business Logic)                     │
│  IProductService, IUsersServices, IOrderService, etc.            │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Repository (Data Access)                       │
│  IProductRepository, IUsersRepository, ShopContext               │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Database (SQL Server)                          │
│  RealEstateDB_ - Users, Products, Orders, etc.                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Solution Structure

The solution (`WebApiShop.sln`) contains five projects:

| Project | Purpose |
|---------|---------|
| **WebApiShop** | ASP.NET Core Web API – entry point, controllers, middleware |
| **Entities** | Domain models mapped to database tables |
| **Repository** | EF Core DbContext and data access implementations |
| **Services** | Business logic, AutoMapper profiles |
| **DTOs** | Data Transfer Objects for API contracts |

```
Real-Estate-Backend/
├── WebApiShop/                    # Main API project
│   ├── Controllers/               # API endpoints
│   │   ├── UsersController.cs
│   │   ├── ProductController.cs
│   │   ├── OrderController.cs
│   │   ├── CategoryController.cs
│   │   ├── AdminController.cs
│   │   ├── PasswordController.cs
│   │   ├── ProductImageController.cs
│   │   ├── PropertyInquiryController.cs
│   │   └── RatingController.cs
│   ├── Middleware/
│   │   ├── ErrorHandlingMiddleware.cs
│   │   ├── AdminAuthorizationMiddleware.cs
│   │   └── RatingMiddleware.cs
│   ├── Program.cs                 # DI, pipeline configuration
│   ├── appsettings.json
│   ├── appsettings.Development.json
│   └── nlog.config
├── Entities/                      # Domain models
│   ├── User.cs
│   ├── Product.cs
│   ├── Category.cs
│   ├── Order.cs
│   ├── OrderItem.cs
│   ├── ProductImage.cs
│   ├── Rating.cs
│   ├── PropertyInquiry.cs
│   └── AdminInquiry.cs
├── Repository/                    # Data access
│   ├── ShopContext.cs             # EF Core DbContext
│   ├── *Repository.cs             # Repository implementations
│   └── I*Repository.cs            # Repository interfaces
├── Services/                      # Business logic
│   ├── AutoMapping.cs             # AutoMapper profiles
│   ├── *Service.cs                # Service implementations
│   └── I*Service.cs               # Service interfaces
├── DTOs/                          # Data Transfer Objects
│   ├── UserProfileDTO.cs
│   ├── ProductCreateDTO.cs
│   ├── OrderDTO.cs
│   └── ... (30+ DTOs)
└── TestProject/                   # Unit & integration tests
```

---

## 3. Project Dependencies

```
WebApiShop
    └── Services
            ├── DTOs
            ├── Repository
            │       ├── DTOs
            │       └── Entities
            └── (AutoMapper, MailKit, NLog)
```

---

## 4. Middleware Pipeline

Order of execution (as configured in `Program.cs`):

| Order | Middleware | Purpose |
|-------|------------|---------|
| 1 | `UseErrorHandling` | Catches unhandled exceptions, returns 500 JSON |
| 2 | `AdminAuthorizationMiddleware` | Blocks non-admin access to `/api/admin/*` (except POST `/api/admin/inquiry`) |
| 3 | `UseRating` | Logs every request (Host, Method, Path, Referer, UserAgent) to `Ratings` table |
| 4 | `UseStaticFiles` | Serves files from `wwwroot` |
| 5 | `UseRouting` | Endpoint routing |
| 6 | `UseAuthorization` | ASP.NET Core auth (if configured) |
| 7 | `MapControllers` | Maps controller actions to routes |

**AdminAuthorizationMiddleware** enforces admin access via the `IsAdmin: true` HTTP header. The frontend is expected to send this header for admin endpoints.

---

## 5. Controllers and Routes

All controllers use the convention `[Route("api/[controller]")]`, resulting in routes like:

| Controller | Base Route | Key Endpoints |
|------------|------------|---------------|
| UsersController | `/api/users` | GET, POST (register), POST login, PUT, DELETE |
| ProductController | `/api/product` | GET, GET/{id}, POST, PUT, DELETE, owner/{ownerId}, search, featured |
| OrderController | `/api/order` | GET, POST |
| CategoryController | `/api/category` | GET, POST |
| AdminController | `/api/admin` | users, products, orders, inquiries, statistics, DELETE operations |
| PasswordController | `/api/password` | POST (reset/change) |
| ProductImageController | `/api/productimage` | POST |
| PropertyInquiryController | `/api/propertyinquiry` | GET, POST |
| RatingController | `/api/rating` | (if any; Rating is mainly used by middleware) |

---

## 6. Data Flow: Typical API Request

Example: **GET /api/product/5** (fetch product by ID)

```
1. HTTP Request
   GET https://localhost:7046/api/product/5

2. ErrorHandlingMiddleware
   - Wraps the pipeline in try/catch
   - If exception occurs downstream → returns 500 JSON

3. AdminAuthorizationMiddleware
   - Path /api/product does not start with /api/admin → pass through

4. RatingMiddleware
   - Creates Rating entity (Host, Method, Path, etc.)
   - Calls IRatingService.AddRating(rating)
   - Passes request to next middleware

5. ProductController.GetProductById(5)
   - Injects IProductService
   - Calls _iProductService.GetProductById(5)

6. ProductService.GetProductById
   - Injects IProductRepository, IMapper
   - Calls _iProductRepository.GetProductById(5)
   - Gets Product entity (or null)
   - Maps Product → ProductDetailsDTO via AutoMapper
   - Returns ProductDetailsDTO

7. ProductRepository.GetProductById
   - Uses ShopContext (EF Core DbContext)
   - Queries Products with Includes (Category, Owner, ProductImages)
   - Returns Product entity

8. Controller returns Ok(productDetailsDTO)
   - HTTP 200 with JSON body
```

---

## 7. Dependency Injection

All services and repositories are registered in `Program.cs` as **Scoped**:

```csharp
builder.Services.AddScoped<IPasswordService, PasswordService>();
builder.Services.AddScoped<IUsersServices, UsersServices>();
builder.Services.AddScoped<IUsersRepository, UsersRepository>();
builder.Services.AddScoped<ICategoryRepository, CategoryRepository>();
builder.Services.AddScoped<ICategoriesServies, CategoriesServies>();
builder.Services.AddScoped<IProductRepository, ProductRepository>();
builder.Services.AddScoped<IProductService, ProductService>();
builder.Services.AddScoped<IOrderRepository, OrderRepository>();
builder.Services.AddScoped<IOrderService, OrderService>();
builder.Services.AddScoped<IProductImageService, ProductImageService>();
builder.Services.AddScoped<IProductImageRepository, ProductImageRepository>();
builder.Services.AddScoped<IRatingService, RatingService>();
builder.Services.AddScoped<IRatingRepository, RatingRepository>();
builder.Services.AddScoped<IAdminService, AdminService>();
builder.Services.AddScoped<IPropertyInquiryService, PropertyInquiryService>();
builder.Services.AddScoped<IPropertyInquiryRepository, PropertyInquiryRepository>();
builder.Services.AddScoped<IAdminInquiryRepository, AdminInquiryRepository>();
builder.Services.AddScoped<IEmailService, EmailService>();
```

---

## 8. Entity Model (ShopContext)

| DbSet | Entity | Description |
|-------|--------|-------------|
| Categories | Category | Property types/classifications |
| Products | Product | Real estate listings |
| ProductImages | ProductImage | Additional images per product |
| Users | User | Registered users (owners, customers, admins) |
| Orders | Order | Customer orders |
| OrderItems | OrderItem | Line items in orders |
| PropertyInquiries | PropertyInquiry | Inquiries about specific properties |
| AdminInquiries | AdminInquiry | General admin contact inquiries |
| Ratings | Rating | Request logging (Host, Method, Path, etc.) |

---

## 9. Key Patterns

- **Repository pattern:** Abstracts data access behind interfaces.
- **Service pattern:** Business logic lives in services; controllers stay thin.
- **DTO pattern:** Entities are not exposed directly; DTOs define API contracts.
- **AutoMapper:** Maps between Entities and DTOs in `Services/AutoMapping.cs`.
- **Dependency Injection:** All dependencies injected via constructors.

---

## 10. External Integrations

| Component | Purpose |
|-----------|---------|
| **NLog** | File and email logging |
| **MailKit** | SMTP email (notifications, error alerts) |
| **Swagger/Swashbuckle** | API documentation (enabled in Development) |
| **Entity Framework Core** | ORM for SQL Server |
| **AutoMapper** | Object-to-object mapping |

---

*Last updated: March 2026*
