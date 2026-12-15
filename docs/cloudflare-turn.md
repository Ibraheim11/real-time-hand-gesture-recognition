# Cloudflare TURN setup and camera acceptance

Observed report: streamlit-webrtc 0.79.1, STUN-only demo configuration, developer-reported connection timeout and zero received/processed frames. This indicates media transport has not reached the processor; the specific failed ICE candidate pair has not been independently inspected. No server log or browser ICE capture is available to this agent yet. Do not attribute it conclusively to one firewall or NAT.

1. Sign in to Cloudflare dashboard. Open Realtime > TURN Server. Create a dedicated GestureAI TURN key. Record its key ID and generated secret (shown once). The key secret, rather than a broad account API token, is used to generate temporary credentials. Review service usage/billing in your account.
2. In Streamlit Community Cloud open this existing app > Settings > Secrets. Add the following top-level TOML values using your actual key; do not paste credentials into chat or GitHub:

```toml
CLOUDFLARE_TURN_KEY_ID = "your-turn-key-id"
CLOUDFLARE_TURN_KEY_API_TOKEN = "your-turn-key-secret"
```

3. Save Secrets and restart the existing app if necessary. Open Live Recognition and confirm the status says Cloudflare temporary TURN ready. A missing/invalid key or API failure falls back to STUN with a visible explanation; image upload and camera snapshots remain available.
4. Stop any active stream. Open chrome://webrtc-internals in a second tab, return to the demo, click Start and allow camera access. Inspect iceConnectionState/connectionState, candidate-pair state and the selected local/remote candidate types and protocols. A selected relay candidate and increasing bytesReceived/framesDecoded help establish TURN use. Do not publish full SDP, IP addresses or credentials.
5. Verify server-received and processed counters increase; show a supported gesture and confirm label/confidence/landmarks. Stop and restart. Only then record physical cloud webcam PASS. If it fails, inspect Streamlit Manage app logs for aiortc/aioice failures without logging secrets or full SDP. Share a redacted diagnostic summary.
6. Snapshot fallback: stop continuous streaming, expand/allow camera capture, take a photo with st.camera_input, and confirm an actual prediction/landmark image. This is still-image recognition, not live streaming. Uploaded Image Recognition remains separate and available.

The server calls POST https://rtc.live.cloudflare.com/v1/turn/keys/{key_id}/credentials/generate-ice-servers with ttl 3600. It passes only sanitized temporary ICE entries to the browser, retaining returned UDP/TCP/TLS alternatives including TLS 443. Permanent credentials are read exclusively from Streamlit Secrets and are never returned, printed or logged. Cache refresh is 3300 seconds from before issuance, with a process-wide lock and 60-second failure backoff. The cache is bounded to one active configuration per process; multiple replicas have independent caches. There is no credential issuance HTTP endpoint. Public visitors reuse temporary relay credentials, so monitor Cloudflare usage and rotate the key if abused. Long-running sessions may require Stop/Start after credential refresh; no claim of seamless mid-session ICE renewal is made.

Official API and dashboard instructions:
https://developers.cloudflare.com/realtime/turn/generate-credentials/
Transport support:
https://developers.cloudflare.com/realtime/turn/

No account keys have been provisioned by the agent. Live transport remains UNVERIFIED until actual frames are observed. Academic artifacts, thresholds and final-test ledger must remain untouched.

Observed after redeployment of private commit 7ba1fde: the live page displays the new snapshot fallback and `TURN not configured; STUN only`. Received=0, processed=0, FPS=0.0. Thus Cloudflare key provisioning is currently incomplete; live recognition is not PASS. The developer's Cloudflare dashboard is at Realtime activation/billing. The developer must decide whether to activate the service and accept any billing/terms before creating a key. No financial/account activation action was taken by the agent. No actual browser ICE candidate-pair capture or server log was collected, so a deeper transport root cause is not claimed.

Validation: 99-test regression run passed, followed by all five focused TURN/UI tests passing (including the additional UI test added after that regression). Ruff and pip check passed. Actual pretrained MediaPipe fixture inference again returned Thumb_Up; blank returned no_hand. UI test mocks only the WebRTC component because AppTest has no real session manager; it verifies that camera_input and the existing image uploader remain accessible without TURN Secrets. It does not verify physical capture or network media delivery.
