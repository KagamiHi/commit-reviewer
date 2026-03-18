from fastapi import APIRouter, Depends, FastAPI, HTTPException, Security
from fastapi.responses import Response
from fastapi.security import APIKeyHeader
from pydantic import BaseModel

from reviewer_api.pipeline import ReviewPipeline
from reviewer_api.settings import settings

_api_key_header = APIKeyHeader(name="X-API-Key")


async def _verify_api_key(api_key: str = Security(_api_key_header)):
    if api_key != settings.API_KEY:
        raise HTTPException(status_code=401)


class ReviewRequest(BaseModel):
    project_id: str
    commit_sha: str


def create_app(pipeline: ReviewPipeline) -> FastAPI:
    app = FastAPI()

    @app.get("/health", status_code=200)
    async def health():
        return Response()

    router = APIRouter(dependencies=[Depends(_verify_api_key)])

    @router.post("/review", status_code=201)
    async def review(body: ReviewRequest):
        await pipeline.run(body.project_id, body.commit_sha)

    app.include_router(router)
    return app
