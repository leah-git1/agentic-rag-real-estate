# Real Estate Backend System

## Overview
A comprehensive ASP.NET Core 8.0 Web API for managing real estate property rentals and sales. The system supports property listings, user management, booking/ordering, inquiries, and administrative functions.

## System Architecture
- **Framework**: ASP.NET Core 8.0
- **Database**: SQL Server (Entity Framework Core)
- **Architecture Pattern**: Layered Architecture (Controller → Service → Repository → Entity)
- **Authentication**: Custom header-based authentication with admin role support
- **Logging**: NLog with file and email targets
- **Email**: MailKit for SMTP email notifications
- **Mapping**: AutoMapper for DTO transformations
- **Testing**: xUnit with Moq for unit and integration tests

## Project Structure
```
Real-Estate-Backend/
├── WebApiShop/          # Main API project (Controllers, Middleware, Configuration)
├── Entities/            # Domain models (User, Product, Order, Category, etc.)
├── DTOs/                # Data Transfer Objects
├── Repository/          # Data access layer (EF Core DbContext, Repositories)
├── Services/            # Business logic layer
└── TestProject/         # Unit and integration tests
```

## Core Features
1. **User Management**: Registration, login, profile updates, admin privileges
2. **Property Management**: CRUD operations, search, filtering, availability checking
3. **Order/Booking System**: Property reservations with date range validation
4. **Inquiry System**: Property inquiries and general admin inquiries
5. **Category Management**: Property categorization
6. **Image Management**: Multiple images per property
7. **Rating/Analytics**: Request tracking and statistics
8. **Email Notifications**: Automated email alerts for inquiries

## Technology Stack
- .NET 8.0
- Entity Framework Core 8.0
- SQL Server
- AutoMapper 12.0
- NLog 6.1
- MailKit 4.15
- Swagger/OpenAPI
- xUnit, Moq (Testing)

## Quick Start
See [SETUP.md](SETUP.md) for installation and configuration instructions.

## Documentation Index
- [Setup & Installation](SETUP.md)
- [Architecture & Design](ARCHITECTURE.md)
- [API Reference](API_REFERENCE.md)
- [Database Schema](DATABASE_SCHEMA.md)
- [Configuration Guide](CONFIGURATION.md)
- [Security & Authentication](SECURITY.md)
- [Testing Guide](TESTING.md)
- [Deployment Guide](DEPLOYMENT.md)
