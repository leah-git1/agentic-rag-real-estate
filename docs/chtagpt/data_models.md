# data_models.md

# Data Models

The system separates **Entities** and **DTOs**.

This separation is essential for maintaining a clean API contract.

## Entities

Entities represent the database schema.

They usually map directly to tables.

Examples:

Category  
Inquiry  
AdminInquiry

Entities typically include:

- Primary Key
- Core attributes
- Relationships
- Navigation properties

Example (conceptual):

Category

Id
Name
Description
CreatedAt


## DTOs (Data Transfer Objects)

DTOs define the data that travels between the client and the API.

They prevent the API from exposing internal database structures.

### Common DTO Types

Create DTO


CategoryCreateDTO


Used when creating a new entity.

Update DTO


CategoryUpdateDTO


Used when modifying an entity.

Response DTO


CategoryDTO


Used when returning data to the client.

### Benefits of DTOs

- Security
- Reduced payload size
- Clear API contracts
- Decoupling database models from API responses