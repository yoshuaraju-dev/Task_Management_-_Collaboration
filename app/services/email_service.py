import os 
import httpx

from app.core.config import settings

async def send_otp_email(email: str, otp: str):
    response = httpx.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {settings.RESEND_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "from": settings.FROM_EMAIL,
            "to": [email],
            "subject": "password Reset OTP",
            "html": f"""
            <h2>Password  Reset</h2>
            <p>Your OTP is: </p>
            <h1>{otp}</h1>
            <p> This OTP expires in 10 minutes.</p>
            """
        }
    )

    if response.status_code not in[200, 201]:
        raise Exception(response.text)