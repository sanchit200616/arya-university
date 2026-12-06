from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import Programme
from app.services.discovery_upgrade import rank_programmes
router = APIRouter()
@router.post('/discovery/recommendations')
def recommendations(interest: str = Body(embed=True,min_length=2,max_length=160), db: Session = Depends(get_db)):
    return {'recommendations':rank_programmes(db.query(Programme).all(),interest),'advisory':True}
