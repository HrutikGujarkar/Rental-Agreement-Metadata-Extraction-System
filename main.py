"""it is used to Run the FastAPI service with: uvicorn main:app --reload//...Hrutil"""

from api.routes import app

__all__ = ["app"]
