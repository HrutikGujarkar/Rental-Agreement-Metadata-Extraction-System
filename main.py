"""it is used to Run the FastAPI service with: uvicorn main:app --reload"""

from api.routes import app

__all__ = ["app"]
