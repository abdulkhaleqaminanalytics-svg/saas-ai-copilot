# استخدام نسخة بايثون خفيفة وسريعة
FROM python:3.12-slim

# منع بايثون من كتابة ملفات .pyc وتفعيل طباعة السجلات مباشرة
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# تحديد مسار العمل داخل السيرفر
WORKDIR /app

# نسخ ملف المكتبات أولاً لتسريع عملية البناء (Caching)
COPY requirements.txt .

# تثبيت المكتبات
RUN pip install --no-cache-dir -r requirements.txt

# نسخ باقي ملفات المشروع (مثل main.py)
COPY . .

# فتح البورت 8000
EXPOSE 8000

# أمر تشغيل السيرفر عند بدء الحاوية
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]