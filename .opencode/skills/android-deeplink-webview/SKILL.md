---
name: android-deeplink-webview
description: Test deep links, Android App Links (assetlinks.json) and WebView configuration for open redirect, token/credential leakage, JavaScript-bridge abuse, local file access and arbitrary URL loading, driving everything from adb on a non-rooted device. Use after manifest-audit with its deeplink worklist.
---
# Deep links + WebView

Read `offsec-android-hub` first. Input: `deeplinks[]` + WebView classes from manifest/jadx. Device needed.
Logs → `logs/W<n>.log`.

## Checklist
- [ ] W1 Fire each deep link
- [ ] W2 App Links verification (assetlinks.json)
- [ ] W3 Parameter reflection → WebView
- [ ] W4 WebView settings review (static)
- [ ] W5 JS bridge (`addJavascriptInterface`) test
- [ ] W6 File/content URL loading in WebView
- [ ] W7 Token/credential leak via redirect
- [ ] W8 Classify + report

## W1 — Fire deep links
`adb -s S shell am start -a android.intent.action.VIEW -d "<scheme>://<host>/<path>?<params>" <pkg>`.
Watch which activity handles it and what it does with the params. Enumerate every filter from manifest N4.

## W2 — App Links (http/https autoVerify)
- Fetch `https://<host>/.well-known/assetlinks.json` (via gateway/WebFetch; host often in scope).
- Missing/misconfigured assetlinks + `autoVerify` not actually verified → other apps can register the same
  https link → link hijack. Check verification status: `adb -s S shell pm get-app-links <pkg>` / 
  `pm verify-app-links`. Record `verified` vs `legacy_failure`.

## W3 — Param → WebView
Grep jadx for `loadUrl(`, `loadData`, `loadDataWithBaseURL`. Trace whether a deep-link extra/param reaches
`loadUrl`. If yes, fire a deep link whose param is `https://<your-canary>` and watch the WebView load it
(observe via traffic-intercept or an exported canary). Arbitrary URL load in a trusted WebView = the key
primitive for the rest.

## W4 — WebView settings (static, from jadx)
Record each dangerous setting and where:
- `setJavaScriptEnabled(true)` (needed for W5 to matter).
- `setAllowFileAccess(true)` / `setAllowFileAccessFromFileURLs(true)` / `setAllowUniversalAccessFromFileURLs(true)`
  → file:// → read local files / SOP bypass.
- `setAllowContentAccess(true)` → content:// provider reach.
- `addJavascriptInterface(obj, "name")` → native bridge (W5).
- Custom `WebViewClient.shouldOverrideUrlLoading` returning false / no allowlist → open redirect.
- `onReceivedSslError(... handler.proceed())` → ignores TLS errors (MITM) — high lead.

## W5 — JS bridge
If `addJavascriptInterface` is present and a URL can be controlled (W3), the exposed object's
`@JavascriptInterface` methods are callable from loaded JS. Enumerate methods in jadx; if any does file IO,
returns tokens/secrets, or performs privileged actions, demonstrate by loading an attacker page that calls
`window.<name>.<method>()`. On API<17 every public method is exposed (worse). Proof = method output in your
page / observed side effect.

## W6 — file:// & content:// loading
If W4 shows file access on, load `file:///data/data/<pkg>/shared_prefs/` or app files via a controlled
WebView URL and show contents. With universal access from file URLs, demonstrate reading a remote/local
cross-origin resource.

## W7 — Token leak via redirect
If the app appends auth (header, token in URL, cookie) when loading its own domain in a WebView and there's
no host allowlist, make it load `https://<your-canary>` and capture the leaked `Authorization`/token/cookie
(via traffic-intercept). This is the deep-link → WebView → account-takeover chain (hub chaining cue).

## W8 — Classify
| Classification | Hint |
|---|---|
| `webview_arbitrary_url_load` (alone) | low–medium |
| `js_bridge_rce_or_file_read` | high–critical |
| `webview_file_read` / `universal_file_access` | high |
| `token_leak_via_webview_redirect` | high–critical (access-auth chain) |
| `applink_hijack` (assetlinks missing) | medium–high |
| `ssl_error_ignored` | high (MITM) |
| `open_redirect_deeplink` | low–medium (higher if OAuth code/token) |

## Guards
- Use your own canary domain/page; never point the app at a third party.
- A deep link that just opens a screen is not a bug. The sink (loadUrl/bridge/file) is.
- OAuth custom-scheme redirects without PKCE → code interception: delegate to `access-auth`, note here.
