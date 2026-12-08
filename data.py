# =============================================================================
# DATA
# =============================================================================
"""
MECHANISM 1: SEPARATING FUNCTIONS AND DATA
The catalogue, grading scale, honours bands and student records in this file
are plain dictionaries and lists with no methods. All the rules are functions
in main.py that take a record and return a result, e.g. calculate_cgpa(student).

Advantages:
- Data can be changed just in this file with no code changes required. A new course or student added here will be picked up by the whole program.
- Functions never modify a record. add_course returns a new student instead,
  so the report can show a student's real record and their projected next
  semester side by side without one overwriting the other.
"""

CATALOGUE = {
    "PRG1101": {"name": "Programming Fundamentals", "credits": 4,
                "prereqs": [], "min_cgpa": 0.00},
    "MTH1114": {"name": "Computer Mathematics", "credits": 4,
                "prereqs": [], "min_cgpa": 0.00},
    "NET1102": {"name": "Computer Networking", "credits": 4,
                "prereqs": [], "min_cgpa": 0.00},
    "DBS1103": {"name": "Database Systems", "credits": 4,
                "prereqs": [], "min_cgpa": 0.00},
    "WEB1104": {"name": "Web Fundamentals", "credits": 4,
                "prereqs": [], "min_cgpa": 0.00},
    "PRG2205": {"name": "Programming Languages", "credits": 4,
                "prereqs": ["PRG1101"], "min_cgpa": 0.00},
    "CSC2103": {"name": "Data Structures", "credits": 4,
                "prereqs": ["PRG1101", "MTH1114"], "min_cgpa": 2.00},
    "CSC3209": {"name": "Operating Systems", "credits": 4,
                "prereqs": ["CSC2103", "PRG2205"], "min_cgpa": 2.50},
    "CSC3024": {"name": "Distributed Systems", "credits": 4,
                "prereqs": ["CSC3209"], "min_cgpa": 2.50},
}

GRADE_POINTS = {"A+": 4.00, "A": 3.8, "B+": 3.5, "B": 3.30,
                "C+": 3.00, "C": 2.5, "F": 0.00}

PASS_POINT = 2.50
CREDIT_LIMIT = 20

HONOURS_BANDS = [(3.70, "First Class"),
                 (3.00, "Second Class Upper"),
                 (2.50, "Second Class Lower"),
                 (2.00, "Third Class"),
                 (0.00, "Fail")]

STUDENTS = [
#New student
#Highlight unable to take most courses with prerequisites and no current courses
    {
        "student_id": "0001",
        "name": "Aisha",
        "subjects_taken": {},
    },
#Student with no target and no current_courses
#Highlights an example of a student who has passed all courses taken
    {
        "student_id": "0002",
        "name": "Farid",
        "subjects_taken": {"PRG1101": "C", "MTH1114": "C",
                           "PRG2205": "C", "CSC2103": "B"},
        "current_courses": [],
    },
#student with a target but no current courses
#Highlights a student who has failed a course and has the option to RETAKE it
    {
        "student_id": "0003",
        "name": "Chloe",
        "subjects_taken": {"PRG1101": "A", "MTH1114": "F", "PRG2205": "A"},
        "current_courses": [],
        "target": {"cgpa": 2.50, "subjects": ["MTH1114"]},
    },
#Student with a target and a current course but they are not related
#Highlights a student who has passed all subjects taken and has 16 extra credits to use
    {
        "student_id": "0004",
        "name": "Hana",
        "subjects_taken": {"PRG1101": "A", "MTH1114": "A", "PRG2205": "C"},
        "current_courses": ["CSC2103"],
        "target": {"cgpa": 3.00, "subjects": ["PRG2205"]},
    },
#Student with a target that has already been met and a current course
    {
        "student_id": "0005",
        "name": "Emma",
        "subjects_taken": {"PRG1101": "A", "MTH1114": "A",
                           "PRG2205": "A+", "CSC2103": "A"},
        "current_courses": ["CSC3209"],
        "target": {"cgpa": 3.70, "subjects": ["CSC2103"]},
    },
]
