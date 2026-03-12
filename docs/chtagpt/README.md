# README.md

# Real Estate Backend API

A layered ASP.NET Core Web API backend for a real estate system.

The project follows a clean architecture pattern separating:
- API layer
- Business logic
- Data access
- Domain models
- DTO mapping

## Technology Stack

- ASP.NET Core (.NET 8)
- Entity Framework Core
- REST API
- Layered Architecture
- Dependency Injection

## Main Capabilities

The API supports:

- Property / product management
- Category management
- Administrative inquiries
- Statistics for admin dashboards
- Data transfer using DTOs
- Repository-based database access

## Solution Structure


WebApiShop.sln
│
├── WebApiShop → API controllers & configuration
├── Services → Business logic layer
├── Repository → Data access layer
├── Entities → Database models
├── DTOs → Data Transfer Objects
└── TestProject → Automated tests


## Architecture Style

Layered architecture:

Controller → Service → Repository → Database

DTOs are used between controllers and services to avoid exposing domain entities.

## Documentation

Detailed documentation files are located in:


docs/chatgpt/


