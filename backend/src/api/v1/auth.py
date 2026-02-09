from fastapi import APIRouter

router = APIRouter()

@router.post("/login")
async def login():
    return {"message": "Login endpoint"}

@router.get("/check_division")
async def check_division():
    return {"message": "Check division endpoint"}
