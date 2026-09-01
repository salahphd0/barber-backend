from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

import models
import schemas
import logic
import database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Barber Booking API")

# إعدادات CORS الشاملة لمنع أي حظر من المتصفح
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# بقية الـ Endpoints كما هي بدون تغيير...