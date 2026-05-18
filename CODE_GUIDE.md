# Code Guide

## AI-Powered Personalized Learning Path Generator

**Author:** Ahmed Ziauddin
**Powered by:** EnochTech

---

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Backend Code Structure](#backend-code-structure)
3. [Frontend Code Structure](#frontend-code-structure)
4. [AI Algorithm Explained](#ai-algorithm-explained)
5. [API Reference](#api-reference)
6. [Customization Guide](#customization-guide)
7. [Adding New Features](#adding-new-features)

---

## Architecture Overview

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Browser                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + TS)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  App.tsx     │  │  App.css     │  │  index.tsx   │      │
│  │ (Main UI)    │  │  (Styling)   │  │ (Entry)      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST API
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    main.py                            │   │
│  │  ┌────────────┐  ┌──────────────┐  ┌─────────────┐  │   │
│  │  │ API Routes │  │ AI Algorithm │  │ Data Models │  │   │
│  │  └────────────┘  └──────────────┘  └─────────────┘  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │  Courses DB  │
                  │  (In-Memory) │
                  └──────────────┘
```

### Technology Stack

**Backend:**
- FastAPI (Web Framework)
- Pydantic (Data Validation)
- NumPy (Numerical Computations)
- Uvicorn (ASGI Server)

**Frontend:**
- React 18
- TypeScript
- Axios (HTTP Client)
- CSS3

**Deployment:**
- Docker
- Docker Compose
- Nginx (Frontend Server)

---

## Backend Code Structure

### File: `backend/main.py`

#### 1. Data Models (Lines 1-50)

```python
class Student(BaseModel):
    """Represents a student profile"""
    name: str
    current_level: str          # beginner, intermediate, advanced
    interests: List[str]
    learning_style: str         # visual, auditory, kinesthetic, reading
    goals: List[str]
    available_hours_per_week: int
    preferred_difficulty: str   # easy, medium, hard
```

**Purpose:** Define the structure for student data with validation

**Usage:**
```python
student = Student(
    name="John Doe",
    current_level="beginner",
    interests=["Python", "AI"],
    learning_style="visual",
    goals=["Get a job"],
    available_hours_per_week=15,
    preferred_difficulty="medium"
)
```

---

#### 2. Course Database (Lines 60-150)

```python
COURSES_DB = [
    {
        "id": "py101",
        "title": "Python Fundamentals",
        "category": "Programming",
        "difficulty": "beginner",
        "duration_hours": 40,
        "prerequisites": [],
        "skills_covered": ["python", "programming basics"],
        "rating": 4.8
    },
    # ... more courses
]
```

**Purpose:** Store available courses (in-memory database)

**Structure:**
- `id`: Unique course identifier
- `title`: Course name
- `category`: Subject area
- `difficulty`: beginner/intermediate/advanced
- `duration_hours`: Total course hours
- `prerequisites`: Required course IDs
- `skills_covered`: Skills taught
- `rating`: User rating (1-5)

---

#### 3. AI Recommendation Algorithm

##### Function: `build_learning_path()` (Lines 200-280)

**Step 1: Filter and Score Courses**

```python
def build_learning_path(student: Student) -> List[dict]:
    # Extract student interests
    interest_keywords = [interest.lower() for interest in student.interests]

    # Score each course
    scored_courses = []
    for course in available_courses:
        score = 0.0

        # Interest matching (30 points)
        for interest in interest_keywords:
            if interest in course["category"].lower():
                score += 30
            for skill in course["skills_covered"]:
                if interest in skill.lower():
                    score += 10

        # Difficulty matching (20 points)
        difficulty_map = {"beginner": 1, "intermediate": 2, "advanced": 3}
        student_level = difficulty_map.get(student.current_level, 1)
        course_level = difficulty_map.get(course["difficulty"], 1)

        if course_level <= student_level + 1:
            score += 20

        # Preferred difficulty bonus (15 points)
        if course["difficulty"] == student.preferred_difficulty:
            score += 15

        # Rating bonus (up to 25 points)
        score += course["rating"] * 5

        scored_courses.append((score, course))
```

**How It Works:**
1. Converts interests to lowercase for matching
2. Assigns points based on:
   - Interest alignment (30 pts for category, 10 pts per skill)
   - Difficulty appropriateness (20 pts)
   - Preference match (15 pts)
   - Course quality/rating (up to 25 pts)

**Step 2: Sort and Select Courses**

```python
    # Sort by score
    scored_courses.sort(reverse=True, key=lambda x: x[0])

    # Select courses respecting prerequisites
    selected_courses = []
    completed_prerequisites = set()
    total_hours = 0
    max_hours = student.available_hours_per_week * 12  # 12 weeks max

    for score, course in scored_courses:
        # Check prerequisites
        prerequisites_met = all(
            prereq in completed_prerequisites
            for prereq in course["prerequisites"]
        )

        # Check time constraint
        if total_hours + course["duration_hours"] > max_hours:
            continue

        if prerequisites_met and len(selected_courses) < 5:
            selected_courses.append(course)
            completed_prerequisites.add(course["id"])
            total_hours += course["duration_hours"]

    return selected_courses
```

**Logic:**
1. Sort courses by score (highest first)
2. Iterate through sorted courses
3. Only select if:
   - Prerequisites are met
   - Fits within time budget
   - Haven't reached max (5 courses)
4. Track completed courses for prerequisite checking

---

##### Function: `calculate_personalization_score()` (Lines 150-200)

```python
def calculate_personalization_score(student: Student, courses: List[dict]) -> float:
    score = 0.0

    # Interest alignment (40% weight)
    interest_match = sum(
        1 for course in courses
        for interest in student.interests
        if interest.lower() in course["category"].lower() or
        interest.lower() in " ".join(course["skills_covered"]).lower()
    )
    interest_score = min(interest_match / len(courses), 1.0) * 0.4
    score += interest_score

    # Difficulty alignment (30% weight)
    difficulty_match = sum(
        1 for course in courses
        if course["difficulty"] == student.preferred_difficulty
    )
    difficulty_score = (difficulty_match / len(courses)) * 0.3
    score += difficulty_score

    # Time feasibility (20% weight)
    total_hours = sum(course["duration_hours"] for course in courses)
    weeks_needed = total_hours / student.available_hours_per_week
    time_score = min(1.0, 12 / max(weeks_needed, 1)) * 0.2
    score += time_score

    # Rating quality (10% weight)
    avg_rating = np.mean([course["rating"] for course in courses])
    rating_score = (avg_rating / 5.0) * 0.1
    score += rating_score

    return round(score * 100, 2)  # Convert to percentage
```

**Scoring Breakdown:**
- **40%** - How well courses match interests
- **30%** - How well difficulty matches preference
- **20%** - Time feasibility (prefer <12 weeks)
- **10%** - Average course quality

---

#### 4. API Endpoints

##### GET `/` - Root Endpoint

```python
@app.get("/")
def read_root():
    return {
        "message": "AI-Powered Personalized Learning Path Generator",
        "author": "Ahmed Ziauddin",
        "powered_by": "EnochTech",
        "version": "1.0.0"
    }
```

**Purpose:** Basic info about the API

---

##### GET `/health` - Health Check

```python
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }
```

**Purpose:** Monitor service health

---

##### POST `/generate-learning-path` - Main AI Endpoint

```python
@app.post("/generate-learning-path", response_model=LearningPath)
def generate_learning_path(student: Student):
    # Build personalized path
    recommended_courses = build_learning_path(student)

    # Calculate metrics
    total_hours = sum(course["duration_hours"] for course in recommended_courses)
    total_weeks = int(np.ceil(total_hours / student.available_hours_per_week))

    # Calculate personalization score
    personalization_score = calculate_personalization_score(
        student, recommended_courses
    )

    # Generate reasoning
    reasoning = generate_reasoning(student, recommended_courses)

    # Return learning path
    return LearningPath(
        student_name=student.name,
        recommended_courses=[Course(**c) for c in recommended_courses],
        total_duration_weeks=total_weeks,
        personalization_score=personalization_score,
        reasoning=reasoning
    )
```

**Input:** Student profile (JSON)
**Output:** Personalized learning path with courses
**Process:**
1. Generate course recommendations
2. Calculate duration
3. Compute personalization score
4. Create explanation
5. Return structured response

---

## Frontend Code Structure

### File: `frontend/src/App.tsx`

#### 1. State Management (Lines 40-60)

```typescript
const [studentProfile, setStudentProfile] = useState<StudentProfile>({
    name: '',
    current_level: 'beginner',
    interests: [],
    learning_style: 'visual',
    goals: [],
    available_hours_per_week: 10,
    preferred_difficulty: 'medium'
});

const [learningPath, setLearningPath] = useState<LearningPath | null>(null);
const [loading, setLoading] = useState(false);
const [error, setError] = useState('');
```

**State Variables:**
- `studentProfile`: Current form data
- `learningPath`: API response (recommendations)
- `loading`: Request in progress
- `error`: Error messages

---

#### 2. Form Handlers

```typescript
const handleAddInterest = () => {
    if (interestInput.trim() && !studentProfile.interests.includes(interestInput.trim())) {
        setStudentProfile({
            ...studentProfile,
            interests: [...studentProfile.interests, interestInput.trim()]
        });
        setInterestInput('');
    }
};
```

**Purpose:** Add tags to interests array

---

#### 3. API Integration (Lines 100-130)

```typescript
const handleGenerateLearningPath = async () => {
    // Validation
    if (!studentProfile.name.trim()) {
        setError('Please enter your name');
        return;
    }

    setLoading(true);
    setError('');

    try {
        // Call API
        const response = await axios.post(
            `${API_URL}/generate-learning-path`,
            studentProfile
        );

        // Set results
        setLearningPath(response.data);
    } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to generate learning path');
    } finally {
        setLoading(false);
    }
};
```

**Flow:**
1. Validate form data
2. Set loading state
3. POST to backend API
4. Handle success/error
5. Update UI

---

#### 4. UI Components

**Form Section:**
```tsx
<div className="form-container">
    <h2>Tell Us About Yourself</h2>

    {/* Name Input */}
    <input
        type="text"
        value={studentProfile.name}
        onChange={(e) => setStudentProfile({...studentProfile, name: e.target.value})}
    />

    {/* Interests Tags */}
    <div className="tags-container">
        {studentProfile.interests.map((interest) => (
            <span className="tag">
                {interest}
                <button onClick={() => handleRemoveInterest(interest)}>×</button>
            </span>
        ))}
    </div>
</div>
```

**Results Section:**
```tsx
<div className="results-container">
    <h2>Your Personalized Learning Path</h2>
    <div className="score-badge">
        Personalization Score: {learningPath.personalization_score}%
    </div>

    {/* Course Cards */}
    {learningPath.recommended_courses.map((course, index) => (
        <div className="course-card">
            <h3>{course.title}</h3>
            <p>{course.description}</p>
            {/* ... more course details */}
        </div>
    ))}
</div>
```

---

## AI Algorithm Explained

### Input Processing

```
Student Profile:
├── Name: "Sarah Johnson"
├── Level: "beginner"
├── Interests: ["Data Science", "Python"]
├── Style: "visual"
├── Goals: ["Get a job in AI"]
├── Hours/Week: 15
└── Preferred Difficulty: "intermediate"
```

### Step-by-Step Process

**Step 1: Interest Extraction**
```python
interest_keywords = ["data science", "python"]
```

**Step 2: Course Scoring**

For each course:
```
Python Fundamentals:
  + 30 (interest "python" matches category)
  + 10 (interest "python" in skills)
  + 20 (difficulty appropriate)
  + 0  (not preferred difficulty)
  + 24 (rating 4.8 × 5)
  ────
  = 84 points

Data Science with Python:
  + 30 (interest "data science" matches)
  + 10 (interest "python" in skills)
  + 0  (too advanced for beginner)
  + 15 (matches preferred difficulty)
  + 23.5 (rating 4.7 × 5)
  ────
  = 78.5 points
```

**Step 3: Sorting**
```
Sorted by score:
1. Python Fundamentals (84)
2. Data Science with Python (78.5)
3. Database Fundamentals (65)
...
```

**Step 4: Selection with Constraints**
```
Selected Courses:
1. Python Fundamentals
   - Prerequisites: ✓ (none)
   - Time budget: 40h (✓ within 180h limit)
   - Add to path

2. Data Science with Python
   - Prerequisites: ✗ (needs py101)
   - Skip for now

3. Database Fundamentals
   - Prerequisites: ✓
   - Time budget: 75h (✓ within limit)
   - Add to path
```

**Step 5: Calculate Metrics**
```
Total Duration: 75 hours
Weeks Needed: 75 ÷ 15 = 5 weeks
Personalization Score: 87.3%
```

---

## API Reference

### Request Example

```bash
curl -X POST http://localhost:8000/generate-learning-path \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Sarah Johnson",
    "current_level": "beginner",
    "interests": ["Data Science", "Python"],
    "learning_style": "visual",
    "goals": ["Get a job in AI"],
    "available_hours_per_week": 15,
    "preferred_difficulty": "intermediate"
  }'
```

### Response Example

```json
{
  "student_name": "Sarah Johnson",
  "recommended_courses": [
    {
      "id": "py101",
      "title": "Python Fundamentals",
      "description": "Learn Python from scratch",
      "category": "Programming",
      "difficulty": "beginner",
      "duration_hours": 40,
      "prerequisites": [],
      "skills_covered": ["python", "programming basics"],
      "rating": 4.8
    }
  ],
  "total_duration_weeks": 5,
  "personalization_score": 87.3,
  "reasoning": "Courses align with your interests..."
}
```

---

## Customization Guide

### Adding New Courses

Edit `backend/main.py`:

```python
COURSES_DB.append({
    "id": "new_course_id",
    "title": "Your Course Title",
    "description": "Course description",
    "category": "Category Name",
    "difficulty": "beginner",  # or intermediate, advanced
    "duration_hours": 50,
    "prerequisites": ["required_course_id"],  # or []
    "skills_covered": ["skill1", "skill2"],
    "rating": 4.5
})
```

### Modifying Algorithm Weights

In `calculate_personalization_score()`:

```python
# Current weights:
interest_score = min(interest_match / len(courses), 1.0) * 0.4  # 40%
difficulty_score = (difficulty_match / len(courses)) * 0.3       # 30%
time_score = min(1.0, 12 / max(weeks_needed, 1)) * 0.2         # 20%
rating_score = (avg_rating / 5.0) * 0.1                         # 10%

# Change to prioritize time:
interest_score = ... * 0.3   # 30%
difficulty_score = ... * 0.2 # 20%
time_score = ... * 0.4       # 40% (increased)
rating_score = ... * 0.1     # 10%
```

### Changing UI Colors

Edit `frontend/src/App.css`:

```css
/* Primary gradient */
.header h1 {
  color: #667eea;  /* Change to your color */
}

.btn-generate {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  /* Change gradient colors */
}
```

### Adding New API Endpoints

In `backend/main.py`:

```python
@app.get("/your-new-endpoint")
def your_new_function():
    # Your logic here
    return {"result": "data"}
```

---

## Adding New Features

### Example: Add User Progress Tracking

**Backend (main.py):**

```python
# New data model
class UserProgress(BaseModel):
    user_id: str
    completed_courses: List[str]
    current_course: str
    progress_percentage: float

# New endpoint
@app.post("/update-progress")
def update_progress(progress: UserProgress):
    # Save to database
    return {"status": "updated"}
```

**Frontend (App.tsx):**

```typescript
// New state
const [progress, setProgress] = useState<UserProgress | null>(null);

// New function
const updateProgress = async (courseId: string) => {
    await axios.post(`${API_URL}/update-progress`, {
        user_id: "123",
        completed_courses: ["py101"],
        current_course: courseId,
        progress_percentage: 50.0
    });
};
```

---

## Code Best Practices

### Backend

1. **Always validate input:**
   ```python
   if not student.interests:
       raise HTTPException(status_code=400, detail="Interests required")
   ```

2. **Use type hints:**
   ```python
   def process_data(student: Student) -> LearningPath:
       ...
   ```

3. **Handle errors gracefully:**
   ```python
   try:
       result = risky_operation()
   except Exception as e:
       raise HTTPException(status_code=500, detail=str(e))
   ```

### Frontend

1. **Always handle loading states:**
   ```typescript
   if (loading) return <LoadingSpinner />;
   if (error) return <ErrorMessage message={error} />;
   ```

2. **Validate before API calls:**
   ```typescript
   if (!formData.name.trim()) {
       setError("Name required");
       return;
   }
   ```

3. **Use TypeScript types:**
   ```typescript
   interface Student {
       name: string;
       level: "beginner" | "intermediate" | "advanced";
   }
   ```

---

## Testing Your Code

### Backend Test

```python
import requests

response = requests.post("http://localhost:8000/generate-learning-path", json={
    "name": "Test User",
    "current_level": "beginner",
    "interests": ["Python"],
    "learning_style": "visual",
    "goals": ["Learn"],
    "available_hours_per_week": 10,
    "preferred_difficulty": "beginner"
})

assert response.status_code == 200
assert "recommended_courses" in response.json()
```

### Frontend Test

Use React Testing Library or manually test:
1. Fill all form fields
2. Click "Generate"
3. Verify results display
4. Test error cases

---

**Happy Coding!** 💻

For questions, refer to the comprehensive README.md or DEPLOYMENT_GUIDE.md
