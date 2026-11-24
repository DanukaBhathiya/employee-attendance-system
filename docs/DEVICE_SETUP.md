# Device Setup — WiFi Fingerprint & Barcode

Put the attendance machine and the office PC on the **same WiFi/LAN**.

## Pattern A — Device Push (preferred)

1. On the machine, open network settings and join office WiFi.
2. Note the machine IP (or set a static IP).
3. In device **Server / Cloud / ADMS / Push** settings, set the server to the PC running Chitrakala, for example:
   - `http://192.168.1.50:8080/`
4. In the app **Devices** screen, add a device with connection mode **push** and start the listener (port `8080` by default).
5. Test with a fingerprint or barcode scan; the punch should appear on **Live Attendance**.

Exact URL path varies by brand (ZKTeco-style devices often use `/iclock/...`). The app accepts generic JSON or form-style punch payloads on:

- `POST /punch`
- `POST /iclock/cdata` (compatibility stub)

### Example test payload

```bash
curl -X POST http://127.0.0.1:8080/punch -H "Content-Type: application/json" -d "{\"external_id\":\"1001\",\"timestamp\":\"2026-11-24T09:00:00\",\"punch_type\":\"in\",\"source\":\"fingerprint\"}"
```

## Pattern B — App Pull by IP

1. Set a static IP on the machine (e.g. `192.168.1.201`).
2. In **Devices**, add type fingerprint/barcode, connection **pull**, IP and port.
3. Click **Sync now** (or wait for poll). Vendor protocol is stubbed until brand/model is confirmed.

## Pattern C — USB barcode (secondary)

USB scanners usually act as a keyboard. Focus a scan field and scan; the code is typed as text. Network/WiFi terminals remain the primary path.

## Enrollment link

| Device | On device | In Chitrakala |
|--------|-----------|---------------|
| Fingerprint | Enroll finger; note user ID | Store that ID on employee enrollment |
| Barcode | Print barcode = employee code | Same code on employee enrollment |

Incoming punch `external_id` → lookup enrollment → attach to employee.

## Firewall

Allow inbound TCP on the push listener port (default `8080`) from the office LAN only.
