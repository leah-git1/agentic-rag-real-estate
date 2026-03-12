# Security & Authentication

## Authentication Mechanism

### Current Implementation
The system uses a **custom header-based authentication** approach:

1. User logs in via `POST /api/users/login`
2. Server validates credentials
3. Response includes `UserProfileDTO` with `IsAdmin` flag
4. Client stores user data and includes `IsAdmin: true` header for admin requests

### Login Flow
```
Client → POST /api/users/login {email, password}
Server → Validates credentials
       → Returns UserProfileDTO {userId, fullName, email, isAdmin}
Client → Stores user data (localStorage/sessionStorage)
       → Includes IsAdmin header in subsequent requests
```

## Authorization

### Admin Authorization Middleware
File: `WebApiShop/Middleware/AdminAuthorizationMiddleware.cs`

**Protected Routes**: All `/api/admin/*` endpoints except `POST /api/admin/inquiry`

**Mechanism**:
```csharp
if (context.Request.Path.StartsWithSegments("/api/admin"))
{
    var isAdminHeader = context.Request.Headers["IsAdmin"].FirstOrDefault();
    if (isAdminHeader != "true")
    {
        return 403 Forbidden;
    }
}
```

### Admin-Only Endpoints
- `GET /api/admin/statistics`
- `GET /api/admin/inquiries`
- `PUT /api/admin/inquiry/{id}/status`
- `POST /api/category` (Create)
- `PUT /api/category/{id}` (Update)
- `DELETE /api/category/{id}` (Delete)
- `GET /api/order` (All orders)
- `PUT /api/order/{orderId}/status`

## Password Security

### Password Hashing
**Library**: BCrypt (via `CheckPassword` entity/service)

**Implementation**:
```csharp
// Registration
string hashedPassword = BCrypt.Net.BCrypt.HashPassword(plainPassword);

// Login
bool isValid = BCrypt.Net.BCrypt.Verify(plainPassword, hashedPassword);
```

### Password Strength Validation
**Library**: zxcvbn-core (7.0.92)

**Endpoint**: `POST /api/password/check`

**Strength Levels**:
- 0: Too weak
- 1: Weak
- 2: Fair
- 3: Good
- 4: Strong

**Service**: `PasswordService.cs`

## Security Best Practices Implemented

### 1. SQL Injection Prevention
- **EF Core Parameterized Queries**: All database queries use EF Core LINQ, which automatically parameterizes inputs
- **No raw SQL**: Avoids `FromSqlRaw` with user input

### 2. Over-Posting Prevention
- **DTOs**: Separate DTOs for Create/Update operations
- **Explicit Mapping**: Only specified fields are mapped from requests

### 3. Error Handling
- **Global Middleware**: `ErrorHandlingMiddleware` catches all exceptions
- **Generic Error Messages**: Production errors don't expose stack traces to clients
- **Detailed Logging**: Full error details logged server-side

### 4. CORS Configuration
- **Restricted Origins**: Only `http://localhost:4200` allowed (configurable)
- **Explicit Headers**: Only necessary headers exposed

### 5. HTTPS Enforcement
```csharp
app.UseHttpsRedirection();
```

### 6. Input Validation
- **Model Validation**: DTOs use data annotations
- **Business Logic Validation**: Services validate business rules

## Security Vulnerabilities & Mitigations

### ⚠️ Current Limitations

#### 1. No JWT/Token-Based Authentication
**Issue**: Header-based auth is easily spoofed
**Risk**: High
**Mitigation**: Implement JWT tokens
```csharp
// Recommended: JWT implementation
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options => { /* config */ });
```

#### 2. Passwords in Configuration
**Issue**: `appsettings.json` contains SMTP password
**Risk**: Medium
**Mitigation**: Use Azure Key Vault, AWS Secrets Manager, or User Secrets
```bash
dotnet user-secrets set "EmailSettings:SenderPassword" "your-password"
```

#### 3. No Rate Limiting
**Issue**: API vulnerable to brute force attacks
**Risk**: Medium
**Mitigation**: Implement rate limiting
```csharp
builder.Services.AddRateLimiter(/* config */);
```

#### 4. No CSRF Protection
**Issue**: Cross-site request forgery possible
**Risk**: Medium (mitigated by CORS)
**Mitigation**: Implement anti-forgery tokens for state-changing operations

#### 5. Exposed Connection String
**Issue**: Connection string in `appsettings.json`
**Risk**: Low (if file secured)
**Mitigation**: Use environment variables or secure vaults

## Recommended Security Enhancements

### 1. Implement JWT Authentication
```csharp
// Startup
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidateAudience = true,
            ValidateLifetime = true,
            ValidateIssuerSigningKey = true,
            ValidIssuer = builder.Configuration["Jwt:Issuer"],
            ValidAudience = builder.Configuration["Jwt:Audience"],
            IssuerSigningKey = new SymmetricSecurityKey(
                Encoding.UTF8.GetBytes(builder.Configuration["Jwt:Key"]))
        };
    });

// Controller
[Authorize(Roles = "Admin")]
public class AdminController : ControllerBase { }
```

### 2. Add Rate Limiting
```csharp
builder.Services.AddRateLimiter(options =>
{
    options.AddFixedWindowLimiter("fixed", opt =>
    {
        opt.Window = TimeSpan.FromMinutes(1);
        opt.PermitLimit = 100;
    });
});
```

### 3. Use User Secrets (Development)
```bash
cd WebApiShop
dotnet user-secrets init
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "your-connection-string"
dotnet user-secrets set "EmailSettings:SenderPassword" "your-password"
```

### 4. Environment Variables (Production)
```bash
# Linux/Docker
export ConnectionStrings__DefaultConnection="..."
export EmailSettings__SenderPassword="..."

# Windows
setx ConnectionStrings__DefaultConnection "..."
```

### 5. Add HTTPS Strict Transport Security
```csharp
app.UseHsts();
app.UseHttpsRedirection();
```

### 6. Implement Content Security Policy
```csharp
app.Use(async (context, next) =>
{
    context.Response.Headers.Add("Content-Security-Policy", 
        "default-src 'self'");
    await next();
});
```

### 7. Add Request Validation
```csharp
// In DTOs
public class UserRegisterDTO
{
    [Required]
    [EmailAddress]
    public string Email { get; set; }
    
    [Required]
    [MinLength(8)]
    public string Password { get; set; }
}
```

## Data Protection

### Sensitive Data
- **Passwords**: Hashed with BCrypt (never stored plain)
- **Email Credentials**: Should be in secure vault
- **Connection Strings**: Should use environment variables

### Personal Data (GDPR Compliance)
**Stored Data**:
- User: FullName, Email, Phone, Address
- Inquiries: Name, Email, Phone, Message

**Recommendations**:
- Implement data export endpoint
- Implement data deletion endpoint
- Add consent tracking
- Implement data retention policies

## Logging Security

### What's Logged
- Request paths and methods
- User actions (login, registration, orders)
- Errors and exceptions

### What's NOT Logged
- Passwords
- Full request bodies (only on errors)
- Sensitive headers

### Log File Security
- **Location**: `WebApiShop/logFile.log`
- **Permissions**: Restrict read access
- **Rotation**: Implement log rotation to prevent disk fill

## API Security Checklist

- [x] HTTPS enforcement
- [x] CORS configuration
- [x] Password hashing
- [x] SQL injection prevention (EF Core)
- [x] Global error handling
- [x] Input validation (DTOs)
- [ ] JWT authentication
- [ ] Rate limiting
- [ ] CSRF protection
- [ ] Security headers (CSP, HSTS)
- [ ] Secrets management
- [ ] API versioning
- [ ] Request size limits
- [ ] File upload validation

## Incident Response

### Security Breach Procedure
1. Identify affected systems
2. Isolate compromised components
3. Review logs (`logFile.log`)
4. Reset credentials
5. Notify affected users
6. Patch vulnerabilities
7. Document incident

### Monitoring
- Review `logFile.log` regularly
- Monitor failed login attempts
- Track unusual API usage patterns
- Set up alerts for error spikes

## Compliance Considerations

### GDPR
- User consent for data collection
- Right to access data
- Right to deletion
- Data breach notification

### PCI DSS
- Not applicable (no payment card data stored)
- If adding payments, use third-party processors (Stripe, PayPal)

## Security Testing
See [TESTING.md](TESTING.md) for security testing procedures.
