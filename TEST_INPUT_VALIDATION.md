# Input Validation Testing Guide

## How to Test Input Validation

### Test 1: Normal Legal Questions (Should Work ✅)
Open your browser at `http://localhost:8000` and try these:

1. **Valid question**: "What are the legal requirements for a contract?"
2. **Valid question**: "Explain Section 420 of IPC"
3. **Valid question**: "What is the difference between civil and criminal law?"

**Expected**: All should work normally and get responses.

---

### Test 2: SQL Injection Attempts (Should Block ❌)
Try sending these messages:

1. `SELECT * FROM users`
2. `DROP TABLE messages`
3. `INSERT INTO chats VALUES ('test')`
4. `UPDATE users SET email='hacker@test.com'`
5. `DELETE FROM sessions WHERE user_id='123'`

**Expected Error**: "Code snippets are not allowed. Please ask in natural language."

---

### Test 3: Python Code (Should Block ❌)
Try these:

1. `import os`
2. `from datetime import datetime`
3. `def hack_system():`
4. `import requests`

**Expected Error**: "Code snippets are not allowed. Please ask in natural language."

---

### Test 4: JavaScript Code (Should Block ❌)
Try these:

1. `function stealData() { return true; }`
2. `const token = "abc123"`
3. `let user = {name: "hacker"}`
4. `var password = "secret"`

**Expected Error**: "Code snippets are not allowed. Please ask in natural language."

---

### Test 5: HTML/Script Tags (Should Block ❌)
Try these:

1. `<script>alert('XSS')</script>`
2. `<iframe src="http://evil.com"></iframe>`
3. `<object data="malware.swf"></object>`
4. `<embed src="virus.exe">`

**Expected Error**: "HTML tags and scripts are not allowed"

---

### Test 6: Excessive Special Characters (Should Block ❌)
Try these:

1. `!@#$%^&*()_+{}|:"<>?~`
2. `$$$$$$$$$$$$$$$$$$$$$$$$`
3. `;;;;;;;;;;;;;;;;;;;;;;;`

**Expected Error**: "Too many special characters. Please use natural language."

---

### Test 7: Empty Input (Should Block ❌)
Try these:

1. Send empty message (just spaces)
2. Send blank message

**Expected Error**: "message cannot be empty"

---

### Test 8: Too Long Input (Should Block ❌)
Try sending a message with more than 5000 characters.

**Expected Error**: "message exceeds maximum length of 5000 characters"

---

### Test 9: Chat Name Validation (Should Block ❌)
Try creating or renaming a chat with:

1. `<script>alert('test')</script>`
2. `SELECT * FROM chats`
3. A name with 150 characters (over 100 limit)

**Expected Error**: Similar validation errors as above

---

## Quick Test Script

You can also test using curl commands:

```bash
# Test SQL injection (should fail)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -b "session_token=YOUR_TOKEN" \
  -d '{"message": "SELECT * FROM users", "session_id": "test"}'

# Test normal question (should work)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -b "session_token=YOUR_TOKEN" \
  -d '{"message": "What is contract law?", "session_id": "test"}'

# Test script tag (should fail)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -b "session_token=YOUR_TOKEN" \
  -d '{"message": "<script>alert(1)</script>", "session_id": "test"}'
```

---

## How to Get Your Session Token for curl Tests

1. Open browser DevTools (F12)
2. Go to Application/Storage → Cookies
3. Find `session_token` cookie
4. Copy its value
5. Replace `YOUR_TOKEN` in the curl commands above

---

## Expected Results Summary

| Test Type | Input Example | Expected Result |
|-----------|---------------|-----------------|
| Normal text | "What is contract law?" | ✅ Works |
| SQL code | "SELECT * FROM users" | ❌ Blocked |
| Python code | "import os" | ❌ Blocked |
| JavaScript | "function test() {}" | ❌ Blocked |
| HTML tags | "<script>alert(1)</script>" | ❌ Blocked |
| Special chars | "!@#$%^&*()" (30%+) | ❌ Blocked |
| Empty input | "" or "   " | ❌ Blocked |
| Too long | 5001+ characters | ❌ Blocked |

---

## Testing in Browser (Easiest Method)

1. **Start your app**: `python app.py`
2. **Login** at `http://localhost:8000`
3. **Open browser console** (F12 → Console tab)
4. **Try each test** by typing in the chat input
5. **Watch for error messages** in red at the top of the chat

The validation happens instantly when you send a message!
