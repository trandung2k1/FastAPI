from dotenv import load_dotenv

load_dotenv()

from datetime import datetime, UTC

import psutil

from fastapi import FastAPI

from app.core.database import ( Base, engine )

from app.routes.user_route import router as user_router

Base.metadata.create_all(bind=engine)

app = FastAPI( title="FastAPI & PostgreSQL", version="1.0.0" )

app.include_router(user_router)


@app.get("/") 
def welcome(): 
    return { 
        "success": True, 
        "message": "Welcome to FastAPI Server 🚀", 
        "version": "1.0.0", 
        "docs": "/docs", 
        "health_check": "/health", 
        "timestamp": datetime.now(UTC).isoformat() 
        }

@app.get("/health") 
def health_check():
    cpu_percent = psutil.cpu_percent(interval=1) 
    memory = psutil.virtual_memory() 
    disk = psutil.disk_usage('/') 
    return { 
        "success": True, 
        "status": "healthy", 
        "service": "fastapi-auth-api",
          "timestamp": datetime.now(UTC).isoformat(),
            "system": { 
                "cpu": {
                    "usage_percent": cpu_percent,
                         "cores": 
                         psutil.cpu_count() }, 
                    "memory": { 
                        "total_gb": round(memory.total / (1024 ** 3), 2), 
                        "used_gb": round(memory.used / (1024 ** 3), 2), 
                        "free_gb": round(memory.available / (1024 ** 3), 2), 
                        "usage_percent": memory.percent }, 
                    "disk": { 
                        "total_gb": round(disk.total / (1024 ** 3), 2), 
                        "used_gb": round(disk.used / (1024 ** 3), 2), 
                        "free_gb": round(disk.free / (1024 ** 3), 2), 
                        "usage_percent": disk.percent 
                        } 
                    } 
                }