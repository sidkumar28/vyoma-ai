# Test HTTPS Enforcement

## What Was Implemented

✅ **HTTPS redirect middleware** - Redirects HTTP → HTTPS in production  
✅ **Security headers** - X-Frame-Options, X-Content-Type-Options, HSTS  
✅ **Secure cookies** - HttpOnly, Secure flag (production only)  
✅ **Environment-based config** - Works in dev and production  

## How to Test

### Test 1: Development Mode (Current)

1. Make sure `.env` has:
```bash
ENV=development
```

2. Start app:
```bash
python app.py
```

3. Open browser: `http://localhost:8000`

**Expected:**
- ✅ Works on HTTP
- ✅ No HTTPS redirect
- ✅ Cookies work without Secure flag
- ✅ Security headers present (except HSTS)

### Test 2: Check Security Headers

1. Open browser to `http://localhost:8000`
2. Press F12 → Network tab
3. Refresh page
4. Click first request → Headers

**Expected Response Headers:**
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
```

**NOT expected in development:**
```
Strict-Transport-Security (only in production)
```

### Test 3: Check Secure Cookie

1. Login to the app
2. F12 → Application → Cookies
3. Find `session_token`

**Expected in Development:**
- HttpOnly: ✓
- Secure: ✗ (disabled for HTTP)
- SameSite: Strict

**Expected in Production:**
- HttpOnly: ✓
- Secure: ✓ (requires HTTPS)
- SameSite: Strict

### Test 4: Production Mode (When Deployed)

1. Update `.env`:
```bash
ENV=production
BASE_URL=https://yourdomain.com
```

2. Deploy behind HTTPS proxy (Nginx/Cloudflare)

3. Try accessing: `http://yourdomain.com`

**Expected:**
- ✅ Redirects to `https://yourdomain.com`
- ✅ HSTS header present
- ✅ Secure cookies enabled

## Quick Verification

Run this in browser console on `http://localhost:8000`:

```javascript
// Check if running in development
fetch('/health')
  .then(r => r.headers.get('strict-transport-security'))
  .then(hsts => console.log('HSTS:', hsts || 'Not set (development mode)'));
```

**Expected:** `HSTS: Not set (development mode)`

## Configuration

### Development (.env)
```bash
ENV=development
BASE_URL=http://localhost:8000
```

### Production (.env)
```bash
ENV=production
BASE_URL=https://yourdomain.com
```

## What Happens in Each Mode

| Feature | Development | Production |
|---------|------------|------------|
| HTTPS Redirect | ❌ Disabled | ✅ Enabled |
| Secure Cookies | ❌ Disabled | ✅ Enabled |
| HSTS Header | ❌ Not sent | ✅ Sent |
| Other Headers | ✅ Sent | ✅ Sent |

## Next Steps

1. ✅ HTTPS enforcement implemented
2. ⏭️ Test in development (current)
3. ⏭️ Deploy to production with HTTPS
4. ⏭️ Verify HTTPS redirect works
5. ⏭️ Move to next security feature

---

**Status:** ✅ HTTPS Enforcement Implemented  
**Works in:** Development (HTTP) and Production (HTTPS)  
**Breaking Changes:** None (backward compatible)
