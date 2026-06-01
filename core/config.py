import os
from dotenv import load_dotenv

# تحميل المتغيرات من ملف .env
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SAAS_SECRET_KEY = os.getenv("SAAS_SECRET_KEY", "SAAS_SECRET_KEY_2026")