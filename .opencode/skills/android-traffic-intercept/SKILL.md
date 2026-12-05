---
name: android-traffic-intercept
description: Capture and inspect an app's backend traffic on a NON-rooted device by setting an adb proxy, installing a CA, and when the app targets SDK 28+ or pins certs, repackaging the APK with a network-security-config patch or a Frida gadget. Restores device proxy state at the end. Use to feed api-mapping and confirm backend findings.
---
# Traffic interception (non-rooted)

Read `offsec-android-hub` first. Device needed. Logs → `logs/T<n>.log`. This is how the bot "sees" backend
calls without root. Everything here is standard MITM-your-own-device setup; keep the device's original
proxy and restore it (T9).

## Checklist
- [ ] T1 Start intercepting proxy on host
- [ ] T2 Record current device proxy, then set proxy to host
- [ ] T3 Install CA + first capture attempt
- [ ] T4 If SDK28+ blocks user CA → NSC repackage
- [ ] T5 If cert pinning → bypass (repackage or Frida gadget)
- [ ] T6 Capture authenticated flows (test account)
- [ ] T7 Export endpoints → api-mapping
- [ ] T8 Note transport weaknesses
- [ ] T9 Restore device proxy state

## T1 — Proxy
Start the operator's proxy (mitmproxy/Burp/Caido) on `0.0.0.0:8080`; record host LAN IP. mitmproxy headless
is easiest to log: `mitmdump -w device/flows.mitm`.

## T2 — Point device at it (record original first!)
`adb -s S shell settings get global http_proxy` → **save this** into `device_state.original_proxy`.
Then `adb -s S shell settings put global http_proxy <HOST_IP>:8080`.
(Wireless-debug devices: the phone must reach HOST_IP on the LAN.)

## T3 — CA + first try
Fetch the proxy CA (mitm.it / Burp `cacert.der`). Install as a **user** cert: push and open it, or
`human_steps` to Settings → Security → Install certificate → CA. Open the app; watch mitmdump.
- Traffic visible + decrypted → go T6.
- TLS errors / no app traffic → T4/T5.

## T4 — targetSdk ≥ 28 ignores user CAs → repackage NSC
Apps targeting 28+ don't trust user CAs by default. On this non-rooted device the clean fix is repackaging
(you can't drop a system CA without root):
1. `apktool b patched/<pkg> -o patched/<pkg>-nsc.apk` from a copy whose `AndroidManifest` has
   `android:networkSecurityConfig="@xml/nsc_poc"` and `res/xml/nsc_poc.xml`:
   `<network-security-config><base-config><trust-anchors><certificates src="system"/><certificates src="user"/></trust-anchors></base-config></network-security-config>`
2. Sign: `apksigner sign --ks patched/poc.keystore patched/<pkg>-nsc.apk` (make the keystore once with
   `keytool -genkey`); `zipalign` if needed.
3. Install: uninstalling the original deletes its data (`ask`, state why) →
   `adb -s S uninstall <pkg>` then `adb -s S install patched/<pkg>-nsc.apk`. For split apps, rebuild/sign all
   and `install-multiple`.
4. Re-open; traffic should now decrypt. Note: a re-signed build won't pass App Links autoVerify or
   signature-checks — acceptable for traffic analysis, note it.

## T5 — Certificate pinning
If T3/T4 still fail with handshake errors, the app pins. Non-root options:
- **objection** on a repackaged, Frida-gadget build: add `libgadget.so` to `patched/`, re-sign, then
  `objection explore` → `android sslpinning disable`.
- **Frida gadget** directly (no root): inject gadget load into smali, re-sign, run a pinning-bypass script.
- RN/Flutter pin in native libs — Flutter needs reFlutter/patched engine (note from hybrid skill).
If pinning can't be bypassed with available tooling, mark T5 `blocked` (not a failure of the whole skill)
and continue with whatever plaintext/partial data you have.

## T6 — Authenticated capture
Log in with the **test account**. Exercise the main flows (login, list, detail, update-own-data, logout).
Save flows to `device/flows.mitm`. Redact other users' data if any appears.

## T7 — Export
Extract unique request lines (method, host, path, params, auth header shape) → `inventory_out.endpoints`
for `android-api-mapping`. Also emit a curl per endpoint (talk's JS-analyze habit) for later replay.

## T8 — Transport weaknesses (findings)
Cleartext HTTP to backend, secrets/PII in URL query, auth token not rotated, missing TLS on a sub-request,
analytics leaking PII to third parties → report via hub; backend-host issues → `hunter-lead`/`scope_requests`.

## T9 — Restore (mandatory)
`adb -s S shell settings put global http_proxy :0` (or restore the saved original value; `:0` clears it).
Confirm `settings get global http_proxy` is back to original. Set `device_state.proxy_restored=true`.
Optionally reinstall the original APK over the patched one. The reviewer **fails** the skill if this isn't done.

## Guards
- Capture only the target app's traffic; don't proxy-harvest the operator's other apps — proxy is global,
  so keep sessions short and restore promptly (T9).
- Your CA/keystore are test-only; remove the user CA when done (`human_steps`).
- Mutating backend requests only against your own test data.
