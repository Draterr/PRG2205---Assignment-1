# =============================================================================
# DATA                                                          OWNER: Ben
# =============================================================================
# MECHANISM 1: SEPARATING FUNCTIONS AND DATA
# Catalogue and students hold no behaviour. Every function below takes this
# data as a parameter and returns a new value instead of mutating it.
# TODO Ben: explain why this matters here.
#
# SHAPE NOT FINALISED. Three decisions the group still needs to make:
#   (a) subjects_taken must carry grades, not just course codes, or
#       calculate_cgpa has nothing to work with. Dict {code: grade} is
#       simplest; a list of (code, grade) tuples also works.
#   (b) current_credit_hours is derivable from subjects_taken plus the
#       catalogue. Storing it as well means two sources of truth that can
#       disagree. Recommend deriving it and dropping the field.
#   (c) min_cgpa per course is needed for the GPA eligibility rule
#       (function 4), so the catalogue entry needs that field.

CATALOGUE = {
    "PRG1101": {"name": "Programming Fundamentals", "credits": 4,
                "prereqs": [], "min_cgpa": 0.00},
    "MTH1114": {"name": "Computer Mathematics", "credits": 4,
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

GRADE_POINTS = {"A": 4.00, "A-": 3.67, "B+": 3.33, "B": 3.00, "B-": 2.67,
                "C+": 2.33, "C": 2.00, "D": 1.00, "F": 0.00}

PASS_POINT = 2.00
CREDIT_LIMIT = 20

HONOURS_BANDS = [(3.70, "First Class"),
                 (3.00, "Second Class Upper"),
                 (2.50, "Second Class Lower"),
                 (2.00, "Third Class"),
                 (0.00, "Fail")]

STUDENTS = [
    {"student_id":"0001", "name":"Demo A", "subjects_taken":{"PRG1101": "A", "MTH1114": "B+"}},
    {"student_id":"0002", "name":"Demo B", "subjects_taken":{"PRG1101": "C", "MTH1114": "F"}},
    {"student_id":"0003", "name":"Demo C", "subjects_taken":{}},
]
