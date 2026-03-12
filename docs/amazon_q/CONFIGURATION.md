# Configuration Guide

## Configuration Files

### appsettings.json
Main configuration file located at `WebApiShop/appsettings.json`.

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*",
  "ConnectionStrings": {
    "DefaultConnection": "Server=YOUR_SERVER;Database=RealEstateDB_;Trusted_Connection=True;TrustServerCertificate=True;"
  },
  "EmailSettings": {
    "SmtpServer": "smtp.gmail.com",
    "SmtpPort": "587",
    "SenderEmail": "your-email@gmail.com",
    "SenderPassword": "your-app-password",
    "RecipientEmail": "recipient@gmail.com"
  }
}
```

### appsettings.Development.json
Development-specific overrides (not tracked in git).

## Database Configuration

### Connection String Format
```
Server=SERVER_NAME;Database=DATABASE_NAME;Trusted_Connection=True;TrustServerCertificate=True;
```

**Parameters**:
- `Server`: SQL Server instance (e.g., `localhost`, `DESKTOP-TB3DT9H`, `(localdb)\MSSQLLocalDB`)
- `Database`: Database name (default: `RealEstateDB_`)
- `Trusted_Connection=True`: Use Windows Authentication
- `TrustServerCertificate=True`: Accept self-signed certificates

**Alternative with SQL Authentication**:
```
Server=SERVER_NAME;Database=DATABASE_NAME;User Id=USERNAME;Password=PASSWORD;TrustServerCertificate=True;
```

### DbContext Configuration
Configured in `Program.cs`:
```csharp
var connectionString = builder.Configuration.GetConnectionString("DefaultConnection");
builder.Services.AddDbContext<ShopContext>(option => option.UseSqlServer(connectionString));
```

## Email Configuration

### SMTP Settings
Located in `appsettings.json` under `EmailSettings`:

| Setting | Description | Example |
|---------|-------------|---------|
| SmtpServer | SMTP server address | smtp.gmail.com |
| SmtpPort | SMTP port | 587 (TLS), 465 (SSL) |
| SenderEmail | From email address | noreply@example.com |
| SenderPassword | Email password/app password | App-specific password |
| RecipientEmail | Default recipient | admin@example.com |

### Gmail Configuration
1. Enable 2-Factor Authentication
2. Generate App Password: Google Account → Security → App Passwords
3. Use App Password in `SenderPassword`

### Other Providers
- **Outlook/Office365**: `smtp.office365.com:587`
- **Yahoo**: `smtp.mail.yahoo.com:587`
- **SendGrid**: `smtp.sendgrid.net:587`

## Logging Configuration

### NLog Configuration
File: `WebApiShop/nlog.config`

```xml
<nlog xmlns="http://www.nlog-project.org/schemas/NLog.xsd"
      xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
      autoReload="true"
      internalLogLevel="Info">
  
  <targets>
    <!-- File logging -->
    <target xsi:type="File" name="mylogfile" 
            fileName="../../../logFile.log"
            layout="${longdate}|${level}|${logger}|${message}|${exception}" />
    
    <!-- Email logging for errors -->
    <target name="email" xsi:type="Mail"
            subject="Error from RealEstate API"
            to="admin@example.com"
            from="noreply@example.com"
            smtpServer="smtp.gmail.com"
            smtpPort="587"
            smtpAuthentication="Basic"
            smtpUserName="your-email@gmail.com"
            smtpPassword="your-app-password" />
  </targets>
  
  <rules>
    <logger name="Microsoft.*" maxlevel="Info" final="true" />
    <logger name="*" minlevel="Info" writeTo="mylogfile" />
    <logger name="*" minlevel="Error" writeTo="email" />
  </rules>
</nlog>
```

**Log Levels**: Trace, Debug, Info, Warn, Error, Fatal

**Log File Location**: `WebApiShop/logFile.log`

### ASP.NET Core Logging
Configured in `appsettings.json`:
```json
"Logging": {
  "LogLevel": {
    "Default": "Information",
    "Microsoft.AspNetCore": "Warning",
    "Microsoft.EntityFrameworkCore": "Warning"
  }
}
```

## CORS Configuration

### Current Setup
Configured in `Program.cs`:
```csharp
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy =>
    {
        policy.WithOrigins("http://localhost:4200")
              .AllowAnyHeader()
              .AllowAnyMethod()
              .WithExposedHeaders("IsAdmin");
    });
});
```

### Multiple Origins
```csharp
policy.WithOrigins(
    "http://localhost:4200",
    "https://yourdomain.com"
)
```

### Allow All Origins (Development Only)
```csharp
policy.AllowAnyOrigin()
      .AllowAnyHeader()
      .AllowAnyMethod();
```

## Dependency Injection

### Service Registration
All services registered in `Program.cs`:

```csharp
// Repositories
builder.Services.AddScoped<IUsersRepository, UsersRepository>();
builder.Services.AddScoped<IProductRepository, ProductRepository>();
builder.Services.AddScoped<IOrderRepository, OrderRepository>();
builder.Services.AddScoped<ICategoryRepository, CategoryRepository>();
builder.Services.AddScoped<IProductImageRepository, ProductImageRepository>();
builder.Services.AddScoped<IRatingRepository, RatingRepository>();
builder.Services.AddScoped<IPropertyInquiryRepository, PropertyInquiryRepository>();
builder.Services.AddScoped<IAdminInquiryRepository, AdminInquiryRepository>();

// Services
builder.Services.AddScoped<IUsersServices, UsersServices>();
builder.Services.AddScoped<IProductService, ProductService>();
builder.Services.AddScoped<IOrderService, OrderService>();
builder.Services.AddScoped<ICategoriesServies, CategoriesServies>();
builder.Services.AddScoped<IProductImageService, ProductImageService>();
builder.Services.AddScoped<IRatingService, RatingService>();
builder.Services.AddScoped<IPropertyInquiryService, PropertyInquiryService>();
builder.Services.AddScoped<IAdminService, AdminService>();
builder.Services.AddScoped<IPasswordService, PasswordService>();
builder.Services.AddScoped<IEmailService, EmailService>();
```

**Lifetime**: `Scoped` (per HTTP request)

## Middleware Pipeline

### Order Matters
Configured in `Program.cs`:
```csharp
app.UseHttpsRedirection();
app.UseCors();
app.UseErrorHandling();              // Custom error handling
app.UseMiddleware<AdminAuthorizationMiddleware>();  // Admin auth
app.UseRating();                     // Request tracking
app.UseStaticFiles();
app.UseRouting();
app.UseAuthorization();
app.MapControllers();
```

## Static Files Configuration

### Image Storage
- **Path**: `WebApiShop/wwwroot/images/`
- **Access**: `https://localhost:5001/images/filename.jpg`
- **Permissions**: Ensure write access for image uploads

### Configuration
```csharp
app.UseStaticFiles();  // Enables wwwroot serving
```

## Swagger/OpenAPI Configuration

### Setup
```csharp
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}
```

**Access**: `https://localhost:5001/swagger`

## AutoMapper Configuration

### Registration
```csharp
builder.Services.AddAutoMapper(AppDomain.CurrentDomain.GetAssemblies());
```

**Profiles**: Defined in `Services/AutoMapping.cs`

## Environment-Specific Configuration

### Development
- Swagger enabled
- Detailed error pages
- Verbose logging

### Production
- Swagger disabled
- Generic error messages
- Error logging only

### Switching Environments
```bash
# Windows
set ASPNETCORE_ENVIRONMENT=Production
dotnet run

# Linux/Mac
export ASPNETCORE_ENVIRONMENT=Production
dotnet run
```

## Launch Settings

### File Location
`WebApiShop/Properties/launchSettings.json`

### Port Configuration
```json
{
  "profiles": {
    "https": {
      "commandName": "Project",
      "launchBrowser": true,
      "applicationUrl": "https://localhost:5001;http://localhost:5000",
      "environmentVariables": {
        "ASPNETCORE_ENVIRONMENT": "Development"
      }
    }
  }
}
```

## Security Configuration
See [SECURITY.md](SECURITY.md) for security-specific configurations.

## Performance Tuning

### Connection Pooling
Enabled by default in EF Core. Configure in connection string:
```
...;Max Pool Size=100;Min Pool Size=5;
```

### Response Compression
Add to `Program.cs`:
```csharp
builder.Services.AddResponseCompression();
app.UseResponseCompression();
```

### Caching
Add response caching:
```csharp
builder.Services.AddResponseCaching();
app.UseResponseCaching();
```
