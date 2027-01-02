 <div align="center">

# 🌄 SmartSlot

### Intelligent University Timetable Generator & Smart Assistant

**Making university scheduling smarter, simpler, and more efficient.**

An intelligent timetable generation and management system developed for the School of Computing using Fall 2026 academic data.

[🚀 Launch SmartSlot](https://smartslot-jglexjw3uyqlyyblyybad9.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20Application-FF4B4B?logo=streamlit&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--Learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white)
![Project](https://img.shields.io/badge/Project-Semester%20Project-blue)

| 📚 610 Classes | ⚡ Intelligent Optimization | 🎙️ Voice Assistant |
|:---:|:---:|:---:|

</div>

---

## 📖 About SmartSlot

Managing a university timetable is a complex task involving hundreds of classes, multiple teachers, student groups, classrooms, and scheduling restrictions. Even a small scheduling conflict can affect the entire academic routine.

**SmartSlot** is designed to simplify this process through intelligent timetable generation, optimization algorithms, and an interactive web-based interface.

It automatically generates and improves university timetables while considering scheduling constraints and reducing unnecessary gaps, waiting time, and classroom travel problems.

Along with timetable generation, SmartSlot provides a smart assistant that helps students access their schedules, ask questions about classes, and interact with the system through text or voice.

The goal is to make university timetable management more organized, accessible, and efficient.

## ✨ Key Features

SmartSlot combines intelligent scheduling, timetable management, and machine learning in one platform.

### 1. 🧠 Intelligent Timetable Generation

- Automatically generates a complete university timetable using academic scheduling data.
- Handles 610 classes across multiple student groups, teachers, and classrooms.
- Assigns suitable rooms, days, and time slots while following scheduling constraints.
- Prevents teachers, student groups, and classrooms from being assigned to multiple classes at the same time.
- Supports timetable generation from scratch through an automated scheduling process.

### 2. ⚡ Advanced Timetable Optimization

- Uses multiple algorithms to generate and improve timetable arrangements.
- Applies backtracking to handle difficult scheduling situations and resolve blocking assignments.
- Uses hill climbing to improve an existing schedule through random moves and swaps.
- Reduces student waiting time and unnecessary free periods.
- Minimizes long gaps between classes.
- Reduces impossible walks between classrooms for students and teachers.
- Evaluates different scheduling approaches to identify the most effective solution.

### 3. 📅 Interactive Timetable Viewer

- Search for a particular student section or batch.
- View complete weekly class schedules.
- Explore the original university timetable alongside the SmartSlot-generated timetable.
- Access timetable information through an easy-to-use web interface.
- Quickly check class days and timings without manually searching through timetable files.

### 4. 🎙️ AI-Powered Smart Assistant

SmartSlot includes an intelligent assistant that helps students interact with timetable information using natural language.

- Ask questions about classes, schedules, and available time slots.
- Enter questions in English using text input.
- Use voice input to ask timetable-related questions.
- Identify timetable-related questions using a machine learning model.
- Uses TF-IDF for text feature extraction and Logistic Regression for question classification.
- Provides timetable assistance without requiring users to manually search through the complete schedule.

**Assistant Model Performance:**

| Model | Accuracy |
|:---|---:|
| Keyword-Based Approach | 66.7% |
| **TF-IDF + Logistic Regression** | **95.8%** |

### 5. ⏰ Smart Free-Time Checking

SmartSlot helps students make better use of the time between their classes.

- Check whether there is enough time for lunch or prayer.
- Check available time between scheduled classes.
- Get assistance with simple time-related questions.
- Make it easier to understand how much free time is available during the academic day.

### 6. 🛠️ Timetable Management

SmartSlot also provides additional management functionality for handling timetable changes.

- Add extra classes to the timetable.
- Manage class cancellations.
- Schedule seminars for selected dates.
- View weekly classes and updated schedules.
- Update an existing timetable while attempting to preserve its previous arrangements.
- Minimize unnecessary changes when new events are introduced.

### 7. 🔄 Intelligent Timetable Updates

Unlike generating a completely new schedule every time a change is required, SmartSlot provides an update mechanism that works with the existing timetable.

- Maintains the current timetable as the starting point.
- Accommodates newly added or modified events.
- Attempts to keep existing class arrangements unchanged.
- Moves as few classes as possible while updating the schedule.

---

## 🌐 Live Web Application

Experience SmartSlot through its interactive web application:

### [🚀 Open SmartSlot](https://smartslot-jglexjw3uyqlyyblyybad9.streamlit.app/)

The application brings the main project functionalities together in one place, allowing users to explore schedules, interact with the assistant, and access timetable management features.

**Application Highlights:**

- Interactive timetable search and viewing.
- Original and optimized timetable comparison.
- Text-based and voice-based assistant.
- Smart free-time checking.
- Additional class and event management.
- Weekly schedule access.

## ⚙️ How SmartSlot Works

SmartSlot follows a structured process to generate, optimize, and manage university timetables.

1. **Input Data:** Reads academic scheduling information, including classes, teachers, student groups, rooms, and unavailable time slots.
2. **Initial Scheduling:** Creates an initial timetable using the baseline scheduling approach.
3. **Constraint Checking:** Checks room availability, teacher availability, student group conflicts, and scheduling restrictions.
4. **Optimization:** Applies backtracking and hill climbing to improve the timetable.
5. **Evaluation:** Calculates the optimization score and measures waiting time, long gaps, impossible walks, and heavy student-group days.
6. **Timetable Output:** Saves the generated timetable for further use.
7. **User Interaction:** Makes timetable information accessible through the web application and smart assistant.

## 🧩 Algorithms & Techniques

| Algorithm / Technique | Role in SmartSlot |
|:---|:---|
| Baseline Scheduling | Assigns classes to the first available day, time, and room. |
| Backtracking | Handles difficult assignments and reconsiders blocking classes. |
| Hill Climbing | Improves timetable quality through random moves and swaps. |
| TF-IDF | Converts text questions into numerical features. |
| Logistic Regression | Classifies questions for the smart assistant. |
| Keyword Matching | Provides a baseline approach for assistant evaluation. |

### Optimization Strategy

**Hard Constraints:**

- No teacher can be assigned to two classes simultaneously.
- No student group can have overlapping classes.
- No classroom can host two classes simultaneously.
- Classes must use the appropriate room type.
- Scheduling is restricted to Monday–Friday.
- Available scheduling hours are 09:00 AM–05:00 PM.
- Unavailable slots specified in `data/unavailable.csv` must remain empty.

**Optimization Penalties:**

| Scheduling Issue | Penalty |
|:---|---:|
| Student impossible walk | 100 |
| Long gap of 2 hours or more | 50 |
| Each wasted waiting minute | 1 |
| Teacher impossible walk | 100 |
| Student group day exceeding 6 hours | 100 |

The optimization process aims to minimize the overall penalty score. A lower score represents a more efficient timetable.

## 📊 Performance & Results

SmartSlot was tested using all **610 classes** from the Fall 2026 academic dataset.

Four timetable configurations were evaluated to compare their performance.

| Scheduling Method | Score ↓ | Waiting Minutes ↓ | Long Gaps ↓ | Impossible Walks (Students / Teachers) | Heavy Days ↓ |
|:---|---:|---:|---:|:---:|---:|
| Old Timetable | 35637.4 | 21120 | 73 | 114 / 37 | 42 |
| Baseline | 29981.5 | 14070 | 46 | 140 / 73 | 49 |
| Backtracking | 20623.8 | 6960 | 19 | 129 / 78 | 97 |
| **Hill Climbing** | **1812.9** | **1980** | **0** | **1 / 1** | **1** |

### Key Achievements

- Reduced the overall optimization score by approximately **94.9%**.
- Reduced student waiting time from 21,120 to 1,980 minutes.
- Reduced long gaps from 73 to zero.
- Reduced impossible student and teacher walks to one each.
- Reduced heavy student-group days from 42 to one.

**Best Performing Method:** Hill Climbing achieved the lowest optimization score among the evaluated approaches.

*The results are based on the complete 610-class scheduling dataset rather than individual batches.*

---

## 🛠️ Technologies & Tools

| Technology | Application |
|:---|:---|
| Python | Core development and scheduling logic |
| Streamlit | Interactive web application |
| Scikit-learn | Machine learning assistant |
| TF-IDF | Natural language text feature extraction |
| Logistic Regression | Question classification |
| CSV | Academic data and timetable storage |
| Python Unittest | Automated testing |

## 📂 Project Structure

```text
SmartSlot/
│
├── data/
│   ├── timetable_start.csv
│   └── unavailable.csv
│
├── output/
│   ├── timetable.csv
│   └── results.csv
│
├── tests/
│
├── app.py
├── main.py
├── solve.py
├── experiments.py
├── add_class.py
├── update.py
├── assistant.py
├── evaluate_assistant.py
│
├── requirements.txt
└── README.md
```

## 🚀 Installation & Setup

Follow these steps to run SmartSlot locally.

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd SmartSlot
```

### Step 2: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 3: Run the Web Application

```bash
python -m streamlit run app.py
```

The application will open in your default web browser.

### Step 4: Configure Editing Access

Create a `.streamlit/secrets.toml` file:

```toml
EDIT_PASSWORD = "choose-your-own-password"
```

For the online Streamlit application, configure the same setting in the application's Secrets settings.

## 💻 Available Commands

SmartSlot includes separate scripts for timetable generation, optimization, assistant evaluation, and testing.

| Command | Function |
|:---|:---|
| `python main.py` | Audits the old timetable and baseline. |
| `python solve.py` | Generates a new timetable from scratch. |
| `python experiments.py` | Compares four scheduling methods. |
| `python add_class.py` | Opens the interface to add a class. |
| `python update.py` | Updates the existing timetable while minimizing changes. |
| `python assistant.py Mon 10:00` | Checks timetable information for a specified day and time. |
| `python evaluate_assistant.py` | Evaluates keyword and TF-IDF assistant approaches. |
| `python -m unittest discover tests` | Executes automated project tests. |

**Generated Outputs:**

- `output/timetable.csv` — Generated timetable.
- `output/results.csv` — Scheduling algorithm comparison results.

**Note:** `solve.py` starts timetable generation from scratch, whereas `update.py` attempts to preserve the existing schedule.

## Limitations
- Walking times are estimates.
- Room capacities and group sizes are missing, so class size is not checked.
- Claim: the real timetable may follow rules we do not know.

## 🎯 Project Goal

SmartSlot aims to demonstrate how intelligent algorithms and machine learning can improve university timetable scheduling and management.

By combining timetable optimization, an interactive web application, and a smart assistant, the project provides a practical solution for organizing academic schedules and making timetable information easier to access.

---

<div align="center">

# 🌄 SmartSlot

### Smarter Scheduling. Better Time Management.

**School of Computing | Fall 2026**

</div>

## 👩‍💻 Team Members

| Team Member | Responsibilities |
|:---|:---|
| **Sara Sajid** | Timetable solver and typed assistant |
| **Tayyaba Noor** | Web application and voice assistant |
| **Nimra Manahil** | Scheduling requirements analysis and optimization evaluation |
|:------------------|:--------------------------------------------------------------|




