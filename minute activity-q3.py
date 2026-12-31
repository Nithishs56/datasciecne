"""DSA1608 | Lab 3: Knowledge-Based Course Recommendation System."""

# Each rule maps an interest and a skill requirement to a course.
# Check advanced courses first, then fall back to a foundation course.
rules = {
    "data science": [
        ({"python", "statistics"}, "Machine Learning"),
        ({"python"}, "Statistics with Python"),
        (set(), "Python Basics"),
    ],
    "cloud": [
        ({"linux", "aws"}, "Infrastructure as Code with Terraform"),
        ({"linux"}, "AWS Fundamentals"),
        (set(), "Linux Basics"),
    ],
    "web": [
        ({"html", "css"}, "JavaScript for the Web"),
        ({"html"}, "CSS Fundamentals"),
        (set(), "HTML Basics"),
    ],
}


def recommend(interest, skills):
    for required, course in rules.get(interest, []):
        if required <= skills:
            reason = ", ".join(sorted(required)) or "no prior skills required"
            return course, reason
    return None


def main():
    print("Interests:", ", ".join(rules))
    interest = input("Choose an interest: ").strip().lower()
    raw = input("Your skills (comma-separated, or Enter for none): ")
    skills = {s.strip().lower() for s in raw.split(",") if s.strip()}
    result = recommend(interest, skills)
    if result:
        course, reason = result
        print("Recommended course:", course)
        print(f"Reason: Matches {interest}. Prerequisites met: {reason}.")
    else:
        print("No matching interest. Please choose from:", ", ".join(rules))


if __name__ == "__main__":
    main()
