# 🎓 Kayfa · كيف

> **An Agentic Learning Platform for Intelligent Academic Support**

Kayfa is an **agentic learning platform** that provides students with intelligent academic assistance through specialized AI agents.

Students can use an **Academic Help Agent** for explanations and a **Quiz Agent** to generate practice quizzes directly from course material — using either **text or voice**, in **Arabic or English**.

Instructors can view their courses and student grades, while administrators can monitor live activity across both agents.

The platform is fully backed by **MongoDB**, with no mock or fabricated dashboard data. If a collection contains no data, the interface clearly reflects that state.

---

## ✨ Key Features

### 🤖 Agentic AI

- **Academic Help Agent** — provides explanations and academic assistance.
- **Quiz Agent** — generates practice quizzes from actual course material.
- **Supervisor Agent** — intelligently routes incoming requests to the appropriate agent.
- Supports both **Arabic 🇪🇬 and English 🇬🇧** interactions.

### 🎙️ Voice Interaction

- Voice input through the browser.
- Browser-based Speech-to-Text.
- Browser-based Text-to-Speech.
- Arabic and English playback.
- No audio is uploaded to the backend.
- No additional speech API key is required.

### 👨‍🎓 Student Experience

Students can:

- Access their courses.
- Ask academic questions.
- Receive explanations.
- Generate practice quizzes from course material.
- Interact using text or voice.

### 👨‍🏫 Instructor Dashboard

Instructors can:

- View their courses.
- View enrolled students.
- Access student grades.
- Monitor course-related information.

### 🛡️ Admin Dashboard

Administrators can:

- Monitor live activity.
- Track interactions across the Academic Help and Quiz agents.
- View system activity through the administrative interface.

### 🗄️ MongoDB-Backed Data

All application data is connected to MongoDB.

There is **no mock/demo data hardcoded into the UI**.

If a MongoDB collection is empty, the dashboard displays the empty state instead of generating artificial numbers.

---

# 🏗️ Architecture

```text
                         ┌──────────────────────┐
                         │       Student        │
                         │  Text / Voice Input  │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │    FastAPI Backend    │
                         │        / API          │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   Supervisor Agent    │
                         │   Request Routing     │
                         └──────────┬───────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
          ┌──────────────────┐          ┌──────────────────┐
          │ Academic Help    │          │    Quiz Agent    │
          │      Agent       │          │                  │
          └────────┬─────────┘          └────────┬─────────┘
                   │                             │
                   └──────────────┬──────────────┘
                                  ▼
                         ┌──────────────────┐
                         │     MongoDB       │
                         │ Courses / Users   │
                         │ Grades / Activity │
                         └──────────────────┘
```

---

# 📁 Project Structure

```text
kayfa-agentic-lms/
│
├── app/
│   ├── core/
│   │   ├── settings
│   │   └── auth
│   │       ├── JWT
│   │       └── bcrypt
│   │
│   ├── db/
│   │   ├── MongoDB access layer
│   │   └── seed script
│   │
│   ├── agents/
│   │   ├── academic_agent.py
│   │   ├── quiz_agent.py
│   │   └── supervisor.py
│   │
│   ├── services/
│   │   ├── sentiment analysis
│   │   └── activity tracing
│   │
│   └── api/
│       └── main.py
│
├── frontend/
│   ├── templates/
│   │   └── portal.html
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   │
│   │   ├── js/
│   │   │   └── app.js
│   │   │
│   │   └── images/
│   │       └── Kayfa logo & wordmark assets
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

# 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI |
| AI | Agentic AI, Multi-Agent Architecture |
| LLM | Groq |
| Database | MongoDB |
| Authentication | JWT, bcrypt |
| Frontend | HTML, CSS, JavaScript |
| Voice | Web Speech API |
| Containerization | Docker, Docker Compose |
| Architecture | Supervisor + Specialized Agents |

---

# ⚙️ Setup

## 1. Clone the Repository

```bash
git clone https://github.com/nabilmostafa31515/kayfa-agentic-lms.git
cd kayfa-agentic-lms
```

---

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

For an isolated environment, it is recommended to use a virtual environment:

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Then install:

```bash
pip install -r requirements.txt
```

---

# 🔐 Environment Configuration

Create a `.env` file from the provided example:

```bash
cp .env.example .env
```

Then configure the required variables:

```env
MONGO_URI=your_mongodb_connection_string
DATABASE_NAME=your_database_name

JWT_SECRET=your_long_random_secret

ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD=your_admin_password

GROQ_API_KEY=your_groq_api_key
```

### Environment Variables

| Variable | Description |
|---|---|
| `MONGO_URI` | MongoDB connection string |
| `DATABASE_NAME` | MongoDB database name |
| `JWT_SECRET` | Secret used for JWT authentication |
| `ADMIN_USERNAME` | Administrator login username |
| `ADMIN_PASSWORD` | Administrator login password |
| `GROQ_API_KEY` | Groq API key used by the AI agents |

> ⚠️ **Never commit your `.env` file or API keys to GitHub.**

---

# 🌱 Seed the Database

The project includes a seed script for creating initial development data.

Run:

```bash
python -m app.db.seed
```

The seed process creates:

- 2 instructors
- 3 students
- 3 courses
- Real course material used by the Quiz Agent

---

# ▶️ Run the Application

Start the FastAPI server:

```bash
uvicorn app.api.main:app --reload
```

Then open:

```text
http://localhost:8000
```

---

# 🐳 Run with Docker

Make sure Docker Desktop is installed and running.

Build and start the application:

```bash
docker compose up --build
```

After the containers are running, seed the database:

```bash
docker compose exec app python -m app.db.seed
```

---

# 🔑 Demo Accounts

After running the seed script, development accounts are available:

| Role | Username | Password |
|---|---|---|
| Student | `layla.hassan` | `study123` |
| Student | `youssef.ali` | `study123` |
| Instructor | `sarah.ahmed` | `teach123` |
| Admin | Your configured `ADMIN_USERNAME` | Your configured `ADMIN_PASSWORD` |

> **Development only:** Change demo credentials before using the system in a production environment.

---

# 🎙️ Voice Feature

Kayfa's voice functionality runs entirely inside the browser using the **Web Speech API**.

The application uses:

```text
SpeechRecognition
        │
        ▼
   User's Speech
        │
        ▼
      Text
        │
        ▼
    AI Agent
        │
        ▼
      Answer
        │
        ▼
 speechSynthesis
        │
        ▼
    Voice Output
```

### Important

- Audio is not uploaded to the server.
- No additional speech API key is required.
- Arabic and English playback are supported.
- Language is automatically selected for playback.
- Best support is available in **Google Chrome and Microsoft Edge**.
- On unsupported browsers, the microphone button remains hidden.

---

# 🔄 Request Flow

When a student sends a message, the request follows the agentic workflow:

```text
User Message
     │
     ▼
Supervisor Agent
     │
     ├───────────────┐
     │               │
     ▼               ▼
Academic Help     Quiz Agent
    Agent             │
     │                │
     ▼                ▼
Academic          Course Material
Response          Based Quiz
     │                │
     └────────┬───────┘
              ▼
           Student
```

The **Supervisor Agent** determines which specialized agent should handle the request.

---

# 🧠 Academic Help Agent

The Academic Help Agent is responsible for student-facing academic assistance.

Students can ask questions related to their learning and receive explanations through the platform.

The agent can be accessed through the chat interface using either:

- Text input
- Voice input

---

# 📝 Quiz Agent

The Quiz Agent generates practice quizzes using the material associated with the student's course.

Instead of relying on fabricated questions, the agent works from the course material available to the application.

This creates a more relevant practice experience for students.

---

# 👥 Role-Based Experience

Kayfa provides different experiences based on the authenticated user's role.

```text
                    Kayfa
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
     Student      Instructor       Admin
        │             │             │
        ▼             ▼             ▼
 Academic Help     Courses        Live Activity
 Quiz Generation   Roster        Agent Monitoring
 Voice Support     Grades
```

---

# 🔒 Authentication & Security

The application uses:

- JWT-based authentication
- bcrypt password hashing
- Environment-based configuration
- Role-based access control

The administrator account is configured through environment variables rather than being stored as a MongoDB document.

---

# 📊 Data Integrity

A key design principle of Kayfa is that dashboard information should represent actual application data.

The UI does not contain fabricated random analytics or hardcoded dashboard statistics.

If MongoDB has no records for a particular collection, the corresponding interface displays an appropriate empty state.

---

# 🧪 Development

Check the current Git status:

```bash
git status
```

Stage changes:

```bash
git add .
```

Commit:

```bash
git commit -m "Describe your changes"
```

Push:

```bash
git push origin main
```

---

# 🗺️ Development History

This version of the project represents a rebuilt and connected implementation of the platform.

Previous issues addressed during development included:

- Missing authentication functions
- Frontend API routes that were not implemented by the backend
- Unused speech-recognition model causing unnecessary import failures
- Unused RAG pipeline causing import problems
- Empty `Dockerfile`
- Empty `docker-compose.yml`
- Incomplete dependency definitions
- Fabricated random values in the admin cost analytics interface

The current codebase connects the application end-to-end around **MongoDB**, the **agentic workflow**, and the **Kayfa-branded frontend**.

---

# 🚀 Future Improvements

Potential directions for future development include:

- 📈 Advanced student performance analytics
- 🎯 More personalized learning recommendations
- 🔔 Automated academic intervention alerts
- 📚 Expanded course knowledge bases
- 🧑‍🏫 More instructor tools
- 📊 Advanced administrative analytics
- 🤝 More specialized AI agents
- 🧠 Improved agent evaluation and observability
- ☁️ Production cloud deployment
- 📱 Enhanced mobile experience

---

# 👨‍💻 Author

**Mostafa Nabil**

**Data Scientist & AI Engineer**

Computer Engineering Graduate

### Interests

- Artificial Intelligence
- Agentic AI
- Machine Learning
- Generative AI
- RAG Systems
- Data Science
- AI Automation
- Data Analytics

---

# 🎯 Vision

> **Transform the traditional LMS from a passive learning platform into an intelligent academic companion that can understand students, assist them, and actively support their learning journey.**

---

## ⭐ Support

If you find Kayfa interesting or useful, consider giving the repository a ⭐ on GitHub.
