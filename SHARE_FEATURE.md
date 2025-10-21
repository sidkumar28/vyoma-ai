# Chat Sharing Feature - Implementation Guide

## Overview
The chat sharing feature allows users to generate shareable links for their conversations. Anyone with the link can view the conversation without authentication.

## How It Works

### Development Environment
- Share links use: `http://localhost:8000/shared/{share_id}`
- Automatically configured when `BASE_URL` is not set

### Production Environment
- Share links use: `https://yourdomain.com/shared/{share_id}`
- Configured via `BASE_URL` environment variable

## Configuration

### Environment Variable
Add to your `.env` file:

```bash
# Development
BASE_URL="http://localhost:8000"

# Production
BASE_URL="https://yourdomain.com"
```

### Important Notes
1. **Always set BASE_URL in production** - Without it, share links will default to localhost
2. **Update OAuth redirect URI** - When changing BASE_URL, also update your Google OAuth redirect URI to match
3. **No link expiration** - Shared links never expire and remain accessible indefinitely
4. **Public access** - Anyone with the link can view the conversation (no authentication required)

## Database Schema

### shared_chats Collection
```javascript
{
  "_id": "unique-share-id",        // 16-character URL-safe token
  "chat_id": "original-chat-id",   // Reference to the original chat
  "user_id": "owner-user-id",      // User who created the share
  "created_at": "ISO-timestamp"    // When the share was created
}
```

## API Endpoints

### POST /chats/{chat_id}/share
Generate a share link for a chat.

**Authentication**: Required (token parameter)

**Response**:
```json
{
  "share_url": "https://yourdomain.com/shared/abc123...",
  "share_id": "abc123..."
}
```

### GET /shared/{share_id}
View a shared chat (HTML page).

**Authentication**: Not required

**Returns**: HTML page with the conversation

### GET /api/shared/{share_id}/messages
Get messages for a shared chat (API endpoint).

**Authentication**: Not required

**Response**:
```json
{
  "chat_name": "Chat Title",
  "messages": [
    {
      "role": "user",
      "content": "Message text",
      "timestamp": "ISO-timestamp"
    }
  ]
}
```

## Security Considerations

1. **Share IDs are cryptographically secure** - Generated using `secrets.token_urlsafe(16)`
2. **No authentication required** - By design, for easy sharing
3. **Read-only access** - Recipients cannot modify or delete conversations
4. **No expiration** - Links remain valid indefinitely (consider adding expiration in future)

## Future Enhancements

Consider implementing:
- Link expiration dates
- Password-protected shares
- Share analytics (view counts)
- Ability to revoke/delete shares
- Share permissions (view-only vs. download)
