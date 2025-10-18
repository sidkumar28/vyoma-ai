# Google OAuth Setup Guide

## Step 1: Create OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Select your project (or create a new one)
3. Navigate to **APIs & Services** → **Credentials**
4. Click **Create Credentials** → **OAuth client ID**
5. If prompted, configure the OAuth consent screen:
   - User Type: **External**
   - App name: **Vyoma AI**
   - User support email: Your email
   - Developer contact: Your email
   - Click **Save and Continue**
   - Scopes: Click **Save and Continue** (we'll add scopes in code)
   - Test users: Add your email for testing
   - Click **Save and Continue**

6. Create OAuth Client ID:
   - Application type: **Web application**
   - Name: **Vyoma AI Web Client**
   - Authorized redirect URIs: Add `http://localhost:8000/auth/callback`
   - Click **Create**

7. Copy the **Client ID** and **Client Secret**

## Step 2: Update .env File

Add these lines to `rag_agent/.env`:

```env
GOOGLE_CLIENT_ID="your-client-id-here.apps.googleusercontent.com"
GOOGLE_CLIENT_SECRET="your-client-secret-here"
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Run the Application

```bash
python app.py
```

## Step 5: Test Login

1. Go to `http://localhost:8000/login`
2. Click "Continue with Google"
3. Sign in with your Google account
4. Grant permissions
5. You'll be redirected back to the app

## Production Setup

For production, update the redirect URI to your production domain:

1. In Google Cloud Console, add: `https://yourdomain.com/auth/callback`
2. Update `REDIRECT_URI` in `app.py` to match

## Troubleshooting

**Error: "redirect_uri_mismatch"**
- Make sure the redirect URI in Google Console exactly matches `http://localhost:8000/auth/callback`

**Error: "OAuth not configured"**
- Check that GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET are in `rag_agent/.env`

**Error: "Access blocked"**
- Add your email as a test user in OAuth consent screen
- Or publish the app (for production)
