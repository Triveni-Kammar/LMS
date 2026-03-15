from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict
from .. import models, schemas, auth, database
from datetime import datetime

router = APIRouter(
    prefix="/api/progress",
    tags=["Progress"]
)

progress_action_router = APIRouter(
    prefix="/api/lesson",
    tags=["Progress Actions"]
)

@progress_action_router.post("/complete", response_model=schemas.ProgressResponse)
def mark_lesson_complete(
    data: schemas.ProgressBase, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    lesson = db.query(models.Lesson).filter(models.Lesson.id == data.lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
        
    # User must be enrolled
    enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.user_id == current_user.id,
        models.Enrollment.course_id == lesson.section.course_id
    ).first()
    
    if not enrollment and current_user.role == models.RoleEnum.student:
         raise HTTPException(status_code=403, detail="Not enrolled in this course")

    progress = db.query(models.Progress).filter(
        models.Progress.user_id == current_user.id,
        models.Progress.lesson_id == data.lesson_id
    ).first()

    if progress:
        progress.completed = data.completed
        if data.completed:
            progress.completed_at = datetime.utcnow()
    else:
        progress = models.Progress(
            user_id=current_user.id,
            lesson_id=data.lesson_id,
            completed=data.completed,
            completed_at=datetime.utcnow() if data.completed else None
        )
        db.add(progress)
        
    db.commit()
    db.refresh(progress)
    return progress

@router.get("/{course_id}")
def get_course_progress(
    course_id: int, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.user_id == current_user.id,
        models.Enrollment.course_id == course_id
    ).first()
    
    if not enrollment and current_user.role == models.RoleEnum.student:
         raise HTTPException(status_code=403, detail="Not enrolled in this course")
        

    # Get all lessons in course
    lesson_ids = []
    for section in course.sections:
        for lesson in section.lessons:
            lesson_ids.append(lesson.id)
            
    total_lessons = len(lesson_ids)
    
    if total_lessons == 0:
        return {"progress_percentage": 0, "completed_lessons": [], "total_lessons": 0}

    completed_progress = db.query(models.Progress).filter(
        models.Progress.user_id == current_user.id,
        models.Progress.lesson_id.in_(lesson_ids),
        models.Progress.completed == True
    ).all()
    
    completed_lesson_ids = [p.lesson_id for p in completed_progress]
    
    percentage = (len(completed_lesson_ids) / total_lessons) * 100
    
    return {
        "progress_percentage": round(percentage, 2),
        "completed_lesson_ids": completed_lesson_ids,
        "total_lessons": total_lessons
    }
