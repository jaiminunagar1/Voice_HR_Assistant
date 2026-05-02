import uvicorn

from app.App import App
from config.constants import Constants
from routes.route import router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

def create_app():


    app = FastAPI(
        docs_url="/api/docs"
    )
    app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

    app.include_router(router)


    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "healthy", "message": "FastAPI server is running"}

    return app

app = create_app()


if __name__ == "__main__":


    # from pyngrok import ngrok

    # # Expose port 8000
    # public_url = ngrok.connect(8000)

    # App.logger.info("Public URL:", public_url)
    App.logger.info(__name__,"🚀 Starting FastAPI server...")
    App.logger.info(__name__,"📱 Open browser at: http://localhost:8000") # 80
    App.logger.info(__name__,"📚 API Docs at: http://localhost:8000/api/docs") 

    uvicorn.run(
        "main:app",  # Use import string instead of app object
        host="0.0.0.0",
        port=8000,
        reload=False,  # Now this will work without warning
        log_level="info"
    )

    