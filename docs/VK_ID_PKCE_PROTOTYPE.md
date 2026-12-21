# VK ID PKCE prototype (isolated)

This prototype is intentionally separate from the active WebView sign-in flow.

## Current behavior
- Creates a random PKCE `code_verifier` and `state`.
- Calculates an S256 `code_challenge`.
- Builds an authorization URL for app ID `54943948`.
- Validates the exact candidate Android redirect URI and checks `state`.
- Requires both `code` and `device_id` in the callback.
- Never logs or persists authorization values.

## Explicit limitations
- It does not launch a browser or register an Android intent filter.
- It does not exchange the authorization code for tokens.
- It does not call VK API methods.
- VK's official Android SDK currently documents a protected client key. A third-party PKCE implementation is not proof that VK accepts a public Android client without that key.
- The callback URI is a candidate taken from third-party package documentation, not yet confirmed for this exact app in VK's official console.

Do not connect this prototype to the main login flow until VK confirms the public-client token exchange contract. The next validation must establish whether `POST https://id.vk.ru/oauth2/auth` accepts authorization-code exchange without `client_secret` for this Android app.
