# configuration.md

# Configuration

Application configuration is handled using **ASP.NET Core configuration files**.

## Main Configuration File


appsettings.json


This file contains default configuration values.

Example structure:


{
"ConnectionStrings": {
"DefaultConnection": "Server=localhost;Database=RealEstateDb;Trusted_Connection=True;"
},
"Logging": {
"LogLevel": {
"Default": "Information",
"Microsoft": "Warning"
}
}
}


## Environment Configuration

Environment-specific configuration can be added in:


appsettings.Development.json
appsettings.Production.json


These override values from `appsettings.json`.

## Connection Strings

Database connections are defined under:


ConnectionStrings


Example:


"ConnectionStrings": {
"DefaultConnection": "your_connection_string_here"
}


## Secure Configuration

Sensitive values should not be stored directly in source control.

Recommended approaches:

- Environment variables
- Secret manager
- Secure configuration services