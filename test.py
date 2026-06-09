from app.core.config import settings

print("MAIL_USERNAME =", settings.MAIL_USERNAME)
print("MAIL_FROM =", settings.MAIL_FROM)
print("MAIL_SERVER =", settings.MAIL_SERVER)
print("MAIL_PORT =", settings.MAIL_PORT)
print("MAIL_PASSWORD length =", len(settings.MAIL_PASSWORD))