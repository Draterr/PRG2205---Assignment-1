"""Course Prerequisite and CGPA Planner.

Given a course catalogue and student records, reports each student's CGPA and
honours classification, which courses they are eligible to take, and whether a
chosen set of courses fits their credit limit.

Group members and contributions:
    Yusup  (ID)  CGPA calculation and target checking.
                 Mechanisms: 2 function in a variable, 8 reducing,
                 10 list comprehensions.
    Jordan (ID)  Course eligibility rules.
                 Mechanisms: 3 list of functions, 4 passing functions as
                 arguments, 5 returning functions.
    Ben    (24134157)  Student record handling and grade classification.
                 Mechanisms: 1 separating functions and data, 6 mapping.
    Daniel (24152399)  Prerequisite resolution, credit limits, student queries.
                 Mechanisms: 7 filtering, 9 lambda expressions, 11 recursion.

Run:  python3 main.py
"""

# AI USE DECLARATION
# AI use: Yes
# Tool(s): TODO
# Purpose and affected code: TODO name the functions
# Justification: TODO
# Verification: TODO what was tested, checked or changed

from functools import reduce
from data import CATALOGUE, GRADE_POINTS, PASS_POINT, HONOURS_BANDS, STUDENTS, CREDIT_LIMIT


# =============================================================================
# 1. TARGET CHECK                                            OWNER: Yusup
# =============================================================================
"""
MECHANISM 2: ASSIGNING A FUNCTION TO A VARIABLE
    Store the dictionary lookup as a callable so both functions can reuse
    the same grade conversion and provide a default for missing grades.
"""
grade_to_point = GRADE_POINTS.get


def has_passed(grade):
    return grade_to_point(grade, -1.0) >= PASS_POINT


def meets_target(student, target_cgpa, target_subjects):
    """
    Return True if the student meets the CGPA target and passes all target subjects.
    MECHANISM 10: LIST COMPREHENSIONS
        Build a list of pass/fail results without changing the student record.
        all() checks whether every required subject has been passed.
    """

    if not 0 <= target_cgpa <= 4.0:
        return False

    passed_subjects = [
        code in CATALOGUE
        and has_passed(student["subjects_taken"].get(code))
        for code in target_subjects
    ]

    return calculate_cgpa(student) >= target_cgpa and all(passed_subjects)


# =============================================================================
# 2. CGPA                                                    OWNER: Yusup
# =============================================================================

def calculate_cgpa(student):
    """
    Return the credit-weighted CGPA, or 0.0 for an empty record.
    MECHANISM 8: REDUCING
        Combine all attempted courses into one pair of totals in a single pass.
        Failed courses also count towards attempted credits.
    """

    def step(totals, subject):
        total_points, total_credits = totals
        code, grade = subject
        credits = CATALOGUE[code]["credits"]
        points = grade_to_point(grade)

        if points is None:
            raise ValueError(f"Invalid grade: {grade}")

        # Return updated totals instead of modifying the original data.
        return total_points + points * credits, total_credits + credits

    total_points, total_credits = reduce(
        step, student["subjects_taken"].items(), (0.0, 0)
    )

    # The initial pair also handles empty records without division by zero.
    if total_credits == 0:
        return 0.0

    return round(total_points / total_credits, 2)


# =============================================================================
# 3. ELIGIBILITY                                             OWNER: Jordan
# =============================================================================

def check_course_exists(course_code: str) -> bool:
    return course_code.upper().strip() in CATALOGUE


def check_prerequisites_met(student: dict, course_code: str) -> bool:
    required_prereqs = CATALOGUE[course_code]["prereqs"]
    for req in required_prereqs:
        if not has_passed(student["subjects_taken"].get(req)):
            return False
    return True


def check_min_cgpa(student: dict, course_code: str) -> bool:
    min_cgpa = CATALOGUE[course_code]["min_cgpa"]
    return calculate_cgpa(student) >= min_cgpa


def not_already_taken(student: dict, course_code: str) -> bool:
    if course_code not in student["subjects_taken"]:
        return True
    return False


# TODO Jordan: Mechanism 5 (returning functions) - explain how a rule function
# is returned/constructed and why it helps here.

def eligibility_rules(student: dict) -> list:
    """
    MECHANISM 3
    TODO Jordan: explain how the list of functions is used and why it helps.
    """
    return [
        lambda code: check_course_exists(code),
        lambda code: check_prerequisites_met(student, code),
        lambda code: not_already_taken(student, code),
        lambda code: check_min_cgpa(student, code),
    ]


# TODO Jordan: Mechanism 4 (passing functions as arguments) - explain how
# functions are passed as arguments and why it helps.
def is_eligible(course_code: str, rules: list) -> bool:
    normalised_course_code = course_code.upper().strip()
    return all(rule(normalised_course_code) for rule in rules)


# =============================================================================
# 4. GRADE AND HONOURS CLASSIFICATION                        OWNER: Ben
# =============================================================================

def classify(cgpa_value):
    """Return the honours classification for a CGPA using HONOURS_BANDS.

    Assumes HONOURS_BANDS is ordered from highest threshold to lowest.
    """
    all_bands = list(filter(lambda band: cgpa_value >= band[0], HONOURS_BANDS))
    if not all_bands:
        return "No Classification"
    return all_bands[0][1]


def classify_all(students):
    """Return (name, classification) for every student.

    MECHANISM 6: MAPPING
        map here allows us to create classification by reusing the classify and calculate_cgpa function to each student, we can combine that result with the student name to create a tuple
    """
    return list(
        map(lambda student: (student["name"], classify(calculate_cgpa(student))), students)
    )


# =============================================================================
# 5. AVAILABLE COURSES                                       OWNER: Daniel
# =============================================================================

def unmet_prereqs(course_code, subjects_taken, seen=None):
    """Return every prerequisite not yet passed, direct and indirect.

    MECHANISM 11: RECURSION
    For each prerequisite the student has not passed, the function calls itself
    on it, so that course's own missing prerequisites are collected too.

    Why recursion: the prerequisite chain has no fixed depth (CSC3024 ->
    CSC3209 -> CSC2103 -> PRG1101), so nested loops cannot cover it. The
    function follows the rule directly: a course is blocked by its own missing
    prerequisites plus whatever blocks those.

    `seen` stops repeated work when two paths reach the same prerequisite
    (PRG1101 under CSC2103 and PRG2205), and stops infinite recursion if the
    catalogue has a circular chain.
    """
    if seen is None:
        seen = set()

    for prereq in CATALOGUE[course_code]["prereqs"]:
        if prereq in seen:
            continue
        if has_passed(subjects_taken.get(prereq)):
            continue
        seen.add(prereq)
        unmet_prereqs(prereq, subjects_taken, seen)

    return seen


def available_courses(student):
    """Return the courses the student can take now, in course-code order.

    MECHANISM 7: FILTERING
    filter() goes through the catalogue and keeps only the courses that pass
    every eligibility rule for this student. A for loop would need an empty
    list, an if check and an append. filter states the rule directly: keep
    the courses that are allowed.

    MECHANISM 9: LAMBDA EXPRESSIONS
    The lambda takes one course code and checks it against the rules built
    for this student. It is written inline because it is used only here and
    it needs the `rules` made from this function's `student`.

    Courses that are not eligible yet are shown as Locked in the report,
    together with what they still need (see unmet_prereqs).
    """
    rules = eligibility_rules(student)
    return sorted(filter(lambda c: is_eligible(c, rules), CATALOGUE))


# =============================================================================
# 6. STUDENT COURSE HANDLING                                 OWNER: Ben
# =============================================================================

def add_course(student, course_code, grade):
    """Return a NEW Student with the course recorded. The original is
    unchanged, which is what keeps the data passive (mechanism 1).

    A new student Dictionary is returned everytime a new course is taken.
    This allows the original and updated version of student to be used independently
    """
    return {**student, "subjects_taken": {**student["subjects_taken"], course_code: grade}}


def credits_taken(student):
    """Return total credits for all attempted courses."""
    subjects = [*student["subjects_taken"]]
    total_credit = reduce(lambda total, x: total + CATALOGUE[x]["credits"], subjects, 0)
    return total_credit


def credits_earned(student):
    """Return total credits for passed courses only."""
    subjects = student["subjects_taken"]
    total = filter(lambda x: has_passed(subjects[x]), subjects)
    passed_total_credit = reduce(lambda total, x: total + CATALOGUE[x]["credits"], total, 0)
    return passed_total_credit


# =============================================================================
# 7. OUTPUT                                                  OWNER: Ben
# =============================================================================
def _format_courses_taken(subjects_taken: dict) -> str:
    if not subjects_taken:
        return "No Courses Available!"
    return ", ".join(f"{code}: {grade}" for code, grade in subjects_taken.items())


def _format_available_courses(available: list) -> str:
    if not available:
        return "  No Courses Available!"
    return "\n".join(
        f"  {code:<18}{CATALOGUE[code]['name']:<25}{CATALOGUE[code]['credits']:>5}"
        for code in available
    )


def _format_locked_courses(locked: list, subjects_taken: dict) -> str:
    if not locked:
        return "  No Courses Available!"
    lines = []
    for code in locked:
        missing = ", ".join(unmet_prereqs(code, subjects_taken))
        lines.append(f"  {code:<18}{CATALOGUE[code]['name']:<25}needs {missing}")
    return "\n".join(lines)


def print_student_report(student: dict) -> None:
    """Print CGPA, classification, credits, and available courses."""
    cgpa = calculate_cgpa(student)
    classification = classify(cgpa)
    credits_earned_total = credits_earned(student)
    credits_attempted = credits_taken(student)
    taken = student["subjects_taken"]
    available = available_courses(student)

    taken_set = set(taken)
    available_set = set(available)
    locked = [
        code
        for code in CATALOGUE
        if code not in taken_set and code not in available_set
    ]

    print(f"======== {student['name']} ({student['student_id']}) ========")
    print(f"{'Completed':<18}{_format_courses_taken(taken)}")
    print(f"{'CGPA':<18}{cgpa:.2f} ({classification})")
    print(f"{'Credits':<18}{credits_earned_total} earned / {credits_attempted} attempted")
    print()

    print("Available Now")
    print(_format_available_courses(available))
    print()

    print("Fits your credit budget")
    print()

    print("Locked")
    print(_format_locked_courses(locked, taken))
    print()


def print_cohort_report(students):
    """Print the classification of every student."""
    [print_student_report(i) for i in students]


# =============================================================================
# 8. CREDIT LIMIT                                            OWNER: Daniel
# =============================================================================

def within_credit_limit(student, chosen_courses):
    """Return True if the chosen courses fit under CREDIT_LIMIT.
    
    Only the chosen courses credits are added; a total equal to the limit
    still fits.
    """
    return sum([CATALOGUE[code]["credits"] for code in chosen_courses]) <= CREDIT_LIMIT


def courses_within_limit(student, course_codes):
    """Return the courses that still fit under the remaining credit budget.

    Keeps a course only if the kept courses plus this one fit under
    CREDIT_LIMIT. It reuses within_credit_limit so the rule is in one place.
    """
    return reduce(lambda kept, c: kept + [c] if within_credit_limit(student, kept + [c]) else kept, course_codes, [])


# =============================================================================
# 9. STUDENTS BY CLASSIFICATION                             OWNER: Daniel
# =============================================================================

def students_with_classification(students, classification):
    """Return the students in a given honours band.
    """
    return list(filter(lambda s: classify(calculate_cgpa(s)) == classification, students))


# =============================================================================
# 10. UPDATE STUDENT INFO                                    OWNER: Ben
# =============================================================================

def update_student(student, **changes):
    """Return a NEW Student with the given fields replaced.
    """
    return {**student, **changes}


# =============================================================================

def main():
    """Demonstrate the program against the data at the top of this file."""
    print_cohort_report(STUDENTS)


if __name__ == "__main__":
    main()
