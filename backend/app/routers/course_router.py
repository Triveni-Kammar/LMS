from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas, auth, database

router = APIRouter(
    prefix="/api/courses",
    tags=["Courses"]
)

@router.get("", response_model=List[schemas.CourseListResponse])
def get_courses(skip: int = 0, limit: int = 100, category: Optional[str] = None, db: Session = Depends(database.get_db)):
    query = db.query(models.Course)
    if category:
        query = query.filter(models.Course.category == category)
    return query.offset(skip).limit(limit).all()

@router.get("/{course_id}", response_model=schemas.CourseDetailResponse)
def get_course(course_id: int, db: Session = Depends(database.get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@router.get("/{course_id}/lessons", response_model=List[schemas.LessonResponse])
def get_course_lessons(
    course_id: int, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Check if enrolled
    enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.user_id == current_user.id,
        models.Enrollment.course_id == course_id
    ).first()
    
    # Instructors or Admins can view without enrolling
    if not enrollment and current_user.role == models.RoleEnum.student:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")
        
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    lessons = []
    for section in course.sections:
        lessons.extend(section.lessons)
    return lessons

# Enrollment Router
enroll_router = APIRouter(
    prefix="/api/enroll",
    tags=["Enrollment"]
)

@enroll_router.post("/{course_id}", response_model=schemas.EnrollmentResponse)
def enroll_course(
    course_id: int, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    existing = db.query(models.Enrollment).filter(
        models.Enrollment.user_id == current_user.id,
        models.Enrollment.course_id == course_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled")
        
    enrollment = models.Enrollment(user_id=current_user.id, course_id=course_id)
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return enrollment
