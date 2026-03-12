# Database Schema

Database: `RealEstateDB_`  
DBMS: SQL Server

## Entity Relationship Diagram

```
Users (1) ──────< (N) Products (Owner)
  │                      │
  │                      ├──< (N) ProductImages
  │                      │
  │                      ├──< (N) OrderItems
  │                      │
  │                      └──> (1) Categories
  │
  ├──< (N) Orders
  │       │
  │       └──< (N) OrderItems
  │
  ├──< (N) PropertyInquiries (as User)
  ├──< (N) PropertyInquiries (as Owner)
  └──< (N) AdminInquiries
```

## Tables

### Users
Stores user accounts (customers and admins).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| UserID | int | PK, Identity | Primary key |
| FullName | nvarchar(100) | NOT NULL | User's full name |
| Email | nvarchar(100) | NOT NULL, UNIQUE | Login email |
| Password | nvarchar(255) | NOT NULL | Hashed password |
| Phone | nvarchar(20) | NULL | Contact phone |
| Address | nvarchar(500) | NULL | User address |
| IsAdmin | bit | DEFAULT 0 | Admin flag |

**Indexes**: Unique index on Email

### Products
Real estate property listings.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| ProductID | int | PK, Identity | Primary key |
| Title | nvarchar(200) | NOT NULL | Property title |
| Description | nvarchar(MAX) | NULL | Detailed description |
| Price | decimal(18,2) | NOT NULL | Price (sale/rent) |
| ImageUrl | nvarchar(MAX) | NULL | Main image URL |
| CategoryID | int | FK → Categories | Property category |
| City | nvarchar(100) | NULL | Location city |
| Rooms | int | NULL | Number of rooms |
| Beds | int | DEFAULT 0 | Number of beds |
| OwnerID | int | FK → Users | Property owner |
| IsAvailable | bit | DEFAULT 1 | Availability status |
| CreatedDate | datetime | DEFAULT GETDATE() | Creation timestamp |
| TransactionType | nvarchar(20) | DEFAULT 'Sale' | 'Sale' or 'Rent' |

**Foreign Keys**:
- CategoryID → Categories(CategoryID)
- OwnerID → Users(UserID)

### Categories
Property categories (e.g., Apartment, Villa, Studio).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| CategoryID | int | PK, Identity | Primary key |
| CategoryName | nvarchar(50) | NOT NULL | Category name |
| Description | nvarchar(500) | NULL | Category description |

### ProductImages
Additional images for properties.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| ImageID | int | PK, Identity | Primary key |
| ProductID | int | FK → Products | Associated product |
| AdditionalImageUrl | nvarchar(MAX) | NOT NULL | Image URL |

**Foreign Keys**:
- ProductID → Products(ProductID)

### Orders
Customer orders/bookings.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| OrderID | int | PK, Identity | Primary key |
| UserID | int | FK → Users | Customer |
| OrderDate | datetime | DEFAULT GETDATE() | Order timestamp |
| TotalAmount | decimal(18,2) | NOT NULL | Total order cost |
| Status | nvarchar(50) | DEFAULT 'Pending' | Order status |

**Foreign Keys**:
- UserID → Users(UserID)

**Status Values**: Pending, Confirmed, Cancelled, Completed

### OrderItems
Individual items in an order (with date ranges for rentals).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| OrderItemID | int | PK, Identity | Primary key |
| OrderID | int | FK → Orders | Parent order |
| ProductID | int | FK → Products | Booked product |
| Quantity | int | NOT NULL | Quantity (usually 1) |
| PriceAtPurchase | decimal(18,2) | NOT NULL | Price snapshot |
| StartDate | datetime | NULL | Rental start date |
| EndDate | datetime | NULL | Rental end date |

**Foreign Keys**:
- OrderID → Orders(OrderID)
- ProductID → Products(ProductID)

### PropertyInquiries
Customer inquiries about specific properties.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| InquiryID | int | PK, Identity | Primary key |
| ProductID | int | FK → Products | Property of interest |
| UserID | int | FK → Users | Inquiring user |
| OwnerID | int | FK → Users | Property owner |
| Name | nvarchar(100) | NOT NULL | Inquirer name |
| Phone | nvarchar(20) | NOT NULL | Contact phone |
| Email | nvarchar(100) | NOT NULL | Contact email |
| Message | nvarchar(MAX) | NULL | Inquiry message |
| CreatedAt | datetime | DEFAULT GETDATE() | Inquiry timestamp |
| Status | nvarchar(50) | DEFAULT 'New' | Inquiry status |

**Foreign Keys**:
- ProductID → Products(ProductID)
- UserID → Users(UserID)
- OwnerID → Users(UserID)

**Status Values**: New, InProgress, Resolved, Closed

### AdminInquiries
General inquiries to site administrators.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| InquiryID | int | PK, Identity | Primary key |
| UserID | int | FK → Users (nullable) | User (if logged in) |
| Name | nvarchar(100) | NOT NULL | Inquirer name |
| Email | nvarchar(100) | NOT NULL | Contact email |
| Phone | nvarchar(20) | NOT NULL | Contact phone |
| Subject | nvarchar(200) | NOT NULL | Inquiry subject |
| Message | nvarchar(MAX) | NULL | Inquiry message |
| CreatedAt | datetime | DEFAULT GETDATE() | Inquiry timestamp |
| Status | nvarchar(50) | DEFAULT 'New' | Inquiry status |

**Foreign Keys**:
- UserID → Users(UserID) ON DELETE SET NULL

**Status Values**: New, InProgress, Resolved, Closed

### Ratings
Request tracking and analytics.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| RatingId | int | PK, Identity | Primary key |
| Method | nvarchar(50) | NULL | HTTP method |
| Path | nvarchar(500) | NULL | Request path |
| Host | nvarchar(255) | NULL | Host header |
| Referer | nvarchar(500) | NULL | Referer header |
| UserAgent | nvarchar(1000) | NULL | User agent |
| RecordDate | datetime | DEFAULT GETDATE() | Request timestamp |

## Key Relationships

### User Relationships
- **User → Products**: One user can own many properties (OwnerID)
- **User → Orders**: One user can have many orders
- **User → PropertyInquiries**: User can make inquiries and receive inquiries as owner
- **User → AdminInquiries**: User can submit general inquiries

### Product Relationships
- **Product → Category**: Many products belong to one category
- **Product → ProductImages**: One product can have many images
- **Product → OrderItems**: Product can be in many order items

### Order Relationships
- **Order → OrderItems**: One order contains many items
- **OrderItem → Product**: Each item references one product

## Business Rules

### Date Conflict Prevention
- OrderItems with overlapping StartDate/EndDate for same ProductID are prevented
- Checked in `OrderService.AddOrder()` before insertion

### Availability Management
- Products have `IsAvailable` flag
- Automatically managed based on bookings

### Cascade Behaviors
- Deleting a Product does NOT delete Orders (maintains history)
- Deleting a User sets AdminInquiry.UserID to NULL
- Deleting a Category sets Product.CategoryID to NULL

## Indexes
- **Users.Email**: Unique index for login performance
- **Products.CategoryID**: Foreign key index
- **Products.OwnerID**: Foreign key index
- **Orders.UserID**: Foreign key index
- **OrderItems.OrderID, ProductID**: Foreign key indexes

## Sample Data
Initial data can be loaded from `WebApiShop/SCRIPT.txt` which includes:
- Sample categories (Apartment, Villa, Studio, etc.)
- Sample products with various properties
- Admin user account

## Migration Notes
- Database is code-first using EF Core Power Tools
- `ShopContext.cs` contains full schema definition
- Connection string in `appsettings.json`
