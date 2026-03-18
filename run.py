import uvicorn

from reviewer_api.run_mode import RunMode
from reviewer_api.settings import settings
from reviewer_api.ai import create_llm
from reviewer_api.git import create_git_client
from reviewer_api.pipeline import ReviewPipeline
from reviewer_api.app import create_app

settings.configure(RunMode.from_args())
pipeline = ReviewPipeline(git=create_git_client(), llm=create_llm())
app = create_app(pipeline)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)
