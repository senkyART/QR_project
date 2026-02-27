"""qr_service.py 
Generate QR codes for a service
Function: generate_service_qr(service_id: str)
Input: service_id (and optionally other info like service name or timestamp)
Output: QR image or base64 string

Optional: Save QR codes
Store generated QR for reference, if needed.

Optional: Decode QR codes
When a client scans it at the counter, you can decode it to know which service it’s for.
"""
import qrcode
from qrcode import constants
import io
import base64
from PIL import Image
from pyzbar.pyzbar import decode


class QRService:
    @staticmethod
    def generate_service_qr(service_id: str, save_path: str = "") -> str:
        """
        Generates a QR code for a given service_id.
        Args:
            service_id (str): The ID of the service to encode in the QR.
            save_path (str, optional): File path to save the QR image. If None, doesn't save.
        Returns:
            str: Base64 string of the QR code image.
        """
       
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(service_id)
        qr.make(fit=True)

        # Generate QR image (no type hint to avoid type errors)
        img = qr.make_image(fill_color="black", back_color="white").get_image()
        # Save to file if path provided
        if save_path != "":
            img.save(save_path)  # Pillow determines format from file extension

        # Convert image to base64 string
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

        return img_base64

    @staticmethod
    def decode_qr(image_path: str) -> str:
        """
        Decodes a QR code from an image file to get the service_id.

        Args:
            image_path (str): Path to the QR code image.

        Returns:
            str: Decoded data from the QR (service_id). Returns empty string if decoding fails.
        """
        img = Image.open(image_path)
        decoded_objects = decode(img)
        if decoded_objects:
            return decoded_objects[0].data.decode("utf-8")
        return ""  # always return str