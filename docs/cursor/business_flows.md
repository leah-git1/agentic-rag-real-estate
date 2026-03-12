# Business Flows

Documentation of key business processes: order creation, property inquiries, admin inquiries, and product availability.

---

## Order Creation Flow

### Overview

Users create orders for rental properties. Each order contains one or more order items (product + date range). Total amount is computed from daily price × nights. Sale/מכירה products are excluded.

### Steps

1. **Client** sends `POST /api/order` with `OrderCreateDTO`:
   - `UserId`
   - `OrderItems`: array of `{ ProductId, StartDate?, EndDate? }`

2. **OrderService.AddOrder**:
   - Loads user; throws if not found.
   - For each order item:
     - Loads product; throws if not found.
     - Skips products with `TransactionType == "Sale"` or `"מכירה"`.
     - Validates dates: both required, start < end, start not in past.
     - Calls `IProductService.CheckAvailability(productId, start, end)`.
     - If unavailable → throws `"ProductUnavailable"`.
   - Computes total: for each item, `days = (EndDate - StartDate).Days`, `itemTotal = days * product.Price`.
   - Builds `Order` and `OrderItem` entities.
   - Persists via `IOrderRepository.AddOrder`.
   - Returns `OrderDTO`.

3. **Response:**
   - `201 Created` + `OrderDTO`
   - `409 Conflict` with Hebrew message if product unavailable
   - `400 Bad Request` for validation errors

### Availability Logic (ProductService.CheckAvailability)

- Returns `false` if:
  - Product not found or `IsAvailable == false`
  - `TransactionType` is Sale/מכירה
  - No start/end dates
  - Start >= end
  - Start in the past
  - Overlaps with existing `OrderItem` for same product

- Returns `true` if no conflicts.

---

## Property Inquiry Flow

### Overview

A user inquires about a specific property. The inquiry is stored and linked to the product, user (inquirer), and owner.

### Steps

1. **Client** sends `POST /api/propertyinquiry` with `PropertyInquiryCreateDTO`:
   - ProductId, UserId, OwnerId, Name, Phone, Email, Message

2. **PropertyInquiryService.AddInquiry**:
   - Maps DTO to `PropertyInquiry`.
   - Sets `Status = "New"`, `CreatedAt = DateTime.Now`.
   - Saves via `IPropertyInquiryRepository.AddInquiry`.
   - Loads full inquiry and maps to `PropertyInquiryDTO`.

3. **Response:** `201 Created` + `PropertyInquiryDTO`

### Status Updates

- `PUT /api/propertyinquiry/{id}/status` with `PropertyInquiryStatusUpdateDTO { Status }`.
- Used to move inquiry through workflow (e.g., New → InProgress → Resolved).

---

## Admin Inquiry (Contact Form) Flow

### Overview

Public contact form for general inquiries. Does not require authentication. Sends email to admin.

### Steps

1. **Client** sends `POST /api/admin/inquiry` with `AdminInquiryCreateDTO`:
   - UserId? (optional), Name, Email, Phone, Subject, Message

2. **AdminService.AddAdminInquiry**:
   - Maps to `AdminInquiry`, sets `Status = "New"`, `CreatedAt = DateTime.Now`.
   - Saves via `IAdminInquiryRepository`.
   - Calls `IEmailService.SendEmailAsync` with HTML body to `EmailSettings:RecipientEmail`.
   - On email failure: logs and continues; still returns DTO.

3. **Response:** `201 Created` + `AdminInquiryDTO`

4. **Auth:** No `IsAdmin` header required; this is the only public admin endpoint.

---

## Product Listing and Filtering

### Overview

Products are listed with filtering and pagination. Only available products (`IsAvailable == true`) are returned.

### Query Parameters

- `categoryIds` – filter by category
- `title` – title contains
- `city` – city contains
- `minPrice`, `maxPrice` – price range
- `rooms`, `beds` – exact match
- `position` – page number (1-based)
- `skip` – page size

### Response

`PageResponseDTO<ProductSummaryDTO>` with `Data`, `TotalItems`, `CurrentPage`, `PageSize`, `HasPreviousPage`, `HasNextPage`.

---

## Image Upload Flow

### Overview

Product images can be added via URL (POST to `/api/productimage`) or file upload (POST to `/api/productimage/upload`).

### Upload Steps

1. **Client** sends `POST /api/productimage/upload` with `multipart/form-data`, field `file` (IFormFile).

2. **ProductImageService.UploadImage**:
   - Ensures `wwwroot/images` exists.
   - Generates unique filename: `{Guid}{extension}`.
   - Saves file to disk.
   - Returns relative URL: `/images/{filename}`.

3. **Response:** `200 OK` + `string` (URL)

4. **Usage:** Client uses returned URL in `ProductCreateDTO.ImageUrl` or `ProductImageCreateDTO.AdditionalImageUrl`.

---

## Occupied Dates

### Overview

Returns which dates in a given month/year are already booked for a product. Used for calendar UI.

### Endpoint

`GET /api/order/occupied-dates/{productId}?month=3&year=2026`

### Logic

- Loads all `OrderItem` for the product with `StartDate` and `EndDate` in the given month/year.
- Extracts occupied date ranges.
- Returns `OccupiedDatesResponseDTO` with `OccupiedDates` as list of date strings.

---

*Last updated: March 2026*
