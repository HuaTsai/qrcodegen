## System Requirements

Build a dynamic QR code system where:

- [x] Users submit a long URL and get back a short URL token + QR code image
- [x] The QR code encodes a short URL that redirects (302) to the original URL via your server
- [/] Users can modify the target URL after QR code creation
- [x] Users can delete a QR code (soft delete)
- [ ] Users can optionally set an expiration timestamp on create or update
- [x] Deleted or expired links return appropriate HTTP status codes
- [ ] URL validation: format check, normalization, malicious URL blocking

## Design Questions

Answer these before you start coding:

1. **Static vs Dynamic QR Code:** Why does this system use dynamic QR codes (encode short URL) instead of static (encode original URL directly)? When would you choose static instead?

2. **Token Generation:** How will you generate short URL tokens? What happens when two different URLs produce the same token? How does collision probability change as the number of tokens grows?

3. **Redirect Strategy:** Why 302 (temporary) instead of 301 (permanent)? What are the trade-offs for analytics, URL modification, and latency?

4. **URL Normalization:** What normalization rules do you need? Why is `http://Example.com/` and `https://example.com` potentially the same URL?

5. **Error Semantics:** What should happen when someone scans a deleted link vs a non-existent link? Should the HTTP status codes be different?

