from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from .models import RoleEnum

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[RoleEnum] = None
    user_id: Optional[int] = None

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str
    role: RoleEnum = RoleEnum.student

class UserResponse(UserBase):
    id: int
    role: RoleEnum

    class Config:
        from_attributes = True

# Lesson Schemas
class LessonBase(BaseModel):
    title: str
    order_number: int
    youtube_url: str
    duration: int

class LessonCreate(LessonBase):
    pass

class LessonResponse(LessonBase):
    id: int
    section_id: int

    class Config:
        from_attributes = True

# Section Schemas
class SectionBase(BaseModel):
    title: str
    order_number: int

class SectionCreate(SectionBase):
    pass

class SectionResponse(SectionBase):
    id: int
    course_id: int
    lessons: List[LessonResponse] = []

    class Config:
        from_attributes = True

# Course Schemas
class CourseBase(BaseModel):
    title: str
    description: Optional[str] = None
    thumbnail: Optional[str] = None
    category: Optional[str] = None

class CourseCreate(CourseBase):
    pass

class CourseListResponse(CourseBase):
    id: int
    instructor_id: int

    class Config:
        from_attributes = True

class CourseDetailResponse(CourseListResponse):
    instructor: UserResponse
    sections: List[SectionResponse] = []

    class Config:
        from_attributes = True

# Progress Schemas
class ProgressBase(BaseModel):
    lesson_id: int
    completed: bool

class ProgressResponse(ProgressBase):
    id: int
    user_id: int
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

class EnrollmentCreate(BaseModel):
    course_id: int

class EnrollmentResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    enrolled_at: datetime

    class Config:
        from_attributes = True
