from fastapi import APIRouter, Request

from routes.schemes.recommendations import RecommendationRequest


recommendations_router = APIRouter(
    prefix="/api/v1/recommendations",
    tags=["api_v1", "recommendations"],
)


@recommendations_router.post("/")
async def recommend_movies(
    recommendation_request: RecommendationRequest,
    request: Request,
):
    movie_controller = request.app.movie_controller
    recommendations = movie_controller.recommend_movies(
        query=recommendation_request.query,
        genre=recommendation_request.genre,
    )

    return {
        "recommendations": [
            {
                "poster_url": poster_url,
                "caption": caption,
            }
            for poster_url, caption in recommendations
        ]
    }
