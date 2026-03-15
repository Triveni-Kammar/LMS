from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from . import models
from .auth import get_password_hash
from .config import settings
from datetime import datetime, timedelta
import random

def seed_database():
    db = SessionLocal()
    
    try:
        # Create admin user
        admin = db.query(models.User).filter(
            models.User.email == settings.ADMIN_EMAIL
        ).first()
        
        if not admin:
            admin = models.User(
                email=settings.ADMIN_EMAIL,
                username="admin",
                full_name="System Administrator",
                hashed_password=get_password_hash(settings.ADMIN_PASSWORD),
                role="admin",
                is_verified=True,
                email_verified=True
            )
            db.add(admin)
            print("✅ Admin user created")
        
        # Create sample instructor
        instructor = db.query(models.User).filter(
            models.User.email == "instructor@example.com"
        ).first()
        
        if not instructor:
            instructor = models.User(
                email="instructor@example.com",
                username="instructor",
                full_name="John Instructor",
                hashed_password=get_password_hash("Instructor@123"),
                role="instructor",
                bio="Experienced instructor with 10+ years in web development",
                headline="Senior Web Developer & Instructor",
                website="https://example.com",
                social_links={"twitter": "@instructor", "linkedin": "instructor"},
                is_verified=True,
                email_verified=True
            )
            db.add(instructor)
            print("✅ Sample instructor created")
        
        # Create sample student
        student = db.query(models.User).filter(
            models.User.email == "student@example.com"
        ).first()
        
        if not student:
            student = models.User(
                email="student@example.com",
                username="student",
                full_name="Jane Student",
                hashed_password=get_password_hash("Student@123"),
                role="student",
                is_verified=True,
                email_verified=True
            )
            db.add(student)
            print("✅ Sample student created")
        
        db.commit()
        
        # Create sample courses
        courses = [
            {
                "title": "Advanced Python Programming",
                "subtitle": "Master Python with hands-on projects",
                "description": "Learn advanced Python concepts including decorators, generators, async programming, and design patterns.",
                "category": "Programming",
                "level": "advanced",
                "price": 89.99,
                "instructor_id": instructor.id,
                "what_you_learn": [
                    "Master advanced Python concepts",
                    "Build real-world applications",
                    "Understand async programming",
                    "Write clean, maintainable code"
                ],
                "requirements": [
                    "Basic Python knowledge",
                    "Familiarity with OOP concepts"
                ]
            },
            {
                "title": "Complete Web Development Bootcamp",
                "subtitle": "Learn HTML, CSS, JavaScript, React, Node.js",
                "description": "Comprehensive web development course covering frontend and backend technologies.",
                "category": "Web Development",
                "level": "beginner",
                "price": 94.99,
                "instructor_id": instructor.id,
                "what_you_learn": [
                    "Build responsive websites",
                    "Create dynamic web applications",
                    "Work with databases",
                    "Deploy applications to cloud"
                ],
                "requirements": [
                    "No prior coding experience needed"
                ]
            },
            {
                "title": "Data Science & Machine Learning",
                "subtitle": "From zero to hero in data science",
                "description": "Complete data science course covering Python, pandas, scikit-learn, and deep learning.",
                "category": "Data Science",
                "level": "intermediate",
                "price": 99.99,
                "instructor_id": instructor.id,
                "what_you_learn": [
                    "Data analysis with pandas",
                    "Machine learning algorithms",
                    "Deep learning with TensorFlow",
                    "Data visualization"
                ],
                "requirements": [
                    "Basic Python knowledge",
                    "High school mathematics"
                ]
            }
        ]
        
        for course_data in courses:
            existing = db.query(models.Course).filter(
                models.Course.title == course_data["title"]
            ).first()
            
            if not existing:
                course = models.Course(
                    **course_data,
                    published=True,
                    approved=True,
                    featured=True,
                    published_at=datetime.now(),
                    thumbnail="https://res.cloudinary.com/demo/image/upload/v1/sample.jpg",
                    total_students=random.randint(100, 1000),
                    total_reviews=random.randint(50, 500),
                    average_rating=round(random.uniform(4.0, 5.0), 1)
                )
                db.add(course)
                print(f"✅ Course created: {course_data['title']}")
        
        db.commit()
        
        # Create sample coupons
        coupons = [
            {
                "code": "WELCOME10",
                "description": "Welcome discount for new users",
                "discount_type": "percentage",
                "discount_value": 10,
                "max_uses": 1000,
                "valid_from": datetime.now(),
                "valid_until": datetime.now() + timedelta(days=30),
                "is_active": True
            },
            {
                "code": "SAVE20",
                "description": "20% off on all courses",
                "discount_type": "percentage",
                "discount_value": 20,
                "max_uses": 500,
                "valid_from": datetime.now(),
                "valid_until": datetime.now() + timedelta(days=15),
                "is_active": True
            }
        ]
        
        for coupon_data in coupons:
            existing = db.query(models.Coupon).filter(
                models.Coupon.code == coupon_data["code"]
            ).first()
            
            if not existing:
                coupon = models.Coupon(**coupon_data)
                db.add(coupon)
                print(f"✅ Coupon created: {coupon_data['code']}")
        
        db.commit()
        
        print("\n🎉 Database seeded successfully!")
        print(f"Admin email: {settings.ADMIN_EMAIL}")
        print(f"Admin password: {settings.ADMIN_PASSWORD}")
        print("Instructor credentials: instructor@example.com / Instructor@123")
        print("Student credentials: student@example.com / Student@123")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    
    finally:
        db.close()

if __name__ == "__main__":
    print("🌱 Seeding database...")
    seed_database()