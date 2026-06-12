from motor.motor_asyncio import (
    AsyncIOMotorClient,
    AsyncIOMotorGridFSBucket
)
from app.core.config import settings

client = AsyncIOMotorClient(settings.MONGO_URL)
data_base = client[settings.DATABASE_NAME]
users = data_base[settings.USER_COLLECTION]
otps = data_base[settings.OTP_COLLECTION]
project = data_base[settings.PROJECT_COLLECTION]
tasks = data_base[settings.TASKS_COLLECTION]

##& Config for file upload

file_pointer = AsyncIOMotorGridFSBucket(data_base)