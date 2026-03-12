# Security Considerations

Current security posture of the Real Estate Backend API and recommendations for improvement.

---

## Current State

### Authentication

| Aspect | Status | Notes |
|--------|--------|-------|
| Token-based auth | ❌ | No JWT or session tokens |
| Password hashing | ⚠️ | Verify in `UsersRepository.LoginUser` – may be plain comparison |
| Password strength | ✅ | Zxcvbn validation (strength ≥ 2) on registration/update |
| Admin role | ⚠️ | Header-based (`IsAdmin: true`); easily spoofed by client |

### Authorization

| Aspect | Status | Notes |
|--------|--------|-------|
| Admin routes | ⚠️ | Protected by middleware; relies on client-supplied header |
| Resource ownership | ❌ | No checks (e.g., any user can update/delete any product) |
| Per-endpoint roles | ❌ | Binary admin/non-admin only |

### Data Protection

| Aspect | Status | Notes |
|--------|--------|-------|
| HTTPS | ✅ | Supported in launch profiles |
| CORS | ✅ | Restricted to `http://localhost:4200` (update for production) |
| Secrets in config | ❌ | Email passwords and connection strings in `appsettings.json` |
| SQL injection | ✅ | EF Core parameterized queries |

### Logging & Monitoring

| Aspect | Status | Notes |
|--------|--------|-------|
| Error logging | ✅ | NLog file + email |
| Request logging | ✅ | RatingMiddleware logs all requests |
| Sensitive data in logs | ⚠️ | Review `nlog.config` layout (e.g., request body) |
| Audit trail | ❌ | No explicit audit for data changes |

---

## Critical Risks

### 1. Admin Header Spoofing

**Risk:** Any client can send `IsAdmin: true` and access admin endpoints.

**Mitigation:**
- Implement server-side sessions or JWT with signed claims.
- Store `IsAdmin` in token/session, not as a client-controlled header.
- Validate token/session on each admin request.

### 2. Credentials in Configuration

**Risk:** `appsettings.json` and `nlog.config` contain email passwords and connection strings. If committed, they are exposed.

**Mitigation:**
- Use User Secrets for local development.
- Use environment variables or Azure Key Vault in production.
- Add `appsettings.json` (or sensitive sections) to `.gitignore` if needed; never commit secrets.

### 3. Password Storage and Comparison

**Risk:** If passwords are stored or compared in plain text, they are exposed on breach.

**Mitigation:**
- Hash passwords with bcrypt, Argon2, or ASP.NET Core Identity’s PasswordHasher.
- Never compare plain passwords; verify using hash comparison.
- Audit `UsersRepository` and `UsersServices` for current implementation.

### 4. No Resource Ownership Checks

**Risk:** Any authenticated (or even unauthenticated) user can modify or delete products, orders, and inquiries belonging to others.

**Mitigation:**
- Add ownership checks in services: e.g., only product owner can update/delete product.
- Tie resources to `UserId` and validate `UserId` from token/session.

---

## Recommendations

### Short Term

1. **Externalize secrets:** Move connection strings and email passwords to User Secrets (dev) and environment variables (prod).
2. **Audit password handling:** Confirm hashing algorithm; fix if plain text.
3. **Tighten CORS:** Restrict to known frontend origins in production.
4. **Review log content:** Ensure request bodies and other sensitive data are not logged.

### Medium Term

1. **Implement JWT or cookies:** Replace `IsAdmin` header with signed tokens.
2. **Add resource authorization:** Verify ownership before update/delete.
3. **Rate limiting:** Add middleware to limit requests per IP/user.
4. **Input validation:** Use DataAnnotations or FluentValidation on DTOs.

### Long Term

1. **ASP.NET Core Identity:** For full auth (registration, login, roles, claims).
2. **API versioning:** For backward compatibility.
3. **Audit logging:** Record who changed what and when.

---

## Security Checklist for Deployment

- [ ] All secrets moved out of config files.
- [ ] HTTPS enforced in production.
- [ ] CORS restricted to production frontend URLs.
- [ ] Passwords hashed with a strong algorithm.
- [ ] Admin access validated via server-side auth (not client header).
- [ ] Swagger disabled in production.
- [ ] Log levels appropriate (e.g., no Debug in production).
- [ ] Database connection uses least-privilege account.
- [ ] Dependencies scanned for known vulnerabilities (`dotnet list package --vulnerable`).

---

*Last updated: March 2026*
