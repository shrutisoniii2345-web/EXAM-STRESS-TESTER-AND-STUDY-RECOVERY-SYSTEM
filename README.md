# Exam Stress Tester & Study Recovery System

This is a complete, feature-rich web application built with Streamlit designed to help students measure their exam stress levels, diagnose primary stressors, and get tailored study and recovery recommendations. It functions like a personal exam stress coach.

## 🌟 Features

1. **Stress Test Engine**: Computes a scientific stress score (0–100) and groups it into boundaries (Low, Balanced, High, Burnout Risk).
2. **Stress Drivers Diagnostics**: Breaks down the score to visually show what percentage of the stress is coming from Syllabus deficit, Exam proximity, Sleep quality, subjective Anxiety, and Mock trends.
3. **Hybrid AI Coach**: Uses dynamic heuristic reasoning to output detailed coach tips, diagnosis paragraphs, and warm advice. Also supports connecting actual OpenAI or Gemini API keys to upgrade to true LLM coaching.
4. **Adaptive Study Plan & Scheduler**: Recommends daily study hour limits and techniques (Pomodoro, Ultradian Rhythm, active recall) based on stress. Includes an auto-adjusting subject study scheduler.
5. **Interactive Calm Down Zone**: Features a guided Box Breathing bubble using smooth CSS keyframe animations and a synced Javascript timer, plus audio links.
6. **Historical Trend Charts**: Connects to a local JSON tracking database to visualize stress, syllabus completion, sleep quality, and study correlations over time.
7. **Download PDF Report**: Generates a high-quality PDF report summarizing stress profile, diagnostics tables, study guides, warnings, and schedules.

---

## 📁 Project Structure

```
stress_manager/
├── app.py                 # Main Streamlit Dashboard UI & multi-tab layout
├── requirements.txt       # Dependencies
├── README.md              # Documentation
├── stress_history.json    # Local JSON database for tracking stress trends
├── assets/
│   └── styles.css         # Premium custom styling, glassmorphism, and animations
└── utils/
    ├── __init__.py
    ├── engine.py          # Math calculations, categorization, and scheduler adjustments
    ├── coach.py           # Local hybrid coaching engine + API wrappers
    ├── storage.py         # History logger and JSON reader/writer
    └── pdf_generator.py   # Standard FPDF report layout creator
```

---

## 🛠 Setup & Run Instructions

### 1. Install Dependencies
Make sure you have Python 3.8+ installed. Install the requirements in your terminal:
```bash
pip install -r requirements.txt
```

### 2. Launch the Application
Run the Streamlit server from the project directory:
```bash
streamlit run app.py
```

### 3. Open in Browser
The application will automatically launch in your default web browser at:
`http://localhost:8501`

---

## 📊 Sample Test Scenarios

To verify the app's calculation logic and coach outputs:

- **Scenario 1: High Stress Warning**
  - Syllabus Completed: 35%
  - Days Remaining: 5
  - Sleep Quality: 40%
  - Mock Test Trend: Declining
  - Anxiety Level: 75
  - *Expected Outcome*: High Stress / Burnout Risk category, coach recommends low study cap (~3-5 hours), triage study methods, and highlights Sleep and Syllabus as main drivers.

- **Scenario 2: Balanced Eustress**
  - Syllabus Completed: 75%
  - Days Remaining: 20
  - Sleep Quality: 75%
  - Mock Test Trend: Stable
  - Anxiety Level: 35
  - *Expected Outcome*: Balanced stress category, coach advises keeping pace, using 50-10 Pomodoro cycles, and maintains 7 hours study cap.
