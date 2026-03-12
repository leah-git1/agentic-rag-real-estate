# Configuration Reference

Complete reference for all configuration options in the Real Estate Backend API.

---

## appsettings.json

Located at `WebApiShop/appsettings.json`. Environment-specific overrides in `appsettings.Development.json`.

### Logging

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  }
}
```

| Key | Values | Description |
|-----|--------|-------------|
| Default | Debug, Information, Warning, Error | Default log level |
| Microsoft.AspNetCore | Same | ASP.NET Core framework logs (often set to Warning to reduce noise) |

---

### AllowedHosts

```json
{
  "AllowedHosts": "*"
}
```

- `*` = allow any host
- For production, consider specific hosts.

---

### ConnectionStrings

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=SERVER;Database=RealEstateDB_;Trusted_Connection=True;TrustServerCertificate=True;"
  }
}
```

| Parameter | Description | Example |
|-----------|-------------|---------|
| Server | SQL Server instance | `DESKTOP-XXX`, `localhost`, `(localdb)\MSSQLLocalDB` |
| Database | Database name | `RealEstateDB_` |
| Trusted_Connection | Windows auth | `True` |
| TrustServerCertificate | Skip cert validation (dev) | `True` |
| User Id / Password | SQL auth (alternative) | When not using Trusted_Connection |

---

### EmailSettings

```json
{
  "EmailSettings": {
    "SmtpServer": "smtp.gmail.com",
    "SmtpPort": "587",
    "SenderEmail": "your-email@gmail.com",
    "SenderPassword": "your-app-password",
    "RecipientEmail": "recipient@example.com"
  }
}
```

| Key | Description |
|-----|-------------|
| SmtpServer | SMTP host |
| SmtpPort | Port (587 TLS, 465 SSL) |
| SenderEmail | From address |
| SenderPassword | App password (Gmail: use App Passwords) |
| RecipientEmail | Default recipient for notifications |

**Used by:** `IEmailService`, admin inquiry emails.

---

## appsettings.Development.json

Overrides for Development environment. Common use: different DB server.

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=LOCAL_DEV_SERVER;Database=RealEstateDB_;Trusted_Connection=True;TrustServerCertificate=True;"
  }
}
```

---

## launchSettings.json

Located at `WebApiShop/Properties/launchSettings.json`.

### Profiles

| Profile | CommandName | URLs | Notes |
|---------|-------------|------|-------|
| http | Project | http://localhost:5202 | HTTP only |
| https | Project | https://localhost:7046; http://localhost:5202 | HTTPS + HTTP |
| IIS Express | IISExpress | http://localhost:44146, https://localhost:44305 | IIS Express |

### Environment Variables

```json
"environmentVariables": {
  "ASPNETCORE_ENVIRONMENT": "Development"
}
```

- `Development` enables Swagger, detailed errors.
- `Production` hides Swagger, uses production error pages.

---

## nlog.config

Located at `WebApiShop/nlog.config`. XML configuration for NLog.

### Internal Log

```xml
internalLogLevel="Info"
internalLogFile="c:\temp\internal-nlog-AspNetCore.txt"
```

NLog’s own diagnostic log.

---

### Targets

| Target | Type | Purpose |
|--------|------|---------|
| mylogfile | File | Application logs |
| email | Mail | Error-level emails |

**File target:**
- Path: `../../../logFile.log` (relative to output dir)
- Layout: timestamp, level, logger, message, exception, request URL, action, body

**Email target:**
- SMTP: Gmail (smtp.gmail.com, port 465)
- Sends on Error level
- Credentials in config (should be externalized for production)

---

### Rules

```xml
<logger name="Microsoft.*" maxlevel="Info" final="true" />
<logger name="System.Net.Http.*" maxlevel="Info" final="true" />
<logger name="*" minlevel="Info" writeTo="mylogfile" />
<logger name="*" minlevel="Error" writeTo="email" />
```

- Microsoft/System.Net logs: capped at Info.
- All others: Info+ → file, Error+ → email.

---

## Program.cs Configuration

### CORS

```csharp
policy.WithOrigins("http://localhost:4200")
      .AllowAnyHeader()
      .AllowAnyMethod()
      .WithExposedHeaders("IsAdmin");
```

- Allowed origin: `http://localhost:4200` (Angular default).
- All methods and headers allowed.
- `IsAdmin` exposed for frontend.

**To add origins:** Add more `.WithOrigins("https://example.com")` or use config.

---

### Swagger

```csharp
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}
```

- Swagger UI: `/swagger`
- Only in Development.

---

## User Secrets (Recommended for Local Dev)

```powershell
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Server=...;Database=...;..." --project WebApiShop
dotnet user-secrets set "EmailSettings:SenderPassword" "app-password" --project WebApiShop
```

Secrets override `appsettings.json` and are not committed.

---

## Environment Variables

Override any config key via environment variables:

- Format: `Section__Key` (double underscore)
- Example: `ConnectionStrings__DefaultConnection`, `EmailSettings__SenderPassword`

Useful for Docker, Azure App Service, and other hosts.

---

*Last updated: March 2026*
