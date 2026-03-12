# API Reference

Base URL: `https://localhost:5001/api`

## Authentication
Most endpoints require user authentication via custom headers:
- `IsAdmin: true` - Required for admin-only endpoints

## Users API

### Register User
```http
POST /api/users
Content-Type: application/json

{
  "fullName": "string",
  "email": "string",
  "password": "string",
  "phone": "string",
  "address": "string"
}
```
**Response**: `201 Created` with `UserProfileDTO`

### Login
```http
POST /api/users/login
Content-Type: application/json

{
  "email": "string",
  "password": "string"
}
```
**Response**: `200 OK` with `UserProfileDTO` (includes `IsAdmin` flag)

### Get All Users
```http
GET /api/users
```
**Response**: `200 OK` with `List<UserProfileDTO>`

### Get User by ID
```http
GET /api/users/{id}
```
**Response**: `200 OK` with `UserProfileDTO`

### Update User
```http
PUT /api/users/{id}
Content-Type: application/json

{
  "fullName": "string",
  "email": "string",
  "password": "string",
  "phone": "string",
  "address": "string"
}
```
**Response**: `200 OK` with updated `UserProfileDTO`

### Delete User
```http
DELETE /api/users/{id}
```
**Response**: `204 No Content`

## Products API

### Get Products (with filters)
```http
GET /api/product?categoryIds=1&categoryIds=2&title=villa&city=TelAviv&minPrice=1000&maxPrice=5000&rooms=3&beds=2&position=0&skip=10
```
**Query Parameters**:
- `categoryIds` (array): Filter by categories
- `title` (string): Search in title
- `city` (string): Filter by city
- `minPrice`, `maxPrice` (decimal): Price range
- `rooms`, `beds` (int): Property features
- `position` (int): Pagination offset
- `skip` (int): Items per page

**Response**: `200 OK` with `PageResponseDTO<ProductSummaryDTO>`

### Get Product by ID
```http
GET /api/product/{id}
```
**Response**: `200 OK` with `ProductDetailsDTO`

### Add Product
```http
POST /api/product
Content-Type: application/json

{
  "title": "string",
  "description": "string",
  "price": 0,
  "imageUrl": "string",
  "categoryId": 0,
  "city": "string",
  "rooms": 0,
  "beds": 0,
  "ownerId": 0,
  "transactionType": "Sale|Rent"
}
```
**Response**: `201 Created` with `ProductDetailsDTO`

### Update Product
```http
PUT /api/product/{id}
Content-Type: application/json

{
  "title": "string",
  "description": "string",
  "price": 0,
  "imageUrl": "string",
  "categoryId": 0,
  "city": "string",
  "rooms": 0,
  "beds": 0,
  "isAvailable": true,
  "transactionType": "Sale|Rent"
}
```
**Response**: `204 No Content`

### Delete Product
```http
DELETE /api/product/{id}
```
**Response**: `204 No Content`

### Get Products by Owner
```http
GET /api/product/owner/{ownerId}
```
**Response**: `200 OK` with `List<ProductSummaryDTO>`

### Check Availability
```http
GET /api/product/check-availability?productId=1&start=2024-01-01&end=2024-01-10
```
**Response**: `200 OK` with `boolean`

### Search Products
```http
GET /api/product/search?query=apartment
```
**Response**: `200 OK` with `List<ProductSummaryDTO>`

### Get Featured Products
```http
GET /api/product/featured?count=5
```
**Response**: `200 OK` with `List<ProductSummaryDTO>`

## Orders API

### Get Order by ID
```http
GET /api/order/{id}
```
**Response**: `200 OK` with `OrderDTO`

### Get Orders by User
```http
GET /api/order/user/{userId}
```
**Response**: `200 OK` with `List<OrderHistoryDTO>`

### Get All Orders (Admin)
```http
GET /api/order
Headers: IsAdmin: true
```
**Response**: `200 OK` with `List<OrderHistoryAdminDTO>`

### Create Order
```http
POST /api/order
Content-Type: application/json

{
  "userId": 0,
  "orderItems": [
    {
      "productId": 0,
      "quantity": 1,
      "startDate": "2024-01-01",
      "endDate": "2024-01-10"
    }
  ]
}
```
**Response**: `201 Created` with `OrderDTO`
**Error**: `409 Conflict` if dates unavailable

### Update Order Status (Admin)
```http
PUT /api/order/{orderId}/status
Headers: IsAdmin: true
Content-Type: application/json

{
  "status": "Pending|Confirmed|Cancelled|Completed"
}
```
**Response**: `200 OK` with `OrderDTO`

### Mark Order Delivered
```http
PUT /api/order/{orderId}/delivered
```
**Response**: `204 No Content`

### Get Occupied Dates
```http
GET /api/order/occupied-dates/{productId}?month=1&year=2024
```
**Response**: `200 OK` with `OccupiedDatesResponseDTO`

## Categories API

### Get All Categories
```http
GET /api/category
```
**Response**: `200 OK` with `List<CategoryDTO>`

### Get Category by ID
```http
GET /api/category/{id}
```
**Response**: `200 OK` with `CategoryDTO`

### Add Category (Admin)
```http
POST /api/category
Headers: IsAdmin: true
Content-Type: application/json

{
  "categoryName": "string",
  "description": "string"
}
```
**Response**: `201 Created` with `CategoryDTO`

### Update Category (Admin)
```http
PUT /api/category/{id}
Headers: IsAdmin: true
Content-Type: application/json

{
  "categoryName": "string",
  "description": "string"
}
```
**Response**: `204 No Content`

### Delete Category (Admin)
```http
DELETE /api/category/{id}
Headers: IsAdmin: true
```
**Response**: `204 No Content`

## Product Images API

### Get Images by Product
```http
GET /api/productimage/product/{productId}
```
**Response**: `200 OK` with `List<ProductImageDTO>`

### Add Image
```http
POST /api/productimage
Content-Type: application/json

{
  "productId": 0,
  "additionalImageUrl": "string"
}
```
**Response**: `201 Created` with `ProductImageDTO`

### Update Image
```http
PUT /api/productimage/{id}
Content-Type: application/json

{
  "additionalImageUrl": "string"
}
```
**Response**: `204 No Content`

### Delete Image
```http
DELETE /api/productimage/{id}
```
**Response**: `204 No Content`

## Property Inquiry API

### Create Inquiry
```http
POST /api/propertyinquiry
Content-Type: application/json

{
  "productId": 0,
  "userId": 0,
  "ownerId": 0,
  "name": "string",
  "phone": "string",
  "email": "string",
  "message": "string"
}
```
**Response**: `201 Created` with `PropertyInquiryDTO`
**Note**: Sends email to property owner

### Get Inquiries by Owner
```http
GET /api/propertyinquiry/owner/{ownerId}
```
**Response**: `200 OK` with `List<PropertyInquiryDTO>`

### Update Inquiry Status
```http
PUT /api/propertyinquiry/{id}/status
Content-Type: application/json

{
  "status": "New|InProgress|Resolved|Closed"
}
```
**Response**: `200 OK` with `PropertyInquiryDTO`

## Admin API

### Get Statistics (Admin)
```http
GET /api/admin/statistics
Headers: IsAdmin: true
```
**Response**: `200 OK` with `AdminStatisticsDTO`

### Create Admin Inquiry (Public)
```http
POST /api/admin/inquiry
Content-Type: application/json

{
  "userId": 0,
  "name": "string",
  "email": "string",
  "phone": "string",
  "subject": "string",
  "message": "string"
}
```
**Response**: `201 Created` with `AdminInquiryDTO`

### Get All Admin Inquiries (Admin)
```http
GET /api/admin/inquiries
Headers: IsAdmin: true
```
**Response**: `200 OK` with `List<AdminInquiryDTO>`

### Update Admin Inquiry Status (Admin)
```http
PUT /api/admin/inquiry/{id}/status
Headers: IsAdmin: true
Content-Type: application/json

{
  "status": "New|InProgress|Resolved|Closed"
}
```
**Response**: `200 OK` with `AdminInquiryDTO`

## Password Validation API

### Check Password Strength
```http
POST /api/password/check
Content-Type: application/json

{
  "password": "string"
}
```
**Response**: `200 OK` with password strength score

## Common Response Codes
- `200 OK` - Success
- `201 Created` - Resource created
- `204 No Content` - Success with no body
- `400 Bad Request` - Invalid input
- `403 Forbidden` - Admin access required
- `404 Not Found` - Resource not found
- `409 Conflict` - Business rule violation (e.g., dates unavailable)
- `500 Internal Server Error` - Server error

## Error Response Format
```json
{
  "statusCode": 500,
  "message": "Error description",
  "errorDetails": "Detailed error message"
}
```
