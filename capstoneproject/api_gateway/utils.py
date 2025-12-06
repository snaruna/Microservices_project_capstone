from datetime import datetime

def health_check():
    return {
        "status": "healthy",
        "services": {
            "auth": "healthy",
            "books": "healthy",
            "orders": "healthy",
            "reviews": "healthy"
        },
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }