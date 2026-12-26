import uvicorn

from app.api.application import create_app
from app.core.config import Settings

settings = Settings()
app = create_app(settings)


if __name__ == "__main__":
    uvicorn.run(app, host=settings.api_host, port=settings.api_port, log_level=settings.log_level)
