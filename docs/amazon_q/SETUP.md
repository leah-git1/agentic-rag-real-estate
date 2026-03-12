# Setup & Installation Guide

## Prerequisites
- .NET 8.0 SDK
- SQL Server (LocalDB or full instance)
- Visual Studio 2022 or VS Code
- Git

## Installation Steps

### 1. Clone Repository
```bash
git clone <repository-url>
cd Real-Estate-Backend
```

### 2. Database Setup
1. Update connection string in `WebApiShop/appsettings.json`:
```json
"ConnectionStrings": {
  "DefaultConnection": "Server=YOUR_SERVER;Database=RealEstateDB_;Trusted_Connection=True;TrustServerCertificate=True;"
}
```

2. Run database migration/script:
   - Execute the SQL script found in `WebApiShop/SCRIPT.txt` or `WebApiShop/סקריפט למילוי.txt`
   - This creates all tables and initial data

### 3. Email Configuration
Update email settings in `appsettings.json`:
```json
"EmailSettings": {
  "SmtpServer": "smtp.gmail.com",
  "SmtpPort": "587",
  "SenderEmail": "your-email@gmail.com",
  "SenderPassword": "your-app-password",
  "RecipientEmail": "recipient@gmail.com"
}
```

**Note**: For Gmail, use an App Password, not your regular password.

### 4. Build Solution
```bash
dotnet restore
dotnet build
```

### 5. Run Application
```bash
cd WebApiShop
dotnet run
```

The API will be available at:
- HTTPS: `https://localhost:5001`
- HTTP: `http://localhost:5000`
- Swagger UI: `https://localhost:5001/swagger`

## Project Dependencies

### WebApiShop
- Microsoft.EntityFrameworkCore.SqlServer (8.0.24)
- NLog.Web.AspNetCore (6.1.0)
- MailKit (4.15.0)
- Swashbuckle.AspNetCore (8.1.4)

### Services
- AutoMapper.Extensions.Microsoft.DependencyInjection (12.0.1)
- zxcvbn-core (7.0.92) - Password strength validation

### Repository
- Microsoft.EntityFrameworkCore.SqlServer (8.0.24)

### TestProject
- xUnit (2.5.3)
- Moq (4.20.72)
- Microsoft.EntityFrameworkCore.InMemory (8.0.24)

## Development Environment Setup

### Visual Studio 2022
1. Open `WebApiShop.sln`
2. Set `WebApiShop` as startup project
3. Press F5 to run

### VS Code
1. Install C# extension
2. Open folder in VS Code
3. Use terminal: `dotnet run --project WebApiShop`

## CORS Configuration
Default CORS allows Angular frontend at `http://localhost:4200`. Update in `Program.cs` if needed:
```csharp
policy.WithOrigins("http://localhost:4200")
```

## Static Files
Property images are stored in `WebApiShop/wwwroot/images/`. Ensure this directory exists and has write permissions.

## Logging
Logs are written to `WebApiShop/logFile.log`. Configure in `nlog.config`.

## Troubleshooting

### Database Connection Issues
- Verify SQL Server is running
- Check connection string format
- Ensure database exists

### Email Not Sending
- Verify SMTP credentials
- Check firewall/antivirus settings
- Enable "Less secure app access" or use App Passwords

### Port Already in Use
Change ports in `WebApiShop/Properties/launchSettings.json`
