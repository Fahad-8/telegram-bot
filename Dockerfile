# استخدم صورة Python 3.11 مع slim
FROM python:3.11-slim

# تثبيت git و wget و build-essential
RUN apt-get update && apt-get install -y \
    git wget build-essential libgl1-mesa-glx libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

# تعيين مجلد العمل
WORKDIR /app

# نسخ ملفات المشروع (bot.py + requirements.txt)
COPY . /app

# تثبيت المتطلبات Python
RUN pip install --no-cache-dir -r requirements.txt

# تثبيت Automatic1111 WebUI
RUN git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git /app/stable-diffusion-webui
WORKDIR /app/stable-diffusion-webui
RUN pip install --no-cache-dir -r requirements.txt

# الأمر لتشغيل WebUI مع API + البوت
WORKDIR /app
CMD ["bash", "-c", "python stable-diffusion-webui/launch.py --api --listen --port 7860 & python bot.py"]
