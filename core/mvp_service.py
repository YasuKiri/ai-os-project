from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


# =========================================================
# ■ REQUEST MODEL
# =========================================================
class MVPRequest(BaseModel):
    title: str
    problem: str
    target_user: str = "unknown"
    expected_roi: float = 0.0


# =========================================================
# ■ RESPONSE MODEL
# =========================================================
class MVPResponse(BaseModel):
    status: str
    message: str
    mvp_id: str


# =========================================================
# ■ MVP生成API
# =========================================================
@router.post("/generate_mvp", response_model=MVPResponse)
def generate_mvp(req: MVPRequest):

    # 仮の“サービス化”
    mvp_id = f"mvp_{hash(req.title) % 100000}"

    return MVPResponse(
        status="success",
        message=f"MVP created for {req.title}",
        mvp_id=mvp_id
    )