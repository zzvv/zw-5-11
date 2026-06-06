from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app import models, schemas

router = APIRouter(prefix="/courses", tags=["课程"])

@router.get("", response_model=List[schemas.CourseOut])
def list_courses(
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    teacher_name: Optional[str] = None,
    schedule_day: Optional[str] = None,
    schedule_time: Optional[str] = None,
    course_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    q = db.query(models.Course)
    if status:
        q = q.filter(models.Course.status == status)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(models.Course.name.like(like) | models.Course.code.like(like))
    if teacher_name:
        like = f"%{teacher_name}%"
        q = q.join(models.User, models.Course.teacher_id == models.User.id).filter(models.User.real_name.like(like))
    if schedule_day:
        q = q.filter(models.Course.schedule_day == schedule_day)
    if schedule_time:
        q = q.filter(models.Course.schedule_time == schedule_time)
    if course_type:
        q = q.filter(models.Course.course_type == course_type)
    courses = q.order_by(models.Course.code).all()
    result = []
    for c in courses:
        data = schemas.CourseOut.model_validate(c)
        data.teacher_name = c.teacher.real_name if c.teacher else None
        result.append(data)
    return result

@router.get("/teachers/list")
def list_teachers(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    teachers = db.query(models.User).filter(models.User.role == "teacher").order_by(models.User.id).all()
    return [{"id": t.id, "real_name": t.real_name} for t in teachers]

@router.get("/{id}", response_model=schemas.CourseOut)
def get_course(id: int, db: Session = Depends(get_db)):
    c = db.query(models.Course).filter(models.Course.id == id).first()
    if not c:
        raise HTTPException(status_code=404, detail="课程不存在")
    data = schemas.CourseOut.model_validate(c)
    data.teacher_name = c.teacher.real_name if c.teacher else None
    return data

@router.post("", response_model=schemas.CourseOut)
def create_course(data: schemas.CourseBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    course = models.Course(**data.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    data_out = schemas.CourseOut.model_validate(course)
    data_out.teacher_name = course.teacher.real_name if course.teacher else None
    return data_out

@router.put("/{id}", response_model=schemas.CourseOut)
def update_course(id: int, data: schemas.CourseBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    course = db.query(models.Course).filter(models.Course.id == id).first()
    for k, v in data.model_dump().items():
        setattr(course, k, v)
    db.commit()
    db.refresh(course)
    data_out = schemas.CourseOut.model_validate(course)
    data_out.teacher_name = course.teacher.real_name if course.teacher else None
    return data_out

@router.delete("/{id}")
def delete_course(id: int, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    db.query(models.Course).filter(models.Course.id == id).delete()
    db.commit()
    return {"message": "删除成功"}
