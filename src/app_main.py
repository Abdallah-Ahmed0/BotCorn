from fastapi import FastAPI

from controllers.MovieController import MovieController
from routes.base import base_router
from routes.recommendations import recommendations_router


app = FastAPI()


@app.on_event("startup")
async def startup_span():
    app.movie_controller = MovieController()


app.include_router(base_router)
app.include_router(recommendations_router)
