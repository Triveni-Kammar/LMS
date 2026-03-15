from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from .. import schemas, models, auth
from ..database import get_db

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/dashboard")
async def admin_dashboard(
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    # Total counts
    total_users = db.query(func.count(models.User.id)).scalar()
    total_instructors = db.query(func.count(models.User.id)).filter(
        models.User.role == "instructor"
    ).scalar()
    total_courses = db.query(func.count(models.Course.id)).scalar()
    total_enrollments = db.query(func.count(models.Enrollment.id)).scalar()
    total_revenue = db.query(func.sum(models.Payment.amount)).filter(
        models.Payment.status == "completed"
    ).scalar() or 0
    
    # Pending approvals
    pending_courses = db.query(models.Course).filter(
        models.Course.approved == False,
        models.Course.published == True
    ).count()
    
    # Recent activities
    recent_users = db.query(models.User).order_by(
        models.User.created_at.desc()
    ).limit(10).all()
    
    recent_courses = db.query(models.Course).order_by(
        models.Course.created_at.desc()
    ).limit(10).all()
    
    recent_payments = db.query(models.Payment).filter(
        models.Payment.status == "completed"
    ).order_by(
        models.Payment.created_at.desc()
    ).limit(10).all()
    
    return {
        "stats": {
            "total_users": total_users,
            "total_instructors": total_instructors,
            "total_courses": total_courses,
            "total_enrollments": total_enrollments,
            "total_revenue": float(total_revenue),
            "pending_courses": pending_courses
        },
        "recent_users": recent_users,
        "recent_courses": recent_courses,
        "recent_payments": recent_payments
    }

@router.get("/courses/pending")
async def get_pending_courses(
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    courses = db.query(models.Course).filter(
        models.Course.approved == False,
        models.Course.published == True
    ).all()
    return courses

@router.post("/courses/{course_id}/approve")
async def approve_course(
    course_id: int,
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    course.approved = True
    course.published_at = func.now()
    db.commit()
    
    return {"message": "Course approved successfully"}

@router.post("/courses/{course_id}/reject")
async def reject_course(
    course_id: int,
    reason: str,
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    course.published = False
    db.commit()
    
    # Notify instructor
    notification = models.Notification(
        user_id=course.instructor_id,
        type="course_rejected",
        title="Course Rejected",
        message=f"Your course '{course.title}' was rejected. Reason: {reason}"
    )
    db.add(notification)
    db.commit()
    
    return {"message": "Course rejected"}

@router.get("/users")
async def get_users(
    role: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(models.User)
    
    if role:
        query = query.filter(models.User.role == role)
    
    if search:
        query = query.filter(
            (models.User.username.ilike(f"%{search}%")) |
            (models.User.email.ilike(f"%{search}%")) |
            (models.User.full_name.ilike(f"%{search}%"))
        )
    
    total = query.count()
    users = query.offset((page - 1) * limit).limit(limit).all()
    
    return {
        "users": users,
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit
    }

@router.post("/users/{user_id}/toggle-status")
async def toggle_user_status(
    user_id: int,
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot toggle your own status")
    
    user.is_active = not user.is_active
    db.commit()
    
    return {"message": f"User {'activated' if user.is_active else 'deactivated'} successfully"}

@router.post("/users/{user_id}/make-instructor")
async def make_instructor(
    user_id: int,
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.role = "instructor"
    db.commit()
    
    return {"message": "User is now an instructor"}

@router.get("/reports/earnings")
async def get_earnings_report(
    period: str = "monthly",  # daily, weekly, monthly, yearly
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    if period == "daily":
        group_by = func.date(models.Payment.completed_at)
    elif period == "weekly":
        group_by = func.strftime('%Y-%W', models.Payment.completed_at)
    elif period == "monthly":
        group_by = func.strftime('%Y-%m', models.Payment.completed_at)
    else:
        group_by = func.strftime('%Y', models.Payment.completed_at)
    
    earnings = db.query(
        group_by.label('period'),
        func.sum(models.Payment.amount).label('total'),
        func.count(models.Payment.id).label('transactions')
    ).filter(
        models.Payment.status == 'completed'
    ).group_by('period').order_by('period').all()
    
    return [{"period": e[0], "total": float(e[1]), "transactions": e[2]} for e in earnings]

@router.get("/reports/popular-courses")
async def get_popular_courses(
    limit: int = 10,
    current_user: models.User = Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    courses = db.query(
        models.Course.id,
        models.Course.title,
        models.Course.instructor_id,
        models.User.full_name.label('instructor_name'),
        models.Course.total_students,
        models.Course.average_rating,
        models.Course.total_reviews,
        func.sum(models.PaymentItem.price).label('revenue')
    ).join(
        models.User, models.Course.instructor_id == models.User.id
    ).outerjoin(
        models.PaymentItem, models.Course.id == models.PaymentItem.course_id
    ).group_by(
        models.Course.id
    ).order_by(
        models.Course.total_students.desc()
    ).limit(limit).all()
    
    return [
        {
            "id": c[0],
            "title": c[1],
            "instructor_id": c[2],
            "instructor_name": c[3],
            "students": c[4],
            "rating": c[5],
            "reviews": c[6],
            "revenue": float(c[7] or 0)
        }
        for c in courses
    ]