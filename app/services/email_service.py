# from fastapi_mail import (
#     ConnectionConfig,
#     FastMail,
#     MessageSchema
# )
# from app.core.config import settings

# conf = ConnectionConfig(
#     MAIL_USERNAME=settings.MAIL_USERNAME,
#     MAIL_PASSWORD=settings.MAIL_PASSWORD,
#     MAIL_FROM=settings.MAIL_FROM,
#     MAIL_PORT=settings.MAIL_PORT,
#     MAIL_SERVER=settings.MAIL_SERVER,
#     MAIL_STARTTLS=True,
#     MAIL_SSL_TLS=False,
#     USE_CREDENTIALS=True
# )

# async def send_otp_email(
#         email: str,
#         otp: str
# ):
#     message = MessageSchema(
#         subject="Password Reset OTP",
#         recipients=[email],
#         body=f"Your OTP is: {otp}",
#         subtype="plain"
#     )
#     print("USERNAME:", repr(settings.MAIL_USERNAME))
#     print("PASSWORD:", repr(settings.MAIL_PASSWORD))
#     print("FROM:", repr(settings.MAIL_FROM))
#     fm = FastMail(conf)

#     await fm.send_message(message)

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