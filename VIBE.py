#Hina Imran
#CIS261
#WK10 VIBE Coding


"""Manage student test scores and calculate grades."""

import math
from dataclasses import dataclass, field

# All student records are stored in this file in the current working directory.
FILE_NAME = "student_grades.txt"


# ===== AVERAGE CALCULATION START =====
def calculate_average(test1, test2, test3):
    """Calculate the arithmetic mean of the three test scores.

    Args:
        test1: The student's first test score.
        test2: The student's second test score.
        test3: The student's third test score.

    Returns:
        The mean score as a float.
    """
    # Each test contributes equally to the student's final average.
    return (test1 + test2 + test3) / 3


# ===== AVERAGE CALCULATION END =====
# ===== FUNCTION: Convert an average score to its letter grade =====
def calculate_grade(average):
    """Convert an average score to its letter grade.

    Args:
        average: The student's average score.

    Returns:
        A letter from A through F according to the program's grade scale.
    """
    # Check from the highest cutoff down to find the matching grade.
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


# ===== STUDENT CLASS (Option B) =====
@dataclass
class Student:
    """Store a student's identity, test scores, average, and letter grade.

    The average and grade are calculated automatically after the input
    attributes are initialized.
    """

    # DATA REQUIREMENTS (entered for each student):
    name: str
    id: str
    test1: float
    test2: float
    test3: float

    # DATA REQUIREMENTS (calculated automatically from the test scores):
    average: float = field(init=False)
    grade: str = field(init=False)

    # ===== FUNCTION: Set the average and letter grade after initialization =====
    def __post_init__(self):
        """Calculate the average and letter grade after initialization."""
        # Calculate the average first; the letter grade is based on that value.
        self.average = calculate_average(self.test1, self.test2, self.test3)
        self.grade = calculate_grade(self.average)


# ===== END STUDENT CLASS =====
# ===== FUNCTION: Load and validate saved Student records =====
def load_students():
    """Load and validate student records from the pipe-delimited data file.

    Malformed records are skipped with a warning. A missing file is treated
    as an empty student list, which is expected on the first run.

    Returns:
        A list of Student objects reconstructed from valid file records.
    """
    # Start with an empty list in case the file does not exist yet.
    students = []
    try:
        # Open the saved file for reading without changing its contents.
        with open(FILE_NAME, "r", encoding="utf-8") as student_file:
            for line_number, line in enumerate(student_file, start=1):
                # Split each saved record into its seven pipe-delimited fields.
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Warning: Skipping invalid record on line {line_number}.")
                    continue

                # The saved average and grade are ignored so they can be recalculated.
                name, student_id, score1, score2, score3, _, _ = fields
                try:
                    # Convert the three score strings from the file into floats.
                    scores = [float(score1), float(score2), float(score3)]
                except ValueError:
                    print(f"Warning: Skipping invalid scores on line {line_number}.")
                    continue

                # Reject incomplete records and scores outside the valid range.
                if (
                    not name
                    or not student_id
                    or any(
                        not math.isfinite(score) or score < 0 or score > 100
                        for score in scores
                    )
                ):
                    print(f"Warning: Skipping invalid record on line {line_number}.")
                    continue

                # Student calculates the average and grade when it is created.
                students.append(Student(name, student_id, *scores))
    except FileNotFoundError:
        # A missing file is normal the first time the program is run.
        return students
    except OSError as error:
        # Report other file errors while keeping any records already loaded.
        print(f"Error loading {FILE_NAME}: {error}")
    return students


# ===== FUNCTION: Save all Student records to the data file =====
def save_students(students):
    """Write all students to the pipe-delimited data file.

    Args:
        students: Student objects to save.

    Returns:
        True when saving succeeds, or False when a file error occurs.
    """
    try:
        # Rewrite the file so it always contains the current complete student list.
        with open(FILE_NAME, "w", encoding="utf-8") as student_file:
            for student in students:
                # Write scores and averages to two decimal places.
                student_file.write(
                    f"{student.name}|{student.id}|"
                    f"{student.test1:.2f}|{student.test2:.2f}|"
                    f"{student.test3:.2f}|{student.average:.2f}|"
                    f"{student.grade}\n"
                )
    except OSError as error:
        # Return False so callers can tell that saving did not succeed.
        print(f"Error saving {FILE_NAME}: {error}")
        return False
    return True


# ===== FUNCTION: Prompt for a valid test score =====
def prompt_score(test_number):
    """Prompt repeatedly until the user enters a score from 0 to 100.

    Args:
        test_number: The number of the test being entered (1, 2, or 3).

    Returns:
        The valid score as a float.
    """
    # Keep asking until the input can be used as a valid test score.
    while True:
        try:
            # Convert the user's text input to a floating-point number.
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a number.")
            continue
        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


# ===== FUNCTION: Add a new student record =====
def add_student(students):
    """Collect a student's details, create a record, and save the list.

    Args:
        students: The list to which the new Student will be added.

    Invalid names or IDs are rejected; scores are checked by prompt_score.
    """
    # Remove extra spaces before storing the student's identifying information.
    name = input("Enter student name: ").strip()
    student_id = input("Enter student ID: ").strip()
    # The pipe character is reserved as the separator in the data file.
    if not name or not student_id or "|" in name or "|" in student_id:
        print("Name and ID are required and cannot contain '|'.")
        return

    # Prompt for each score, then let Student calculate average and grade.
    scores = [prompt_score(number) for number in range(1, 4)]
    student = Student(name, student_id, *scores)
    # Keep the new record in memory and immediately save the updated list.
    students.append(student)
    print(f"Added {name} with an average of {student.average:.2f} ({student.grade}).")
    save_students(students)


# ===== FUNCTION: Display the student table =====
def display_students(students):
    """Print student identity, test scores, average, and grade in a table.

    Args:
        students: Student objects to display.
    """
    if not students:
        print("No student records to display.")
        return

    # Print one aligned heading row followed by each student's information.
    print(
        f"{'Name':<22} {'Student ID':<14} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>9} {'Grade':>5}"
    )
    print("-" * 82)
    for student in students:
        print(
            f"{student.name:<22} {student.id:<14} "
            f"{student.test1:>8.2f} {student.test2:>8.2f} "
            f"{student.test3:>8.2f} {student.average:>9.2f} "
            f"{student.grade:>5}"
        )


# ===== FUNCTION: Display class statistics =====
def display_statistics(students):
    """Print the highest, lowest, and mean student averages.

    Args:
        students: Student objects used to calculate the class statistics.
    """
    if not students:
        print("No student records available for class statistics.")
        return

    # Compute class statistics from each student's calculated average.
    averages = [student.average for student in students]
    print(f"Highest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


# ===== FUNCTION: Search students by name =====
def search_students(students):
    """Search names without regard to capitalization and display matches.

    Args:
        students: Student objects to search.

    The user may enter a full name or any part of a name.
    """
    # Normalize the search phrase and names so capitalization does not matter.
    search_term = input("Enter a name to search for: ").strip().casefold()
    matches = [
        student for student in students
        if search_term in student.name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print("No matching students found.")


# ===== FUNCTION: Run the program menu =====
def main():
    """Load records and run the interactive grade calculator menu.

    The menu repeats until the user enters ESC, then saves records and exits.
    """
    # Load previous records so they are available during this session.
    students = load_students()
    print(f"Loaded {len(students)} student record(s) from {FILE_NAME}.")

    # Repeat the menu until the user chooses to exit.
    while True:
        print("\nStudent Grade Calculator")
        print("1. Add a student")
        print("2. Display all students")
        print("3. Display class statistics")
        print("4. Search students by name")
        print("Type ESC and press Enter to save and exit.")
        choice = input("Choose an option: ").strip()

        if choice.upper() in {"ESC", "\x1b"}:
            save_students(students)
            print("Goodbye.")
            break
        # Route each menu choice to the matching feature.
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_students(students)
        else:
            print("Please choose 1, 2, 3, 4, or type ESC to exit.")


if __name__ == "__main__":
    # Run the menu only when this file is executed directly.
    main()
