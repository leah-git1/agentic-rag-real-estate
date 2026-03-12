# Real Estate Backend – Cursor Documentation

Documentation for the Real Estate Backend API, organized for developers and AI assistants (Cursor).

---

## Quick Links

| Document | Description |
|----------|-------------|
| [Setup and Install](setup_and_install.md) | Prerequisites, DB setup, run commands |
| [Architecture and Flow](architecture_and_flow.md) | Layers, structure, data flow |
| [API Reference](api_reference.md) | All endpoints, methods, request/response |

---

## Documentation Index

### Getting Started

- **[setup_and_install.md](setup_and_install.md)** – Install dependencies, configure database and environment, run the server locally.

### Architecture & Design

- **[architecture_and_flow.md](architecture_and_flow.md)** – Backend architecture, folder structure, middleware pipeline, dependency injection.
- **[data_models.md](data_models.md)** – Entities and DTOs, field reference, AutoMapper profiles.
- **[business_flows.md](business_flows.md)** – Order creation, inquiries, availability, image upload.

### API & Integration

- **[api_reference.md](api_reference.md)** – Endpoint reference with routes, methods, parameters, and DTOs.
- **[authentication_and_authorization.md](authentication_and_authorization.md)** – Login, registration, admin header, password strength.

### Configuration & Operations

- **[configuration_reference.md](configuration_reference.md)** – appsettings, NLog, CORS, launch profiles.
- **[security_considerations.md](security_considerations.md)** – Current security posture and recommendations.

### Development

- **[contributing_guide.md](contributing_guide.md)** – How to add features (entity → DTO → repository → service → controller).
- **[testing_guide.md](testing_guide.md)** – Test stack, patterns, running tests.

### Meta

- **[agent_activity_log.md](agent_activity_log.md)** – How this documentation was produced and what was analyzed.

---

## Tech Stack Summary

- **Framework:** ASP.NET Core 8.0 Web API
- **Database:** SQL Server (RealEstateDB_)
- **ORM:** Entity Framework Core
- **Logging:** NLog (file + email)
- **Email:** MailKit (Gmail SMTP)
- **Mapping:** AutoMapper
- **API Docs:** Swagger (Development)

---

*Last updated: March 2026*
