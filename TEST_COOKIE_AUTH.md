# Test Cookie-Based Authentication

## ✅ What Was Implemented

1. **`get_current_user` dependency** - Reads session from cookie
2. **All protected endpoints** - Now use `Depends(get_current_user)`
3. **Removed `USER_ID` constant** - Uses actual user ID from auth
4. **Frontend updated** - All fetch calls use `credentials: 'include'`
5. **Ownership verification** - Users can only access their own data

## How to Test

### Test 1: Login and Check Cookie

1. Start app: `python app.py`
2. Go to: `http://localhost:8000`
3. Login with Google
4. Open DevTools (F12) → Application → Cookies
5. Check `session_token` cookie exists

**Expected:**
- ✅ Cookie name: `session_token`
- ✅ HttpOnly: checked
- ✅ SameSite: Strict
- ✅ No token in URL

### Test 2: Create Chat (Authenticated)

1. After login, create a new chat
2. Open DevTools → Network tab
3. Find the `/chats` POST request
4. Check Request Headers

**Expected:**
- ✅ Cookie header present with `session_token`
- ✅ No `?token=` in URL
- ✅ Chat created successfully

### Test 3: Access Without Cookie (Should Fail)

1. Open DevTools → Application → Cookies
2. Delete `session_token` cookie
3. Try to create a chat or send message

**Expected:**
- ❌ Request fails with 401 Unauthorized
- ✅ Redirected to login page

### Test 4: Logout

1. Login again
2. Click logout button
3. Check cookies

**Expected:**
- ✅ `session_token` cookie deleted
- ✅ Redirected to login page
- ✅ Cannot access protected pages

### Test 5: Ownership Verification

1. Login as User A
2. Create a chat, note the chat_id
3. Logout
4. Login as User B
5. Try to access User A's chat via console:

```javascript
fetch('/chats/USER_A_CHAT_ID/messages', {
  credentials: 'include'
}).then(r => console.log('Status:', r.status));
```

**Expected:**
- ❌ Status: 404 (Not Found)
- ✅ User B cannot access User A's chat

## Quick Verification Checklist

- [ ] Login works and sets cookie
- [ ] No tokens in URL
- [ ] Can create chats
- [ ] Can send messages
- [ ] Can view chat history
- [ ] Logout deletes cookie
- [ ] Cannot access without cookie
- [ ] Cannot access other users' chats

## What Changed

### Backend Changes:
```python
# OLD
@app.post("/chats")
async def create_chat(chat: Chat, token: str):
    user = users_collection.find_one({"session_token": token})

# NEW
@app.post("/chats")
async def create_chat(chat: Chat, user: dict = Depends(get_current_user)):
    # user is automatically validated
```

### Frontend Changes:
```javascript
// OLD
fetch('/chats?token=' + token)

// NEW
fetch('/chats', {
  credentials: 'include'
})
```

## Benefits

✅ **More Secure** - Tokens not exposed in URLs  
✅ **HttpOnly Cookies** - JavaScript cannot access tokens  
✅ **Automatic Auth** - No manual token management  
✅ **Ownership Control** - Users can only access their data  
✅ **Cleaner URLs** - No `?token=xxx` parameters  

## Common Issues

### Issue: "Unauthorized" after login
**Fix:** Clear browser cookies and login again

### Issue: Cookies not sent
**Fix:** Ensure `credentials: 'include'` in all fetch calls

### Issue: CORS errors
**Fix:** Backend and frontend must be on same origin or CORS configured

---

**Status:** ✅ Cookie-Based Auth Implemented  
**Security:** Improved (tokens not in URLs)  
**Ready for:** Next security feature
