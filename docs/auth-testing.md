# Trying the login flow by hand

Prerequisites: two users created in Supabase (Authentication, Users), the Supabase URL in `.env`,
and the tenants created with `bootstrap_tenant`.

## Get an access token (PowerShell)

Use your project's URL and its **publishable** key (Project Settings, API Keys). The publishable
key is designed to be public; never use the secret key here.

```
$url = "https://YOUR_REF.supabase.co"
$key = "YOUR_PUBLISHABLE_KEY"
$body = @{ email = "user1@example.com"; password = "their-password" } | ConvertTo-Json
$r = Invoke-RestMethod -Method Post -Uri "$url/auth/v1/token?grant_type=password" -Headers @{ apikey = $key } -ContentType "application/json" -Body $body
$token = $r.access_token
```

## Call the API

```
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/me/" -Headers @{ Authorization = "Bearer $token" } | ConvertTo-Json -Depth 6
```

With several tenants, select one:

```
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/me/" -Headers @{ Authorization = "Bearer $token"; "X-Tenant-ID" = "TENANT_UUID" } | ConvertTo-Json -Depth 6
```

Tokens last about an hour; repeat the first step when one expires.
