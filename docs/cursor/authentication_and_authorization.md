# Authentication and Authorization

How authentication and authorization work in the Real Estate Backend API.

---

## Overview

The API does **not** use JWT, OAuth, or bearer tokens. Instead:

1. **Login** returns `UserProfileDTO` with `IsAdmin`.
2. The **frontend** stores user state (e.g., in memory or local storage) and sends `IsAdmin: true` as an HTTP header for admin endpoints.
3. **AdminAuthorizationMiddleware** validates this header for `/api/admin/*` routes (except `POST /api/admin/inquiry`).

---

## Registration Flow

1. Client sends `POST /api/users` with `UserRegisterDTO` (FullName, Email, Password, Phone, Address).
2. `UsersServices.RegisterUser`:
   - Validates password strength via `IPasswordService.checkStrengthPassword` (zxcvbn).
   - Requires strength ≥ 2; throws if weaker.
   - Checks email is not already registered.
   - Maps to `User`, saves via `UsersRepository`.
3. Returns `UserProfileDTO` (UserId, FullName, Phone, Address, IsAdmin). **Password is never returned.**

---

## Login Flow

1. Client sends `POST /api/users/login` with `UserLoginDTO` (Email, Password).
2. `UsersServices.LoginUser`:
   - Calls `UsersRepository.LoginUser(email, password)`.
   - Compares plain password against stored value (see [Security Considerations](security_considerations.md)).
   - Returns `UserProfileDTO` or null (400 Bad Request).
3. Frontend stores user state and uses `IsAdmin` to decide when to send `IsAdmin: true`.

---

## Password Update Flow

1. Client sends `PUT /api/users/{id}` with `UserUpdateDTO`.
2. If `Password` is provided:
   - `OldPassword` is required.
   - Service verifies old password.
   - Validates new password strength (≥ 2).
   - Updates via repository.

---

## Password Strength Check

- **Endpoint:** `POST /api/password` with raw string body.
- **Purpose:** Client-side strength feedback before registration/update.
- **Library:** Zxcvbn (strength 0–4).
- **Response:** `CheckPassword { password, strength }`.
- No persistence; used only for validation feedback.

---

## Admin Authorization

### Middleware Logic

`AdminAuthorizationMiddleware` runs for every request:

1. If path does **not** start with `/api/admin` → pass through.
2. If path is `POST /api/admin/inquiry` → pass through (public contact form).
3. Otherwise, check `IsAdmin` header:
   - If `IsAdmin: true` → pass through.
   - Otherwise → `403 Forbidden` with message: "Access denied. Admin privileges required."

### Required Header

```
IsAdmin: true
```

The frontend must send this header for all admin endpoints except `POST /api/admin/inquiry`.

### Admin Endpoints

All under `/api/admin`:

- GET users, products, orders, inquiries, statistics
- DELETE user, product, order, inquiry
- PUT inquiry status

**Exception:** `POST /api/admin/inquiry` is public (contact form).

---

## Current Limitations

| Area | Status |
|------|--------|
| Session / token | None; stateless, header-based |
| Password hashing | Plain comparison in repository (see security doc) |
| Role granularity | Binary: admin vs non-admin |
| Per-resource auth | No ownership checks (e.g., any user can update any product) |
| Rate limiting | None |
| CSRF | Not applicable for API (stateless) |

---

## Frontend Integration

1. **After login:** Store `UserProfileDTO` (e.g., in service or NgRx).
2. **For admin requests:** Add header `IsAdmin: true` when `user?.IsAdmin === true`.
3. **Logout:** Clear stored user; stop sending `IsAdmin` header.
4. **Guards:** Use Angular `adminGuard` to protect admin routes; redirect to login if not admin.

---

*Last updated: March 2026*
