# Deployment Guide

## Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Database migration scripts ready
- [ ] Configuration files updated for production
- [ ] Secrets moved to secure vault
- [ ] CORS origins configured for production domain
- [ ] HTTPS certificates obtained
- [ ] Logging configured for production
- [ ] Email settings verified
- [ ] Static files directory permissions set
- [ ] Backup strategy in place

## Deployment Options

### 1. IIS (Windows Server)

#### Prerequisites
- Windows Server 2016+
- IIS 10+
- .NET 8.0 Hosting Bundle
- SQL Server

#### Steps

1. **Install .NET Hosting Bundle**
```powershell
# Download from: https://dotnet.microsoft.com/download/dotnet/8.0
# Install: dotnet-hosting-8.0.x-win.exe
```

2. **Publish Application**
```bash
dotnet publish -c Release -o ./publish
```

3. **Create IIS Site**
- Open IIS Manager
- Add Website
- Set Physical Path to publish folder
- Configure Application Pool (.NET CLR Version: No Managed Code)
- Set Identity with database access permissions

4. **Configure web.config**
```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <system.webServer>
    <handlers>
      <add name="aspNetCore" path="*" verb="*" modules="AspNetCoreModuleV2" />
    </handlers>
    <aspNetCore processPath="dotnet" 
                arguments=".\WebApiShop.dll" 
                stdoutLogEnabled="true" 
                stdoutLogFile=".\logs\stdout" />
  </system.webServer>
</configuration>
```

5. **Set Environment Variables**
- IIS Manager → Application Pool → Advanced Settings → Environment Variables
- Add production connection string and secrets

6. **Configure HTTPS**
- Bind SSL certificate to site
- Enforce HTTPS in application

### 2. Azure App Service

#### Prerequisites
- Azure subscription
- Azure SQL Database
- Azure Key Vault (for secrets)

#### Steps

1. **Create Azure Resources**
```bash
# Login
az login

# Create Resource Group
az group create --name RealEstateRG --location eastus

# Create App Service Plan
az appservice plan create --name RealEstatePlan --resource-group RealEstateRG --sku B1

# Create Web App
az webapp create --name realestate-api --resource-group RealEstateRG --plan RealEstatePlan --runtime "DOTNET|8.0"

# Create SQL Server
az sql server create --name realestate-sql --resource-group RealEstateRG --location eastus --admin-user sqladmin --admin-password <password>

# Create Database
az sql db create --resource-group RealEstateRG --server realestate-sql --name RealEstateDB --service-objective S0
```

2. **Configure Connection String**
```bash
az webapp config connection-string set --name realestate-api --resource-group RealEstateRG --connection-string-type SQLAzure --settings DefaultConnection="Server=tcp:realestate-sql.database.windows.net,1433;Database=RealEstateDB;User ID=sqladmin;Password=<password>;Encrypt=True;"
```

3. **Configure App Settings**
```bash
az webapp config appsettings set --name realestate-api --resource-group RealEstateRG --settings \
  EmailSettings__SmtpServer="smtp.gmail.com" \
  EmailSettings__SmtpPort="587" \
  EmailSettings__SenderEmail="<email>" \
  ASPNETCORE_ENVIRONMENT="Production"
```

4. **Deploy Application**
```bash
# Publish
dotnet publish -c Release -o ./publish

# Create ZIP
cd publish
zip -r ../app.zip .

# Deploy
az webapp deployment source config-zip --resource-group RealEstateRG --name realestate-api --src app.zip
```

5. **Configure Custom Domain (Optional)**
```bash
az webapp config hostname add --webapp-name realestate-api --resource-group RealEstateRG --hostname api.yourdomain.com
```

### 3. Docker Container

#### Dockerfile
```dockerfile
FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS base
WORKDIR /app
EXPOSE 80
EXPOSE 443

FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY ["WebApiShop/WebApiShop.csproj", "WebApiShop/"]
COPY ["Services/Services.csproj", "Services/"]
COPY ["Repository/Repository.csproj", "Repository/"]
COPY ["Entities/Entities.csproj", "Entities/"]
COPY ["DTOs/DTOs.csproj", "DTOs/"]
RUN dotnet restore "WebApiShop/WebApiShop.csproj"
COPY . .
WORKDIR "/src/WebApiShop"
RUN dotnet build "WebApiShop.csproj" -c Release -o /app/build

FROM build AS publish
RUN dotnet publish "WebApiShop.csproj" -c Release -o /app/publish

FROM base AS final
WORKDIR /app
COPY --from=publish /app/publish .
ENTRYPOINT ["dotnet", "WebApiShop.dll"]
```

#### docker-compose.yml
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "5000:80"
      - "5001:443"
    environment:
      - ASPNETCORE_ENVIRONMENT=Production
      - ConnectionStrings__DefaultConnection=Server=db;Database=RealEstateDB;User=sa;Password=YourStrong@Password;TrustServerCertificate=True;
    depends_on:
      - db
    volumes:
      - ./wwwroot/images:/app/wwwroot/images

  db:
    image: mcr.microsoft.com/mssql/server:2022-latest
    environment:
      - ACCEPT_EULA=Y
      - SA_PASSWORD=YourStrong@Password
    ports:
      - "1433:1433"
    volumes:
      - sqldata:/var/opt/mssql

volumes:
  sqldata:
```

#### Build and Run
```bash
# Build
docker build -t realestate-api .

# Run
docker-compose up -d

# View logs
docker-compose logs -f api
```

### 4. Linux Server (Ubuntu)

#### Prerequisites
- Ubuntu 20.04+
- .NET 8.0 Runtime
- Nginx (reverse proxy)
- SQL Server or PostgreSQL

#### Steps

1. **Install .NET Runtime**
```bash
wget https://packages.microsoft.com/config/ubuntu/20.04/packages-microsoft-prod.deb
sudo dpkg -i packages-microsoft-prod.deb
sudo apt-get update
sudo apt-get install -y aspnetcore-runtime-8.0
```

2. **Deploy Application**
```bash
# Copy published files to server
scp -r ./publish/* user@server:/var/www/realestate-api/

# Set permissions
sudo chown -R www-data:www-data /var/www/realestate-api
sudo chmod -R 755 /var/www/realestate-api
```

3. **Create Systemd Service**
```bash
sudo nano /etc/systemd/system/realestate-api.service
```

```ini
[Unit]
Description=Real Estate API
After=network.target

[Service]
WorkingDirectory=/var/www/realestate-api
ExecStart=/usr/bin/dotnet /var/www/realestate-api/WebApiShop.dll
Restart=always
RestartSec=10
KillSignal=SIGINT
SyslogIdentifier=realestate-api
User=www-data
Environment=ASPNETCORE_ENVIRONMENT=Production
Environment=DOTNET_PRINT_TELEMETRY_MESSAGE=false

[Install]
WantedBy=multi-user.target
```

4. **Start Service**
```bash
sudo systemctl enable realestate-api
sudo systemctl start realestate-api
sudo systemctl status realestate-api
```

5. **Configure Nginx**
```bash
sudo nano /etc/nginx/sites-available/realestate-api
```

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection keep-alive;
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/realestate-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

6. **Configure SSL with Let's Encrypt**
```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d api.yourdomain.com
```

## Database Migration

### Production Database Setup

1. **Create Database**
```sql
CREATE DATABASE RealEstateDB;
GO
```

2. **Run Migration Script**
- Execute `WebApiShop/SCRIPT.txt` on production database
- Or use EF Core migrations:
```bash
dotnet ef database update --project Repository --startup-project WebApiShop
```

3. **Verify Schema**
```sql
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE';
```

### Backup Strategy
```sql
-- Full backup
BACKUP DATABASE RealEstateDB TO DISK = 'C:\Backups\RealEstateDB_Full.bak';

-- Differential backup
BACKUP DATABASE RealEstateDB TO DISK = 'C:\Backups\RealEstateDB_Diff.bak' WITH DIFFERENTIAL;
```

## Environment Configuration

### Production appsettings.json
```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Warning",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*",
  "ConnectionStrings": {
    "DefaultConnection": "Use environment variable or Key Vault"
  },
  "EmailSettings": {
    "SmtpServer": "Use environment variable",
    "SmtpPort": "587",
    "SenderEmail": "Use environment variable",
    "SenderPassword": "Use environment variable"
  }
}
```

### Environment Variables
```bash
# Windows
setx ConnectionStrings__DefaultConnection "Server=...;Database=...;User Id=...;Password=...;" /M
setx EmailSettings__SenderPassword "password" /M

# Linux
export ConnectionStrings__DefaultConnection="Server=...;Database=...;User Id=...;Password=..."
export EmailSettings__SenderPassword="password"
```

## Monitoring & Logging

### Application Insights (Azure)
```csharp
builder.Services.AddApplicationInsightsTelemetry();
```

### Health Checks
```csharp
builder.Services.AddHealthChecks()
    .AddDbContextCheck<ShopContext>();

app.MapHealthChecks("/health");
```

### Log Aggregation
- **Azure**: Application Insights
- **AWS**: CloudWatch
- **Self-hosted**: ELK Stack (Elasticsearch, Logstash, Kibana)

## Performance Optimization

### 1. Enable Response Compression
```csharp
builder.Services.AddResponseCompression();
app.UseResponseCompression();
```

### 2. Enable Response Caching
```csharp
builder.Services.AddResponseCaching();
app.UseResponseCaching();

[ResponseCache(Duration = 60)]
public async Task<ActionResult> GetProducts() { }
```

### 3. Database Connection Pooling
```
Server=...;Max Pool Size=100;Min Pool Size=10;
```

### 4. Static File Caching
```csharp
app.UseStaticFiles(new StaticFileOptions
{
    OnPrepareResponse = ctx =>
    {
        ctx.Context.Response.Headers.Append("Cache-Control", "public,max-age=31536000");
    }
});
```

## Security Hardening

### 1. Remove Server Header
```csharp
app.Use(async (context, next) =>
{
    context.Response.Headers.Remove("Server");
    await next();
});
```

### 2. Add Security Headers
```csharp
app.Use(async (context, next) =>
{
    context.Response.Headers.Add("X-Content-Type-Options", "nosniff");
    context.Response.Headers.Add("X-Frame-Options", "DENY");
    context.Response.Headers.Add("X-XSS-Protection", "1; mode=block");
    await next();
});
```

### 3. Disable Swagger in Production
```csharp
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}
```

## Rollback Strategy

### 1. Keep Previous Version
- Maintain previous deployment folder
- Quick switch if issues arise

### 2. Database Rollback
- Keep backup before migration
- Have rollback scripts ready

### 3. Blue-Green Deployment
- Deploy to staging slot
- Swap when verified
- Quick rollback by swapping back

## Post-Deployment Verification

### 1. Health Check
```bash
curl https://api.yourdomain.com/health
```

### 2. API Endpoints
```bash
curl https://api.yourdomain.com/api/category
curl https://api.yourdomain.com/api/product
```

### 3. Database Connectivity
- Verify application can connect
- Check logs for connection errors

### 4. Email Functionality
- Test inquiry submission
- Verify emails are sent

### 5. Static Files
```bash
curl https://api.yourdomain.com/images/test.jpg
```

## Troubleshooting

### Application Won't Start
- Check logs in `logFile.log`
- Verify .NET runtime installed
- Check file permissions
- Verify database connectivity

### 500 Internal Server Error
- Check application logs
- Verify connection strings
- Check database migrations

### CORS Errors
- Update CORS origins in `Program.cs`
- Verify frontend domain is allowed

### Database Connection Failed
- Verify connection string
- Check firewall rules
- Verify SQL Server is running
- Check user permissions

## Maintenance

### Regular Tasks
- Monitor disk space (logs, images)
- Review error logs weekly
- Update dependencies monthly
- Database backups daily
- Security patches as released

### Scaling Considerations
- Add load balancer for multiple instances
- Use CDN for static files
- Implement Redis caching
- Database read replicas
- Message queue for emails
