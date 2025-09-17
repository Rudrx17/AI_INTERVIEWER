
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database.db import get_db, User, AptitudeResults
from backend.auth_utils import get_current_user
from backend.schemas import UserInDB
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

# --- Pydantic Models for Response ---
class AptitudeResultOut(BaseModel):
    email: str
    score: int
    total_questions: int
    pass_status: str
    submitted_at: datetime

    class Config:
        from_attributes = True

class SubmissionStatus(BaseModel):
    has_submitted: bool

# --- API Endpoints ---

@router.get("/aptitude/status", response_model=SubmissionStatus)
def get_submission_status(db: Session = Depends(get_db), current_user: UserInDB = Depends(get_current_user)):
    """Checks if the current user has already submitted an aptitude test."""
    result = db.query(AptitudeResults).filter(AptitudeResults.user_id == current_user.id).first()
    return {"has_submitted": result is not None}

@router.delete("/aptitude/by-email/{email}")
def clear_aptitude_result(email: str, db: Session = Depends(get_db), current_user: UserInDB = Depends(get_current_user)):
    """Deletes a user's aptitude submission. Recruiter access only."""
    if current_user.role != "recruiter":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action.",
        )
    
    user_to_clear = db.query(User).filter(User.email == email).first()
    if not user_to_clear:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email {email} not found."
        )

    result_to_delete = db.query(AptitudeResults).filter(AptitudeResults.user_id == user_to_clear.id).first()
    if not result_to_delete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No aptitude submission found for user {email}."
        )

    db.delete(result_to_delete)
    db.commit()
    return {"message": f"Successfully cleared aptitude result for {email}."}


@router.get("/aptitude", response_model=List[AptitudeResultOut])
def get_all_aptitude_results(db: Session = Depends(get_db), current_user: UserInDB = Depends(get_current_user)):
    """
    Fetches all aptitude test results. Only accessible by recruiters.
    """
    if current_user.role != "recruiter":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource.",
        )

    results = (
        db.query(AptitudeResults.score, AptitudeResults.total_questions, AptitudeResults.submitted_at, User.email)
        .join(User, AptitudeResults.user_id == User.id)
        .order_by(AptitudeResults.submitted_at.desc())
        .all()
    )

    formatted_results = []
    for score, total, submitted, email in results:
        pass_status = "Pass" if score >= 3 else "Fail"
        formatted_results.append(
            AptitudeResultOut(
                email=email,
                score=score,
                total_questions=total,
                pass_status=pass_status,
                submitted_at=submitted,
            )
        )
    
    return formatted_results
