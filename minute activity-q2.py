"""DSA1608 | Lab 2: Knowledge Acquisition Through Python."""

import json


def acquire_knowledge():
    # Ask a course advisor for facts and store them in a knowledge base.
    knowledge = {}
    while True:
        course = input("Course name (press Enter to finish): ").strip().lower()
        if not course:
            return knowledge
        raw = input("Required skills, separated by commas (blank for none): ")
        skills = {item.strip().lower() for item in raw.split(",") if item.strip()}
        knowledge[course] = sorted(skills)


def main():
    knowledge = acquire_knowledge()
    if not knowledge:
        print("No courses entered.")
        return

    print("Acquired knowledge:")
    print(json.dumps(knowledge, indent=2))
    query = input("Which course do you want to check? ").strip().lower()
    if query in knowledge:
        print("Required skills:", ", ".join(knowledge[query]) or "None")
    else:
        print("Course not found.")


if __name__ == "__main__":
    main()
