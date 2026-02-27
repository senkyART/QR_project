"""qr_service.py
Generate QR codes for a service
Each service has a unique QR code that changes every 24h
You can generate a QR, save it optionally, and decode it when a client scans
"""

import qrcode, os, io, base64, hmac, hashlib
from qrcode import constants
from PIL import Image
from pyzbar.pyzbar import decode
from datetime import datetime
from dotenv import load_dotenv

# load secret key from environment
load_dotenv()
SECRET_KEY: bytes = os.environ["SECRET_KEY"].encode()

class QRService:

    @staticmethod
    def _generate_signature(data: str) -> str:
        # generate secure HMAC SHA256 signature
        return hmac.new(
            SECRET_KEY,
            data.encode(),
            hashlib.sha256
        ).hexdigest()

    @staticmethod
    def generate_service_qr(service_id: str, save_path: str = "") -> str:
        # generate a daily QR code for a service
        today = datetime.utcnow().strftime("%Y-%m-%d")
        payload = f"{service_id}|{today}"
        signature = QRService._generate_signature(payload)
        full_payload = f"{payload}|{signature}"

        qr = qrcode.QRCode(
            version=1,
            error_correction=constants.ERROR_CORRECT_H,
            box_size=10,
            border=4
        )
        qr.add_data(full_payload)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white").get_image()

        if save_path != "":
            # save QR image if path provided
            img.save(save_path)

        # convert QR image to base64 string
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
        return img_base64

    @staticmethod
    def decode_and_validate_qr(image_path: str) -> dict:
        # decode QR from image and check if valid and not expired
        img = Image.open(image_path)
        decoded_objects = decode(img)
        if not decoded_objects:
            return {"valid": False}

        data = decoded_objects[0].data.decode("utf-8")
        parts = data.split("|")
        if len(parts) != 3:
            return {"valid": False}

        service_id, date, signature = parts
        payload = f"{service_id}|{date}"
        expected_signature = QRService._generate_signature(payload)

        if not hmac.compare_digest(signature, expected_signature):
            return {"valid": False}

        today = datetime.utcnow().strftime("%Y-%m-%d")
        if date != today:
            return {"valid": False, "reason": "QR expired"}

        return {"valid": True, "service_id": service_id}