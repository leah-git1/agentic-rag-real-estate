# Setup and Installation Guide

This document provides detailed instructions for installing dependencies, configuring environment variables, and running the Real Estate Backend API locally.

---

## Prerequisites

| Requirement | Version / Details |
|-------------|-------------------|
| **.NET SDK** | 8.0 or later |
| **SQL Server** | LocalDB, Express, or full SQL Server instance |
| **IDE (optional)** | Visual Studio 2022, Rider, or VS Code with C# extension |

### Verify .NET Installation

```powershell
dotnet --version
```

Expected output: `8.0.x` or higher.

---

## 1. Clone and Navigate

```powershell
cd c:\Users\user\Desktop\project\Real-Estate-Backend
```

---

## 2. Restore Dependencies

From the solution root:

```powershell
dotnet restore
```

Or restore for a specific project:

```powershell
dotnet restore WebApiShop.sln
```

---

## 3. Database Configuration

### 3.1 Create the Database

The project uses SQL Server with Entity Framework Core. The database schema can be created in one of two ways:

**Option A: Run the SQL Script (recommended for first-time setup)**

1. Open SQL Server Management Studio (SSMS) or run `sqlcmd`
2. Execute the script located at `WebApiShop/SCRIPT.txt`
3. This creates the `RealEstateDB_` database and all required tables:
   - Users
   - Categories
   - Products
   - Orders
   - OrderItems
   - ProductImages
   - Ratings
   - PropertyInquiries
   - AdminInquiries

**Option B: Use EF Core Migrations** (if migrations are added later)

```powershell
dotnet ef migrations add InitialCreate --project Repository --startup-project WebApiShop
dotnet ef database update --project Repository --startup-project WebApiShop
```

### 3.2 Configure Connection String

Edit `WebApiShop/appsettings.json` (or `appsettings.Development.json` for local overrides):

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=YOUR_SERVER_NAME;Database=RealEstateDB_;Trusted_Connection=True;TrustServerCertificate=True;"
  }
}
```

**Connection string parameters:**

| Parameter | Description | Example |
|-----------|-------------|---------|
| `Server` | SQL Server instance name | `DESKTOP-XXXXX`, `localhost`, `(localdb)\MSSQLLocalDB` |
| `Database` | Database name | `RealEstateDB_` |
| `Trusted_Connection` | Windows authentication | `True` |
| `TrustServerCertificate` | Skip SSL certificate validation (dev only) | `True` |

For SQL Server Authentication instead of Windows Auth:

```
Server=YOUR_SERVER;Database=RealEstateDB_;User Id=YOUR_USER;Password=YOUR_PASSWORD;TrustServerCertificate=True;
```

---

## 4. Environment Variables and Configuration

### 4.1 Email Settings (Optional)

Email is used for notifications and NLog error alerts. Configure in `WebApiShop/appsettings.json`:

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

> **Security Note:** Do not commit real credentials to source control. Use User Secrets or environment variables in production:
>
> ```powershell
> dotnet user-secrets set "EmailSettings:SenderPassword" "your-app-password" --project WebApiShop
> ```

### 4.2 NLog Configuration

Logging is configured in `WebApiShop/nlog.config`:

- **File logging:** Writes to `../../../logFile.log` (relative to output directory)
- **Email logging:** Sends log entries to a configured SMTP address on Error level

Adjust paths and SMTP settings in `nlog.config` as needed.

---

## 5. Build the Solution

```powershell
dotnet build WebApiShop.sln
```

Or build the API project directly:

```powershell
dotnet build WebApiShop/WebApiShop.csproj
```

---

## 6. Run the Server

**Run the API (Development):**

```powershell
dotnet run --project WebApiShop/WebApiShop.csproj
```

**Using launch profiles:**

- **HTTP only:** `dotnet run --project WebApiShop --launch-profile http`  
  - Runs on `http://localhost:5202`
- **HTTPS:** `dotnet run --project WebApiShop --launch-profile https`  
  - Runs on `https://localhost:7046` and `http://localhost:5202`
- **IIS Express:** Use Visual Studio or `dotnet run --launch-profile "IIS Express"`

---

## 7. Verify the Installation

1. **Swagger UI (Development only):**  
   Open `https://localhost:7046/swagger` or `http://localhost:5202/swagger`

2. **Health check:**  
   Try `GET https://localhost:7046/api/category` (or your configured base URL)

3. **CORS:**  
   The API allows requests from `http://localhost:4200` (Angular frontend). Ensure your frontend runs on this origin.

---

## 8. Running Tests (Optional)

The solution includes a `TestProject`:

```powershell
dotnet test TestProject/TestProject.csproj
```

> **Note:** `TestProject` may not be included in `WebApiShop.sln`. Add it to the solution if needed, or run tests directly as above.

---

## 9. Troubleshooting

| Issue | Solution |
|-------|----------|
| **SQL connection failed** | Verify SQL Server is running; update `Server` in connection string |
| **Database does not exist** | Run `SCRIPT.txt` or create the database manually |
| **Port already in use** | Change ports in `WebApiShop/Properties/launchSettings.json` |
| **CORS errors from frontend** | Ensure frontend URL is `http://localhost:4200` or update CORS policy in `Program.cs` |
| **NLog file not found** | Ensure the log directory exists, or adjust `fileName` in `nlog.config` |
| **MailKit / NLog errors** | Check SMTP credentials and firewall; disable email target in `nlog.config` if not needed |

---

## 10. Quick Reference

| Command | Purpose |
|---------|---------|
| `dotnet restore` | Restore NuGet packages |
| `dotnet build` | Build solution |
| `dotnet run --project WebApiShop` | Run API |
| `dotnet watch run --project WebApiShop` | Run with hot reload |
| `dotnet test` | Run unit/integration tests |

---

*Last updated: March 2026*
