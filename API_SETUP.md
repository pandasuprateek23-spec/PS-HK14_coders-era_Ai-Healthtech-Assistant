# API Configuration Guide

## Problem: "Failed to Connect API"

This error occurs when the OpenAI API key is not properly configured.

## Solution: Configure Your OpenAI API Key

### Step 1: Get an OpenAI API Key
1. Go to: https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the generated key (starts with `sk-`)

### Step 2: Add the API Key to .env File
1. Open the `.env` file in the project root directory
2. Replace the empty value:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```
3. Example:
   ```
   OPENAI_API_KEY=sk-proj-abc123xyz789...
   ```

### Step 3: Restart the Application
- Windows: Run `start.bat`
- Mac/Linux: Run `./start.sh`

## Verify Configuration

Check if the API is connected by visiting:
```
http://localhost:5000/health
```

Look for:
```json
{
  "api_status": "connected"
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `api_status: "not_configured"` | API key is empty or invalid - see Step 2 above |
| `Connection refused` | Server is not running - run `start.bat` or `start.sh` |
| `Invalid API key` | The key is invalid or revoked - get a new one from OpenAI |

## Important Notes

- Keep your API key **private** - never commit it to git
- The `.env` file is already in `.gitignore` for security
- API keys have associated costs - monitor usage on OpenAI dashboard
- Different OpenAI models have different pricing

## Using Demo Mode

If you don't have an OpenAI API key yet, the system will run in **demo mode** which provides example responses. However, full functionality requires a valid API key.
