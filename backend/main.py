"""
AI-Powered Personalized Learning Path Generator
Author: Ahmed Ziauddin
Powered by: EnochTech
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import math
from datetime import datetime
import uvicorn

app = FastAPI(
    title="AI Learning Path Generator",
    description="Personalized course recommendations tailored for each student",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data Models
class Student(BaseModel):
    name: str
    current_level: str  # beginner, intermediate, advanced
    interests: List[str]
    learning_style: str  # visual, auditory, kinesthetic, reading
    goals: List[str]
    available_hours_per_week: int
    preferred_difficulty: str  # easy, medium, hard

class Course(BaseModel):
    id: str
    title: str
    description: str
    category: str
    difficulty: str
    duration_hours: int
    prerequisites: List[str]
    skills_covered: List[str]
    rating: float

class LearningPath(BaseModel):
    student_name: str
    recommended_courses: List[Course]
    total_duration_weeks: int
    personalization_score: float
    reasoning: str

# Sample course database
COURSES_DB = [
    {
        "id": "py101",
        "title": "Python Fundamentals",
        "description": "Learn Python programming from scratch",
        "category": "Programming",
        "difficulty": "beginner",
        "duration_hours": 40,
        "prerequisites": [],
        "skills_covered": ["python", "programming basics", "data types"],
        "rating": 4.8
    },
    {
        "id": "ds201",
        "title": "Data Science with Python",
        "description": "Master data analysis and visualization",
        "category": "Data Science",
        "difficulty": "intermediate",
        "duration_hours": 60,
        "prerequisites": ["py101"],
        "skills_covered": ["pandas", "numpy", "matplotlib", "data analysis"],
        "rating": 4.7
    },
    {
        "id": "ml301",
        "title": "Machine Learning Advanced",
        "description": "Deep dive into ML algorithms and applications",
        "category": "Machine Learning",
        "difficulty": "advanced",
        "duration_hours": 80,
        "prerequisites": ["ds201"],
        "skills_covered": ["scikit-learn", "tensorflow", "neural networks", "deep learning"],
        "rating": 4.9
    },
    {
        "id": "web101",
        "title": "Web Development Basics",
        "description": "HTML, CSS, and JavaScript fundamentals",
        "category": "Web Development",
        "difficulty": "beginner",
        "duration_hours": 50,
        "prerequisites": [],
        "skills_covered": ["html", "css", "javascript", "responsive design"],
        "rating": 4.6
    },
    {
        "id": "react201",
        "title": "React.js Development",
        "description": "Build modern web applications with React",
        "category": "Web Development",
        "difficulty": "intermediate",
        "duration_hours": 55,
        "prerequisites": ["web101"],
        "skills_covered": ["react", "hooks", "state management", "component design"],
        "rating": 4.8
    },
    {
        "id": "fs301",
        "title": "Full Stack Development",
        "description": "Complete web application development",
        "category": "Web Development",
        "difficulty": "advanced",
        "duration_hours": 90,
        "prerequisites": ["react201"],
        "skills_covered": ["node.js", "express", "databases", "deployment"],
        "rating": 4.7
    },
    {
        "id": "ai201",
        "title": "Artificial Intelligence Fundamentals",
        "description": "Introduction to AI concepts and techniques",
        "category": "Artificial Intelligence",
        "difficulty": "intermediate",
        "duration_hours": 65,
        "prerequisites": ["py101"],
        "skills_covered": ["ai", "search algorithms", "knowledge representation"],
        "rating": 4.6
    },
    {
        "id": "nlp301",
        "title": "Natural Language Processing",
        "description": "Advanced NLP with transformers and BERT",
        "category": "Artificial Intelligence",
        "difficulty": "advanced",
        "duration_hours": 75,
        "prerequisites": ["ml301"],
        "skills_covered": ["nlp", "transformers", "bert", "text processing"],
        "rating": 4.9
    },
    {
        "id": "cv301",
        "title": "Computer Vision",
        "description": "Image processing and computer vision techniques",
        "category": "Artificial Intelligence",
        "difficulty": "advanced",
        "duration_hours": 70,
        "prerequisites": ["ml301"],
        "skills_covered": ["opencv", "cnn", "image recognition", "object detection"],
        "rating": 4.8
    },
    {
        "id": "db101",
        "title": "Database Fundamentals",
        "description": "Learn SQL and database design",
        "category": "Database",
        "difficulty": "beginner",
        "duration_hours": 35,
        "prerequisites": [],
        "skills_covered": ["sql", "database design", "normalization"],
        "rating": 4.5
    }
]

def calculate_personalization_score(student: Student, courses: List[dict]) -> float:
    """Calculate how well the learning path matches student preferences"""
    score = 0.0
    total_weights = 0.0

    # Interest alignment (weight: 0.4)
    interest_match = sum(1 for course in courses
                        for interest in student.interests
                        if interest.lower() in course["category"].lower() or
                        interest.lower() in " ".join(course["skills_covered"]).lower())
    interest_score = min(interest_match / len(courses), 1.0) * 0.4
    score += interest_score
    total_weights += 0.4

    # Difficulty alignment (weight: 0.3)
    difficulty_match = sum(1 for course in courses
                          if course["difficulty"] == student.preferred_difficulty)
    difficulty_score = (difficulty_match / len(courses)) * 0.3
    score += difficulty_score
    total_weights += 0.3

    # Time feasibility (weight: 0.2)
    total_hours = sum(course["duration_hours"] for course in courses)
    weeks_needed = total_hours / student.available_hours_per_week
    time_score = min(1.0, 12 / max(weeks_needed, 1)) * 0.2  # Prefer paths under 12 weeks
    score += time_score
    total_weights += 0.2

    # Rating quality (weight: 0.1)
    ratings = [course["rating"] for course in courses]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
    rating_score = (avg_rating / 5.0) * 0.1
    score += rating_score
    total_weights += 0.1

    return round(score / total_weights * 100, 2)

def generate_reasoning(student: Student, courses: List[dict]) -> str:
    """Generate explanation for the recommendation"""
    reasons = []

    # Interest-based reasoning
    matched_interests = set()
    for course in courses:
        for interest in student.interests:
            if interest.lower() in course["category"].lower():
                matched_interests.add(interest)

    if matched_interests:
        reasons.append(f"Courses align with your interests in {', '.join(matched_interests)}")

    # Level-based reasoning
    levels = [course["difficulty"] for course in courses]
    if student.current_level in levels:
        reasons.append(f"Includes {student.current_level} level courses matching your current expertise")

    # Goal-based reasoning
    if student.goals:
        reasons.append(f"Designed to help you achieve goals: {', '.join(student.goals[:2])}")

    # Time-based reasoning
    total_hours = sum(course["duration_hours"] for course in courses)
    weeks = total_hours / student.available_hours_per_week
    reasons.append(f"Completable in approximately {int(weeks)} weeks with {student.available_hours_per_week} hours/week")

    return ". ".join(reasons) + "."

def build_learning_path(student: Student) -> List[dict]:
    """AI algorithm to build personalized learning path"""
    selected_courses = []
    available_courses = COURSES_DB.copy()
    completed_prerequisites = set()

    # Step 1: Filter courses by student level and interests
    interest_keywords = [interest.lower() for interest in student.interests]

    # Step 2: Score each course based on relevance
    scored_courses = []
    for course in available_courses:
        score = 0.0

        # Interest matching
        for interest in interest_keywords:
            if interest in course["category"].lower():
                score += 30
            for skill in course["skills_covered"]:
                if interest in skill.lower():
                    score += 10

        # Difficulty matching
        difficulty_map = {"beginner": 1, "intermediate": 2, "advanced": 3}
        student_level = difficulty_map.get(student.current_level, 1)
        course_level = difficulty_map.get(course["difficulty"], 1)

        if course_level <= student_level + 1:  # Allow one level up
            score += 20

        # Preferred difficulty bonus
        if course["difficulty"] == student.preferred_difficulty:
            score += 15

        # Rating bonus
        score += course["rating"] * 5

        scored_courses.append((score, course))

    # Sort by score
    scored_courses.sort(reverse=True, key=lambda x: x[0])

    # Step 3: Select courses respecting prerequisites
    total_hours = 0
    max_hours = student.available_hours_per_week * 12  # 12 weeks max

    for score, course in scored_courses:
        # Check prerequisites
        prerequisites_met = all(prereq in completed_prerequisites for prereq in course["prerequisites"])

        # Check time constraint
        if total_hours + course["duration_hours"] > max_hours:
            continue

        if prerequisites_met and len(selected_courses) < 5:  # Max 5 courses
            selected_courses.append(course)
            completed_prerequisites.add(course["id"])
            total_hours += course["duration_hours"]

    # Ensure at least 2 courses
    if len(selected_courses) < 2:
        selected_courses = [course for _, course in scored_courses[:2]]

    return selected_courses

@app.get("/")
def read_root():
    return {
        "message": "AI-Powered Personalized Learning Path Generator",
        "author": "Ahmed Ziauddin",
        "powered_by": "EnochTech",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/courses")
def get_all_courses():
    """Get all available courses"""
    return {"courses": COURSES_DB, "total": len(COURSES_DB)}

@app.post("/generate-learning-path", response_model=LearningPath)
def generate_learning_path(student: Student):
    """Generate personalized learning path for a student"""
    try:
        # Build personalized learning path
        recommended_courses = build_learning_path(student)

        # Calculate metrics
        total_hours = sum(course["duration_hours"] for course in recommended_courses)
        total_weeks = math.ceil(total_hours / student.available_hours_per_week)

        # Calculate personalization score
        personalization_score = calculate_personalization_score(student, recommended_courses)

        # Generate reasoning
        reasoning = generate_reasoning(student, recommended_courses)

        # Convert to Course objects
        course_objects = [Course(**course) for course in recommended_courses]

        return LearningPath(
            student_name=student.name,
            recommended_courses=course_objects,
            total_duration_weeks=total_weeks,
            personalization_score=personalization_score,
            reasoning=reasoning
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating learning path: {str(e)}")

@app.get("/categories")
def get_categories():
    """Get all available course categories"""
    categories = list(set(course["category"] for course in COURSES_DB))
    return {"categories": categories}

@app.get("/statistics")
def get_statistics():
    """Get platform statistics"""
    total_courses = len(COURSES_DB)
    categories = len(set(course["category"] for course in COURSES_DB))
    ratings = [course["rating"] for course in COURSES_DB]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
    total_hours = sum(course["duration_hours"] for course in COURSES_DB)

    return {
        "total_courses": total_courses,
        "total_categories": categories,
        "average_rating": round(avg_rating, 2),
        "total_content_hours": total_hours,
        "difficulty_distribution": {
            "beginner": len([c for c in COURSES_DB if c["difficulty"] == "beginner"]),
            "intermediate": len([c for c in COURSES_DB if c["difficulty"] == "intermediate"]),
            "advanced": len([c for c in COURSES_DB if c["difficulty"] == "advanced"])
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
