"""DSA1608 | Lab 1: Knowledge Representation Using Python."""

# Each course has a subject and a set of prerequisite skills.
courses = {
    "Python Basics": {"subject": "Programming", "requires": set()},
    "Data Analysis": {"subject": "Data Science", "requires": {"Python"}},
    "Machine Learning": {"subject": "AI", "requires": {"Python", "Statistics"}},
}

student = {"name": "Nithish", "skills": {"Python"}}


def main():
    print("Student:", student["name"])
    for name, facts in courses.items():
        missing = facts["requires"] - student["skills"]
        print(f"{name} ({facts['subject']})")
        if missing:
            print("  Learn first:", ", ".join(sorted(missing)))
        else:
            print("  Eligible")


if __name__ == "__main__":
    main()
