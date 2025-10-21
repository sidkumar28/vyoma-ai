# Test CORS Protection - Manual Guide

## Test 1: Check CORS Headers (Development)

1. Start app: `python app.py`
2. Open browser to `http://localhost:8000`
3. Press F12 → Network tab
4. Refresh page
5. Click any request → Headers

**Expected Response Headers:**
```
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true
```

## Test 2: Cross-Origin Request (Should Work in Dev)

1. Go to any other website (e.g., `https://example.com`)
2. Open Console (F12)
3. Run this:

```javascript
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(d => console.log('✅ Success:', d))
  .catch(e => console.log('❌ Blocked:', e));
```

**Expected in Development:**
- ✅ Success (CORS allows all origins)

## Test 3: Credentialed Request from Same Origin

1. Go to `http://localhost:8000`
2. Login
3. Open Console
4. Run:

```javascript
fetch('/chats', {
  credentials: 'include'
})
  .then(r => r.json())
  .then(d => console.log('✅ Chats:', d))
  .catch(e => console.log('❌ Error:', e));
```

**Expected:**
- ✅ Returns your chats (cookies sent)

## Test 4: Production Mode (Strict CORS)

1. Update `.env`:
```bash
ENV=production
ALLOWED_ORIGINS=http://localhost:8000
```

2. Restart app
3. Go to different site (e.g., `https://example.com`)
4. Open Console
5. Run:

```javascript
fetch('http://localhost:8000/health')
  .then(r => console.log('✅ Success'))
  .catch(e => console.log('❌ Blocked:', e));
```

**Expected in Production:**
- ❌ CORS error: "No 'Access-Control-Allow-Origin' header"

## Test 5: Check Allowed Origin in Production

1. With `ENV=production` and `ALLOWED_ORIGINS=http://localhost:8000`
2. Go to `http://localhost:8000`
3. Open Console
4. Run:

```javascript
fetch('/health')
  .then(r => r.json())
  .then(d => console.log('✅ Allowed:', d))
  .catch(e => console.log('❌ Blocked:', e));
```

**Expected:**
- ✅ Success (same origin as allowed)

## Test 6: Preflight Request

1. Open Network tab
2. Make a POST request from console:

```javascript
fetch('/chats', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  credentials: 'include',
  body: JSON.stringify({name: 'Test', session_id: 'test'})
});
```

3. Look for OPTIONS request in Network tab

**Expected:**
- OPTIONS request with status 200
- Headers include:
  - `Access-Control-Allow-Methods: GET, POST, PUT, DELETE`
  - `Access-Control-Allow-Headers: *`
  - `Access-Control-Max-Age: 3600`

## Quick Verification Checklist

### Development Mode:
- [ ] `Access-Control-Allow-Origin: *` in response
- [ ] Cross-origin requests work
- [ ] Credentials work from same origin

### Production Mode:
- [ ] `Access-Control-Allow-Origin: http://localhost:8000` (or your domain)
- [ ] Cross-origin requests blocked
- [ ] Same-origin requests work
- [ ] Credentials work

## Common Issues

### Issue: "CORS error" in development
**Fix:** Check `ENV=development` in .env

### Issue: "Credentials not allowed" error
**Fix:** Ensure `allow_credentials=True` and explicit origins in production

### Issue: Preflight fails
**Fix:** Check allowed methods include your HTTP method

## Configuration Examples

### Development:
```bash
ENV=development
# CORS allows all origins (*)
```

### Production (Single Domain):
```bash
ENV=production
ALLOWED_ORIGINS=https://yourdomain.com
```

### Production (Multiple Domains):
```bash
ENV=production
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com,https://app.yourdomain.com
```

---

**Status:** CORS properly configured ✅  
**Development:** Allows all origins  
**Production:** Restricts to ALLOWED_ORIGINS
