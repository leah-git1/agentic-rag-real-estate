# Data Models

Reference for domain entities and Data Transfer Objects (DTOs) used by the Real Estate Backend API.

---

## Entity Relationships

```
User ◄──┬── Products (Owner)
        └── Orders
Product ◄── ProductImages
        ◄── OrderItems
        ◄── PropertyInquiries
Category ◄── Products
Order ◄── OrderItems
OrderItem ◄── Product
PropertyInquiry ◄── Product, User, Owner(User)
AdminInquiry ◄── User (optional)
Rating (standalone - request logging)
```

---

## Entities (Database Models)

### User

| Property | Type | Notes |
|----------|------|-------|
| UserId | int | PK |
| FullName | string | Required |
| Email | string | Required, unique |
| Password | string | Required, hashed/stored |
| Phone | string | Nullable |
| Address | string | Nullable |
| IsAdmin | bool? | Default false |
| Orders | ICollection\<Order\> | Navigation |
| Products | ICollection\<Product\> | Navigation (as owner) |

### Product

| Property | Type | Notes |
|----------|------|-------|
| ProductId | int | PK |
| Title | string | Required |
| Description | string | Nullable |
| Price | decimal | |
| ImageUrl | string | Nullable |
| CategoryId | int? | FK |
| City | string | Nullable |
| Rooms | int? | |
| Beds | int? | Default 0 |
| OwnerId | int? | FK to User |
| IsAvailable | bool? | Default true |
| CreatedDate | DateTime? | Default GETDATE() |
| TransactionType | string | Default "Sale"; e.g. "Rental", "מכירה" |
| Category | Category | Navigation |
| Owner | User | Navigation |
| ProductImages | ICollection\<ProductImage\> | Navigation |
| OrderItems | ICollection\<OrderItem\> | Navigation |

### Category

| Property | Type | Notes |
|----------|------|-------|
| CategoryId | int | PK |
| CategoryName | string | Required, max 50 |
| Description | string | Nullable, max 500 |
| Products | ICollection\<Product\> | Navigation |

### Order

| Property | Type | Notes |
|----------|------|-------|
| OrderId | int | PK |
| UserId | int | FK |
| OrderDate | DateTime? | Default GETDATE() |
| TotalAmount | decimal | |
| Status | string | Default "Pending" |
| User | User | Navigation |
| OrderItems | ICollection\<OrderItem\> | Navigation |

### OrderItem

| Property | Type | Notes |
|----------|------|-------|
| OrderItemId | int | PK |
| OrderId | int | FK |
| ProductId | int | FK |
| StartDate | DateTime? | For rental bookings |
| EndDate | DateTime? | For rental bookings |
| PriceAtPurchase | decimal | Snapshot at order time |
| Order | Order | Navigation |
| Product | Product | Navigation |

### ProductImage

| Property | Type | Notes |
|----------|------|-------|
| ImageId | int | PK |
| ProductId | int | FK |
| AdditionalImageUrl | string | Required |
| Product | Product | Navigation |

### PropertyInquiry

| Property | Type | Notes |
|----------|------|-------|
| InquiryId | int | PK |
| ProductId | int | FK |
| UserId | int | FK |
| OwnerId | int | FK |
| Name | string | Required |
| Phone | string | Required |
| Email | string | Required |
| Message | string | Nullable |
| CreatedAt | DateTime? | Default GETDATE() |
| Status | string | Default "New" |

### AdminInquiry

| Property | Type | Notes |
|----------|------|-------|
| InquiryId | int | PK |
| UserId | int? | FK, nullable |
| Name | string | Required |
| Email | string | Required |
| Phone | string | Required |
| Subject | string | Required |
| Message | string | Nullable |
| CreatedAt | DateTime? | Default GETDATE() |
| Status | string | Default "New" |

### Rating

| Property | Type | Notes |
|----------|------|-------|
| RatingId | int | PK |
| Host | string | Request host |
| Method | string | HTTP method |
| Path | string | Request path |
| Referer | string | Referer header |
| UserAgent | string | User-Agent header |
| RecordDate | DateTime? | Default GETDATE() |

---

## DTOs by Domain

### User DTOs

| DTO | Purpose | Key Fields |
|-----|---------|------------|
| UserProfileDTO | Response (no password) | UserId, FullName, Phone, Address, IsAdmin |
| UserRegisterDTO | Registration | FullName, Email, Password, Phone, Address |
| UserLoginDTO | Login | Email, Password |
| UserUpdateDTO | Update user | FullName?, Email?, Password?, OldPassword?, Phone?, Address? |
| UserOwner | Owner summary | UserId, FullName (for product owner display) |

### Product DTOs

| DTO | Purpose | Key Fields |
|-----|---------|------------|
| ProductSummaryDTO | List/card view | ProductId, Title, Price, ImageUrl, City, TransactionType, CategoryCategoryName |
| ProductDetailsDTO | Full product view | All product fields + ProductImages |
| ProductCreateDTO | Create product | OwnerId, Title, Description, Price, ImageUrl, CategoryId, City, Rooms, Beds, TransactionType, ProductImages |
| ProductUpdateDTO | Update product | Partial (Title, Description, Price, City, etc.) |
| ProductViewDTO | Alternate view | — |
| ProductDTO | Generic | — |
| PageResponse\<T\> | Paged list | Data, TotalItems, CurrentPage, PageSize, HasPreviousPage, HasNextPage |

### Product Image DTOs

| DTO | Purpose |
|-----|---------|
| ProductImageDTO | Full image |
| ProductImageCreateDTO | Add image (ProductId, AdditionalImageUrl) |
| ProductImageUpdateDTO | Update image |
| ProductImageUrlDTO | URL only |

### Order DTOs

| DTO | Purpose |
|-----|---------|
| OrderDTO | Single order with items |
| OrderCreateDTO | Create order (UserId, OrderItems) |
| OrderItemCreateDTO | Order item (ProductId, StartDate?, EndDate?) |
| OrderItemDTO | Order item view |
| OrderItemViewDTO | Alternate item view |
| OrderHistoryDTO | User order history |
| OrderHistoryAdminDTO | Admin order view (with UserName) |
| OrderAdminDTO | Admin order summary |
| OrderStatusUpdateDTO | Update status (OrderId, Status) |
| OccupiedDatesResponseDTO | Occupied dates (ProductId, Month, Year, OccupiedDates) |

### Category DTOs

| DTO | Purpose |
|-----|---------|
| CategoryDTO | Full category |
| CategoryCreateDTO | Create (CategoryName, Description) |
| CategoryUpdateDTO | Update (same as create) |

### Inquiry DTOs

| DTO | Purpose |
|-----|---------|
| PropertyInquiryDTO | Full inquiry with ProductTitle, UserName, OwnerName |
| PropertyInquiryCreateDTO | Create property inquiry |
| PropertyInquiryStatusUpdateDTO | Update status (Status) |
| AdminInquiryDTO | Full admin inquiry |
| AdminInquiryCreateDTO | Create admin inquiry |
| AdminInquiryStatusUpdateDTO | Update status (Status) |

### Admin DTOs

| DTO | Purpose |
|-----|---------|
| AdminStatisticsDTO | Dashboard statistics |

### Other

| DTO | Purpose |
|-----|---------|
| CheckPassword | Password strength (password, strength 0–4) |

---

## AutoMapper Profiles

Mappings are defined in `Services/AutoMapping.cs`:

- **User:** User ↔ UserProfileDTO, UserRegisterDTO → User, UserUpdateDTO ↔ User
- **Product:** Product ↔ ProductSummaryDTO, ProductDetailsDTO; ProductCreateDTO → Product; ProductUpdateDTO → Product
- **ProductImage:** ProductImage ↔ ProductImageDTO, ProductImageUrlDTO; Create/Update DTOs
- **Category:** Category ↔ CategoryDTO; Create/Update DTOs
- **Order:** Order ↔ OrderDTO, OrderHistoryDTO, OrderAdminDTO; OrderCreateDTO → Order
- **OrderItem:** OrderItem ↔ OrderItemDTO

---

*Last updated: March 2026*
