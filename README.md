# C3DS Virtual Device

A Python script that simulates a virtual IoT sensor device by sending cryptographically signed messages to the C3DS backend API.

## Overview

The script constructs a JSON message, signs it with the device's private key, and transmits it to the C3DS endpoint over HTTPS. The server can verify the message came from an authenticated device by validating the signature against the included certificate.

The signing supports both RSA (PKCS#1v15) and ECDSA (SHA-256) private keys — the key type is detected automatically.

## Prerequisites

- Python 3.7+
- A device certificate (`*.pem`) and private key (`*.key`) issued by the C3DS Root CA

Install dependencies:

```bash
pip install requests cryptography
```

## Configuration

At the top of `main.py`, set the paths to your certificate and private key:

```python
CERT_PATH = "path/to/virtual_device_certificate.pem"
KEY_PATH  = "path/to/virtual_device_private.key"
```

The `ENDPOINT` constant points to the production C3DS API. Change it if you're targeting a different environment.

## Usage

Edit the payload and message type at the bottom of `main.py`, then run:

```bash
python main.py
```

### Example — detection alert

```python
sensor_data = {
    "confidence": 0.95,
    "frequency_hz": 433920000,
    "signal_strength_dbm": -65
}
message_type = "alert"
send_c3ds_message(message_type, sensor_data)
```

### Example — heartbeat

```python
send_c3ds_message("heartbeat", {"status": "online"})
```

## How it works

1. **Build message** — assembles `message_type`, a UTC timestamp, and the payload into a dict.
2. **Serialize** — converts to compact JSON (`separators=(',', ':')`) and encodes as UTF-8. The exact byte representation must be preserved for the signature to verify correctly.
3. **Sign** — loads the PEM private key and signs the body bytes with SHA-256 (ECDSA or RSA PKCS#1v15).
4. **Send** — POSTs the raw JSON body with two custom headers:
   - `X-Device-Certificate`: Base64-encoded PEM certificate
   - `X-Device-Signature`: Base64-encoded signature

## Message format

```json
{
  "message_type": "alert",
  "timestamp": "2026-02-19T20:30:45Z",
  "data": {
    "confidence": 0.95,
    "frequency_hz": 433920000,
    "signal_strength_dbm": -65
  }
}
```

## Security notes

- Certificate and key files are excluded from version control via `.gitignore`. Never commit them.
- The private key is expected to be unencrypted. If yours is password-protected, update the `password=None` argument in `sign_message()`.
