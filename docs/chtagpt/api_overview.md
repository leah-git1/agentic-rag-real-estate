# api_overview.md

# API Overview

The backend exposes REST endpoints for managing a real estate system.

## API Design Principles

- RESTful architecture
- Clear separation between entities and DTOs
- Consistent endpoint naming
- HTTP status code correctness

## Core API Domains

### Categories

Used to categorize properties or products.

Typical operations include:

GET /categories  
GET /categories/{id}  
POST /categories  
PUT /categories/{id}  
DELETE /categories/{id}

### Administrative Inquiries

Admin inquiries represent messages or requests submitted by users that administrators manage.

Typical operations include:

GET /admin-inquiries  
GET /admin-inquiries/{id}  
POST /admin-inquiries  
PUT /admin-inquiries/{id}/status

### Statistics

Statistics endpoints provide aggregated system data for dashboards.

Examples:

GET /admin/statistics

Possible statistics include:

- Total inquiries
- Number of properties
- Category distribution
- Activity metrics

## API Response Format

Responses typically follow this structure:


{
"success": true,
"data": { ... },
"message": "optional message"
}


## Error Handling

Standard HTTP status codes should be used:

200 – Success  
201 – Created  
400 – Bad Request  
404 – Not Found  
500 – Server Error