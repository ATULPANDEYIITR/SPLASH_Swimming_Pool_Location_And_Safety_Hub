"""Run the SPLASH ASGI application with Uvicorn."""
import os

import uvicorn


if __name__ == "__main__":
    uvicorn.run(
        "splash_swimming_pool_location_and_safety_hub.main:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        proxy_headers=False,
        server_header=False,
    )
