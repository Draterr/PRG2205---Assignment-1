"""Course Prerequisite and CGPA Planner.

Given a course catalogue and student records, reports each student's CGPA and
honours classification, which courses they are eligible to take, and whether a
chosen set of courses fits their credit limit and if they have met their CGPA or course passing target.

Group members and contributions:
    Yusup Musayev (24054843)  CGPA calculation and target checking.
                 Mechanisms: (2) function in a variable, (8) reducing,
                 (10) list comprehensions.
    Jordan OOI ZIXIAN (23103732)  Course eligibility rules.
                 Mechanisms: (3) list of functions, (4) passing functions as
                 arguments, (5) returning functions.
    Poon Chun Lok (24134157)  Student record handling, grade classification and output.
                 Mechanisms: (1) separating functions and data, (6) mapping.
    Daniel Lau Zhe Kai (24152399)  Prerequisite resolution, credit limits, student queries.
                 Mechanisms: (7) filtering, (9) lambda expressions, (11) recursion.

Dependencies: Python 3.9 or later, standard library only.
Run:  python3 main.py
"""

"""
AI USE DECLARATION
AI use: Yes
Tool(s): Claude(Type hinting, Code refactoring) ,Gemini(Improving Comments)
Purpose and affected code:
    - The functions that were affected by AI were print_student_report,_format_current_courses,_format_courses_taken,_format_available_courses,_format_locked_courses.
    - AI was also used to generate the demo data in data.py, namely CATALOGUE and STUDENTS.
    - Comments were also rephrased with AI, we wrote the initial version for each comment and we had AI improve it to make it more concise and easier to understand.
    Some type hinting were added by AI, like the Callable and Optional types

Justification: 
    - Poon Chun Lok wrote the initial output print_student_report, we simply asked AI to refactor the code so it is more readable, claude created all of the separate _format functions to modularise the code.
    - We initially came up with the first 3 basic student demo, but to ensure that our data is comprehensive, we asked AI to also generate 2 more for a bigger coverage.
    - This is the first time we have used type hinting, we are familiar with the basic primitive types. But when it comes to more complicated ones like Optional and Callable, we didn't know what to use. Therefore we asked AI on what is the right type to use.

Verification: 
    - For the output code, We took a screenshot of the previous output and ensure that the AI refactoring kept the same output.
    - For the sample data, each of us made sure to look through the data to ensure that they are realistic. Some generated data had students retaking a course they had already passed. Therefore, we all looked through the data to ensure consistency.
    - For the type hinting code, we read up about the two AI suggested types, Callable and Optional. After understanding the type, we clarified that this is exactly the type that we were looking for.

"""

from collections.abc import Callable
from functools import reduce
from typing import Optional

from data import CATALOGUE, GRADE_POINTS, PASS_POINT, HONOURS_BANDS, STUDENTS, CREDIT_LIMIT

"""
MECHANISM 2: ASSIGNING A FUNCTION TO A VARIABLE
    Store the dictionary lookup as a callable so has_passed and calculate_cgpa
    can reuse the same grade conversion. Each caller decides what a missing
    grade means: has_passed passes a default of -1.0 (not passed), while
    calculate_cgpa gets None and raises an error.

Advantages:
    - The function is stored under a more descriptive name: grade_to_point
      instead of GRADE_POINTS.get.
    - Grade conversion is defined in one place, so any change to how grades
      are converted only requires changing this line.
"""
grade_to_point = GRADE_POINTS.get


def has_passed(grade: Optional[str]) -> bool:
    return grade_to_point(grade, -1.0) >= PASS_POINT


def meets_target(student: dict, target_cgpa: float, target_subjects: list[str]) -> bool:
    """
    Return True if the student meets the CGPA target and passes all target subjects.

    MECHANISM 10: LIST COMPREHENSIONS
        Build a list of pass/fail results, one per target subject, without
        changing the student record. all() then checks whether every required
        subject has been passed.

    Advantages:
        - The pass/fail check for every subject is one expression, with no
          empty list or append.
        - A subject that is not in the catalogue counts as not passed instead
          of raising an error.
    """

    if not 0 <= target_cgpa <= 4.0:
        return False

    passed_subjects = [
        code in CATALOGUE
        and has_passed(student["subjects_taken"].get(code))
        for code in target_subjects
    ]

    return calculate_cgpa(student) >= target_cgpa and all(passed_subjects)


def calculate_cgpa(student: dict) -> float:
    """
    Return the credit-weighted CGPA, or 0.0 for an empty record.

    MECHANISM 8: REDUCING
        Combine all attempted courses into one pair of totals (grade points
        and credits) in a single pass. Failed courses also count towards
        attempted credits.

    Advantages:
        - Each step returns new totals instead of changing running variables.
        - The initial pair (0.0, 0) keeps track of both the count and the total points
    """

    def step(totals: tuple[float, int], subject: tuple[str, str]) -> tuple[float, int]:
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

    if total_credits == 0:
        return 0.0

    return round(total_points / total_credits, 2)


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
    if course_code in student["subjects_taken"] and has_passed(student["subjects_taken"].get(course_code)) is True:
        return False
    return True


def eligibility_rules(student: dict) -> list[Callable[[str], bool]]:
    """
    MECHANISM 3: CREATING AND USING A LIST OF FUNCTIONS
    Since a student needs to check multiple eligible rules for the same course input,
    while check course exists requires a different input, we use lambda functions to pass
    exactly the right arguments to each function. 
    This allows us to create a list of functions that can be called with the same course code input.

    Advantages:
    - Compiles all the necessary eligible rules into one list, making it easy to manage and update.
    - Each rule can be independently modified or replaced without affecting the others.   
    """
    #check_course_exists must be the first rule, all() stops at the first false, so the later rules don't look up a non existent code
    return [
        lambda code: check_course_exists(code),
        lambda code: check_prerequisites_met(student, code),
        lambda code: not_already_taken(student, code),
        lambda code: check_min_cgpa(student, code),
    ]

def make_eligibility_checker(rules: list[Callable[[str],bool]]) -> Callable[[str], bool]:
    """
    MECHANISM 4: PASSING FUNCTIONS AS ARGUMENTS & MECHANISM 5: RETURNING FUNCTIONS
    Creates create a eligibility checker that accepts a list of functions
    rather than hardcoding the rules into the eligibility checker. 
    This allows for more flexibility and reusability of the eligibility checker function in the case
    of different set of eligible rules.
    We also return the function check_eligibility so that it can be reused with different course code inputs.
    We don't have to constantly input rules everytime we want to check elibility but instead make an eligibility 
    checker with the rules and then use that to check for different course codes.

    Advantages:
    - The eligibility checker can be reused with different course code inputs without having to input the rules each time.
    - Accepts a list of functions for flexibility and reusability.
    """

    def check_eligibility(course_code: str) -> bool:
        normalized_course_code = course_code.upper().strip()
        return all(rule(normalized_course_code) for rule in rules)

    return check_eligibility


def classify(cgpa_value: float) -> str:
    """Return the honours classification for a CGPA using HONOURS_BANDS.

    Assumes HONOURS_BANDS is ordered from highest threshold to lowest.
    """
    all_bands = list(filter(lambda band: cgpa_value >= band[0], HONOURS_BANDS))
    if not all_bands:
        return "No Classification"
    return all_bands[0][1]


def classify_all(students: list[dict]) -> list[tuple[str, str]]:
    """Return (name, classification) for every student.

    MECHANISM 6: MAPPING
        map applies the same steps to every student: calculate_cgpa, then
        classify, paired with the student's name. It returns one
        (name, classification) tuple per student, in the same order, and leaves
        the student records unchanged.

    Advantages:
        - No list is built up step by step, which is error prone. map produces
          each result directly and list() collects them, keeping to the
          functional style of no mutation.
        - It reuses calculate_cgpa and classify, so the cohort summary always
          agrees with each student's own report.
    """
    return list(
        map(lambda student: (student["name"], classify(calculate_cgpa(student))), students)
    )


def unmet_prereqs(course_code: str, subjects_taken: dict, seen: Optional[set[str]] = None) -> set[str]:
    """Return every prerequisite not yet passed, direct and indirect.

    MECHANISM 11: RECURSION
        For each prerequisite the student has not passed, the function calls
        itself on it, so that course's own missing prerequisites are collected
        too. A course is blocked by its own missing prerequisites plus whatever
        blocks those.

    Advantages:
        - The prerequisite chain has no fixed depth (CSC3024 -> CSC3209 ->
          CSC2103 -> PRG1101), so nested loops cannot cover it. Recursion
          follows the chain however deep it goes.
        - `seen` stops repeated work when two paths reach the same prerequisite
          (PRG1101 under CSC2103 and PRG2205), and stops infinite recursion if
          the catalogue has a circular chain.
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


def available_courses(student: dict) -> list[str]:
    """Return the courses the student can take now, in course-code order.

    MECHANISM 7: FILTERING
        filter() goes through the catalogue and keeps only the courses that
        pass every eligibility rule for this student.

    Advantages:
        - A for loop would need an empty list, an if check and an append.
          filter states the rule directly: keep the courses that are allowed.


    Courses that are not eligible yet are shown as Locked in the report,
    together with what they still need (see unmet_prereqs).
    """
    can_take = make_eligibility_checker(eligibility_rules(student))
    return sorted(filter(lambda c: can_take(c), CATALOGUE))

def add_course(student: dict, course_code: str, grade: str) -> dict:
    """Return a NEW Student with the course recorded. The original is
    unchanged, which is what keeps the data passive (mechanism 1).
    """
    return {**student, "subjects_taken": {**student["subjects_taken"], course_code: grade}}


def credits_taken(student: dict) -> int:
    """Return total credits for all attempted courses."""
    subjects = [*student["subjects_taken"]]
    total_credit = reduce(lambda total, x: total + CATALOGUE[x]["credits"], subjects, 0)
    return total_credit


def credits_earned(student: dict) -> int:
    """Return total credits for passed courses only."""
    subjects = student["subjects_taken"]
    total = filter(lambda x: has_passed(subjects[x]), subjects)
    passed_total_credit = reduce(lambda total, x: total + CATALOGUE[x]["credits"], total, 0)
    return passed_total_credit

def _format_current_courses(current_courses: list[str]) -> str:
    if not current_courses:
        return "  No Courses Available!"
    return "\n".join(
        f"  {code:<18}{CATALOGUE[code]['name']:<25}{CATALOGUE[code]['credits']:>5}"
        for code in current_courses
    )


def _format_courses_taken(subjects_taken: dict) -> str:
    if not subjects_taken:
        return "No Courses Available!"
    return ", ".join(f"{code}: {grade}" for code, grade in subjects_taken.items())


def _format_available_courses(available: list[str], current_courses: list[str],taken: dict) -> str:
    current_set = set(current_courses)
    filtered = [code for code in available if code not in current_set]
    if not filtered:
        return "  No Courses Available!"
    return "\n".join(
        f"  {code:<18}{CATALOGUE[code]['name']:<25}{CATALOGUE[code]['credits']:>5}"
         if code not in taken else f"  {code:<18}{CATALOGUE[code]['name']:<25}{CATALOGUE[code]['credits']:>5} (RETAKE)" for code in filtered
    )


def _format_locked_courses(locked: list[str], subjects_taken: dict) -> str:
    if not locked:
        return "  No Courses Available!"
    lines = []
    for code in locked:
        missing = ", ".join(sorted(unmet_prereqs(code, subjects_taken)))
        if not missing:
            lines.append(f"  {code:<18}{CATALOGUE[code]['name']:<25}CGPA below {CATALOGUE[code]['min_cgpa']}")
        else:
            lines.append(f"  {code:<18}{CATALOGUE[code]['name']:<25}needs {missing}")
    return "\n".join(lines)


def print_student_report(student: dict) -> None:
    """Print CGPA, classification, credits, and available courses."""
    cgpa = calculate_cgpa(student)
    classification = classify(cgpa)
    credits_earned_total = credits_earned(student)
    credits_attempted = credits_taken(student)
    taken = student["subjects_taken"]
    current_list = student.get("current_courses", [])
    current_set = set(current_list)

    available = available_courses(student)
    unscheduled_available = [code for code in available if code not in current_set]
    remaining_credit = remaining_credits(student)
    courses_in_limit = courses_within_limit(unscheduled_available, remaining_credit)

    available_set = set(available)
    locked = [
        code for code in CATALOGUE
        if not has_passed(taken.get(code))
        and code not in available_set
        and code not in current_set
    ]

    print(f"======== {student['name']} ({student['student_id']}) ========")
    print(f"{'Completed':<18}{_format_courses_taken(taken)}")
    print(f"{'CGPA':<18}{cgpa:.2f} ({classification})")
    print(f"{'Credits':<18}{credits_earned_total} earned / {credits_attempted} attempted")
    target = student.get("target")
    if target:
        met = meets_target(student, target["cgpa"], target["subjects"])
        print(f"{'Target':<18}CGPA {target['cgpa']:.2f} and pass "
              f"{', '.join(target['subjects'])}: {'met' if met else 'not met'}")
    print()

    print("Current Courses")
    print(_format_current_courses(current_list))
    print()

    print("Available Now")
    print(_format_available_courses(available, current_list,taken))
    print()

    print(f"Fits your credit budget ({remaining_credit} remaining)")
    print(f"  {', '.join(courses_in_limit)}" if courses_in_limit else "  None")
    print()

    print("Locked")
    print(_format_locked_courses(locked, taken))
    print()

    if current_list:
        #create a new student dict with the assumption that their current courses have been passed ("C")
        next_student = reduce(lambda s, code: add_course(s, code, "C"), current_list, student)
        print("Next Semester (if you pass your current courses)")
        print(_format_current_courses(available_courses(next_student)))
        print()


def print_cohort_report(students: list[dict]) -> None:
    """Print each student's report and a summary of the whole cohort """
    for student in students:
        print_student_report(student)

    print("======== Cohort Summary ========")
    for name, classification in classify_all(students):
        print(f"  {name:<32}{classification}")
    deans_list = students_with_classification(students, "First Class")
    label = "Dean's list"
    names = ", ".join(s["name"] for s in deans_list) or "None"
    print(f"  {label:<32}{names}")


def within_credit_limit(chosen_courses: list[str], limit: int = CREDIT_LIMIT) -> bool:
    """Return True if the chosen courses fit under the credit limit.

    Only the chosen courses' credits are added; a total equal to the limit
    still fits.
    """
    return sum(CATALOGUE[code]["credits"] for code in chosen_courses) <= limit


def courses_within_limit(course_codes: list[str], limit: int = CREDIT_LIMIT) -> list[str]:
    """Return the courses that still fit under the remaining credit budget.

    MECHANISM 9: LAMBDA EXPRESSIONS
        The lambda is the step function for the reduce function. It takes the courses kept so far and the next course code,
        and returns the kept list with that course added if it still fits under 'limit', or unchanged if not.

    Advantages:
        - It is written inline and it is used only here. so where it is written is where it is used. Improving the readability
        - It can use within_credit_limit here directly, so reduce can directly be applied on it.
        - Each step returns a new list instead of mutating the existing list. 

    Keeps a course only if the kept courses plus this one fit under
    `limit`. It reuses within_credit_limit so the rule is in one place.
    """
    return reduce(
        lambda kept, c: kept + [c] if within_credit_limit(kept + [c], limit) else kept,
        course_codes,
        [],
    )


def remaining_credits(student: dict) -> int:
    """Return remaining credit budget after subtracting current_courses."""
    current = student.get("current_courses", [])
    used = reduce(lambda total, x: total + CATALOGUE[x]["credits"], current, 0)
    return max(0, CREDIT_LIMIT - used)


def students_with_classification(students: list[dict], classification: str) -> list[dict]:
    """Return the students in a given honours band.
    """
    return list(filter(lambda s: classify(calculate_cgpa(s)) == classification, students))

def main() -> None:
    """Print the report for every demo student in data.py."""
    print_cohort_report(STUDENTS)


if __name__ == "__main__":
    main()
