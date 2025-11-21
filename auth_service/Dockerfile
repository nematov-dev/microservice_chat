# Python 3.11 slim image
FROM python:3.11-slim

# Ishchi papka
WORKDIR /app

# requirements faylini nusxalash va o‘rnatish
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Django loyihasini nusxalash
COPY . .

# Port 8000 ochiladi
EXPOSE 8000

# Django serverni ishga tushirish
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
