# API Reference

Complete reference for all Real Estate Backend API endpoints. Base URL: `/api`.

---

## Request Conventions

- **Content-Type:** `application/json` for request bodies (unless noted)
- **Admin routes:** Require `IsAdmin: true` HTTP header (except `POST /api/admin/inquiry`)
- **CORS:** Allowed origin: `http://localhost:4200`
- **Exposed headers:** `IsAdmin` (for frontend to read user role)

---

## Users (`/api/users`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/` | No | Get all users |
| GET | `/{id}` | No | Get user by ID |
| POST | `/` | No | Register new user |
| POST | `/login` | No | Login user |
| PUT | `/{id}` | No | Update user |
| DELETE | `/{id}` | No | Delete user |

### POST /api/users (Register)

**Body:** `UserRegisterDTO`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| FullName | string | Yes | Max 100 |
| Email | string | Yes | Unique, max 100 |
| Password | string | Yes | Min 8 chars, strength ≥ 2 (zxcvbn) |
| Phone | string | No | Max 20 |
| Address | string | No | Max 500 |

**Response:** `201 Created` + `UserProfileDTO` (no password)

### POST /api/users/login

**Body:** `UserLoginDTO`

| Field | Type | Required |
|-------|------|----------|
| Email | string | Yes |
| Password | string | Yes |

**Response:** `200 OK` + `UserProfileDTO`; `400 Bad Request` on failure

---

## Products (`/api/product`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/` | No | List products (filtered, paged) |
| GET | `/{id}` | No | Get product by ID |
| POST | `/` | No | Create product |
| PUT | `/{id}` | No | Update product |
| DELETE | `/{id}` | No | Delete product |
| GET | `owner/{ownerId}` | No | Get products by owner |
| GET | `check-availability` | No | Check product availability for date range |
| GET | `search` | No | Search products by title/city |
| GET | `featured` | No | Get featured products |

### GET /api/product (List)

**Query parameters:**

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| categoryIds | int[] | No | Filter by category IDs |
| title | string | No | Title contains |
| city | string | No | City contains |
| minPrice | decimal | No | Minimum price |
| maxPrice | decimal | No | Maximum price |
| rooms | int | No | Exact rooms |
| beds | int | No | Exact beds |
| position | int | Yes | Page number (1-based) |
| skip | int | Yes | Page size (default 10) |

**Response:** `PageResponseDTO<ProductSummaryDTO>`

### POST /api/product

**Body:** `ProductCreateDTO`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| OwnerId | int | No | Nullable |
| Title | string | Yes | Max 200 |
| Description | string | No | |
| Price | decimal | Yes | |
| ImageUrl | string | No | |
| CategoryId | int | No | |
| City | string | No | Max 100 |
| Rooms | int | No | |
| Beds | int | No | Default 0 |
| TransactionType | string | No | Default "Sale"; e.g. "Rental", "מכירה" |
| ProductImages | List | No | Additional images |

**Response:** `201 Created` + `ProductDetailsDTO`

### GET /api/product/check-availability

**Query parameters:** `productId`, `start` (DateTime), `end` (DateTime)

**Response:** `200 OK` + `bool` (true if available)

---

## Orders (`/api/order`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/` | No | Get all orders (admin-style) |
| GET | `/{id}` | No | Get order by ID |
| GET | `user/{userId}` | No | Get orders for user |
| POST | `/` | No | Create order |
| PUT | `/{orderId}/status` | No | Update order status |
| PUT | `/{orderId}/delivered` | No | Mark order as delivered |
| GET | `occupied-dates/{productId}` | No | Get occupied dates for product |

### POST /api/order

**Body:** `OrderCreateDTO`

| Field | Type | Required |
|-------|------|----------|
| UserId | int | Yes |
| OrderItems | List\<OrderItemCreateDTO\> | Yes |

**OrderItemCreateDTO:** `ProductId`, `StartDate?`, `EndDate?`

**Response:** `201 Created` + `OrderDTO`; `409 Conflict` if product unavailable; `400 Bad Request` for validation errors

### GET /api/order/occupied-dates/{productId}

**Query parameters:** `month` (1–12), `year`

**Response:** `OccupiedDatesResponseDTO` (ProductId, Month, Year, OccupiedDates: string[])

---

## Categories (`/api/category`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/` | No | Get all categories |
| GET | `/{id}` | No | Get category by ID |
| POST | `/` | No | Create category |
| PUT | `/{id}` | No | Update category |
| DELETE | `/{id}` | No | Delete category |

### POST /api/category

**Body:** `CategoryCreateDTO` (CategoryName, Description)

**Response:** `201 Created` + `CategoryDTO`

---

## Product Images (`/api/productimage`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/{id}` | No | Get image by ID |
| GET | `productImage/{productId}` | No | Get all images for product |
| POST | `/` | No | Add image (URL) |
| POST | `upload` | No | Upload image file (multipart/form-data) |
| PUT | `/{imageId}` | No | Update image |
| DELETE | `/{id}` | No | Delete image |

### POST /api/productimage/upload

**Body:** `multipart/form-data` with `file` (IFormFile)

**Response:** `200 OK` + `string` (relative URL, e.g. `/images/{guid}.ext`)

---

## Property Inquiries (`/api/propertyinquiry`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/` | No | Get all inquiries |
| GET | `/{id}` | No | Get inquiry by ID |
| GET | `owner/{ownerId}` | No | Get inquiries for owner |
| GET | `user/{userId}` | No | Get inquiries for user |
| POST | `/` | No | Create inquiry |
| PUT | `/{id}/status` | No | Update inquiry status |
| DELETE | `/{id}` | No | Delete inquiry |

### POST /api/propertyinquiry

**Body:** `PropertyInquiryCreateDTO`

| Field | Type | Required |
|-------|------|----------|
| ProductId | int | Yes |
| UserId | int | Yes |
| OwnerId | int | Yes |
| Name | string | Yes | Max 100 |
| Phone | string | Yes | Max 20 |
| Email | string | Yes | Max 100 |
| Message | string | No | |

**Response:** `201 Created` + `PropertyInquiryDTO`

---

## Admin (`/api/admin`)

**All endpoints require `IsAdmin: true` header except `POST /api/admin/inquiry`.**

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `users` | Admin | Get all users |
| GET | `products` | Admin | Get all products |
| GET | `orders` | Admin | Get all orders |
| GET | `statistics` | Admin | Get admin statistics |
| GET | `inquiries` | Admin | Get admin inquiries |
| GET | `inquiry/{id}` | Admin | Get admin inquiry by ID |
| POST | `inquiry` | **No** | Create admin/contact inquiry |
| PUT | `inquiry/{id}/status` | Admin | Update inquiry status |
| DELETE | `user/{id}` | Admin | Delete user |
| DELETE | `product/{id}` | Admin | Delete product |
| DELETE | `order/{id}` | Admin | Delete order |
| DELETE | `inquiry/{id}` | Admin | Delete admin inquiry |

### POST /api/admin/inquiry (Public)

**Body:** `AdminInquiryCreateDTO`

| Field | Type | Required |
|-------|------|----------|
| UserId | int | No |
| Name | string | Yes |
| Email | string | Yes |
| Phone | string | Yes |
| Subject | string | Yes |
| Message | string | No |

**Response:** `201 Created` + `AdminInquiryDTO`. Sends email to admin recipient.

---

## Password (`/api/password`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| POST | `/` | No | Check password strength |

**Body:** Raw string (password)

**Response:** `CheckPassword` (password, strength 0–4 via zxcvbn)

---

## Ratings (`/api/rating`)

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `all` | No | Get all request ratings (analytics) |

**Response:** List of `Rating` (Host, Method, Path, Referer, UserAgent, RecordDate)

---

## Error Responses

| Status | Format | When |
|--------|--------|------|
| 400 | `{ message, details? }` | Validation, bad request |
| 403 | `"Access denied. Admin privileges required."` | Admin route without IsAdmin |
| 404 | — | Resource not found |
| 409 | `{ message }` | Order conflict (product unavailable) |
| 500 | `{ statusCode, message, errorDetails }` | Unhandled exception |

---

*Last updated: March 2026*
