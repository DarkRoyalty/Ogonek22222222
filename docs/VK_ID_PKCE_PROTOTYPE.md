# VK ID PKCE prototype

This module follows the request construction and authorization-code exchange shape in VKCOM/vkid-web-sdk:
- authorize URL: `https://id.vk.ru/authorize`
- token exchange: `POST https://id.vk.ru/oauth2/auth`
- PKCE S256, `state`, `device_id`, and exact Android redirect URI
- exchange parameters: `grant_type=authorization_code`, `redirect_uri`, `client_id`, `code_verifier`, `state`, `device_id`; authorization code is form-encoded in the POST body
- no `client_secret` is sent by this public-client exchange implementation

## Safety and integration boundaries
- The prototype does not change the existing WebView login route.
- Do not treat VK ID tokens as proof that every VK API method is available; VK ID user-info endpoints and VK API methods have separate authorization requirements.
- Tokens, refresh token, and device ID are stored encrypted with Android Keystore by `VkSessionStore`.
- Never log authorization codes, verifiers, access tokens, refresh tokens, or device IDs.
- The candidate Android redirect is `vk54943948://vk.ru/blank.html`, matching the Android URI documented by the third-party Dart package. Confirm actual acceptance in a real VK ID authorization attempt before making this the primary login flow.
- Network exchange has not been executed against VK. Build and unit tests have not been run in this change.
