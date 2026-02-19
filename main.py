import json
import base64
import requests
from datetime import datetime, timezone
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, ec
from cryptography.hazmat.backends import default_backend

# --- Configuration ---
ENDPOINT = "https://c3ds-monorepo-production.up.railway.app/api/device/message/"
CERT_PATH = "{PATH_TO_CERTIFICATE}"
KEY_PATH = "{PATH_TO_PRIVATE_KEY}"

def sign_message(private_key_bytes, data_bytes):
    """Signs the raw bytes of the message body."""
    # Load the private key
    private_key = serialization.load_pem_private_key(
        private_key_bytes,
        password=None, # Set password if your key is encrypted
        backend=default_backend()
    )

    # Determine if RSA or ECDSA and sign accordingly
    if isinstance(private_key, ec.EllipticCurvePrivateKey):
        signature = private_key.sign(data_bytes, ec.ECDSA(hashes.SHA256()))
    else:
        signature = private_key.sign(
            data_bytes,
            padding.PKCS1v15(),
            hashes.SHA256()
        )
    return signature

def send_c3ds_message(message_type, payload):
    # 1. Prepare the message body
    message = {
        "message_type": message_type,
        "timestamp": datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        "data": payload
    }
    
    # Crucial: Convert to a fixed byte string (no extra spaces)
    body_bytes = json.dumps(message, separators=(',', ':')).encode('utf-8')

    # 2. Sign the message body
    with open(KEY_PATH, "rb") as key_file:
        sig_bytes = sign_message(key_file.read(), body_bytes)
    signature_b64 = base64.b64encode(sig_bytes).decode('utf-8')

    # 3. Encode the certificate
    with open(CERT_PATH, "rb") as cert_file:
        cert_b64 = base64.b64encode(cert_file.read()).decode('utf-8')

    # 4. Send the request
    headers = {
        "Content-Type": "application/json",
        "X-Device-Certificate": cert_b64,
        "X-Device-Signature": signature_b64
    }

    try:
        response = requests.post(ENDPOINT, data=body_bytes, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Connection failed: {e}")

# --- Execution ---
if __name__ == "__main__":
    # Change the type of message and payload as needed for different scenarios
    # Example: Sending a detection alert
    sensor_data = {
        "confidence": 0.95,
        "frequency_hz": 433920000,
        "signal_strength_dbm": -65
    }

    message_type = "alert"  # Change to "heartbeat" if needed
    
    

    send_c3ds_message(message_type, sensor_data)