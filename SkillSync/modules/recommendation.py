
import pandas as pd

def recommend_internships(student_skills, sector, student_location):

    internships = pd.read_csv("data/internships.csv")

    student_skills = [
        skill.strip().lower()
        for skill in student_skills.split(",")
    ]

    course_map = {
        "python": "Python for Beginners",
        "sql": "SQL and Database Basics",
        "excel": "Excel for Data Analysis",
        "java": "Java Programming",
        "html": "HTML Fundamentals",
        "css": "CSS for Beginners",
        "javascript": "JavaScript Basics",
        "machinelearning": "Introduction to Machine Learning",
        "statistics": "Statistics for Data Science",
        "communication": "Communication Skills",
        "research": "Research Fundamentals",
        "finance": "Basics of Finance",
        "teaching": "Teaching Skills"
    }

    def get_city(location):
        location = location.lower().strip()

        if "bangalore" in location or "bengaluru" in location:
            return "bangalore"
        elif "hyderabad" in location:
            return "hyderabad"
        elif "mumbai" in location:
            return "mumbai"
        elif "chennai" in location:
            return "chennai"

        return location

    student_city = get_city(student_location)

    results = []

    for _, internship in internships.iterrows():

        required_skills = (
            internship["Required_Skills"].lower().split()
        )

        matched_skills = [
            skill for skill in required_skills
            if skill in student_skills
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in student_skills
        ]

        skill_score = (
            len(matched_skills) / len(required_skills) * 100
            if required_skills else 0
        )

        location_match = (
            student_city == get_city(internship["Location"])
        )

        location_score = 100 if location_match else 0

        final_score = (
            skill_score * 0.8
        ) + (
            location_score * 0.2
        )

        reasons = []

        if matched_skills:
            reasons.append(
                "Matched skills: " + ", ".join(matched_skills)
            )
        else:
            reasons.append("No required skills matched")

        if location_match:
            reasons.append("Preferred location matched")
        else:
            reasons.append("Different location")

        course_suggestions = [
            course_map[skill]
            for skill in missing_skills
            if skill in course_map
        ]

        if internship["Sector"].lower() == sector.lower():

            results.append({
                "Company": internship["Company"],
                "Role": internship["Role"],
                "Location": internship["Location"],
                "Matched Skills": ", ".join(matched_skills),
                "Missing Skills": ", ".join(missing_skills) if missing_skills else "None",
                "Suggested Courses": ", ".join(course_suggestions) if course_suggestions else "No course needed",
                "Location Match": "Yes" if location_match else "No",
                "Match Score": round(final_score, 2),
                "Why Recommended": " | ".join(reasons),
                "Stipend": internship["Stipend"]
            })

    return sorted(
        results,
        key=lambda x: x["Match Score"],
        reverse=True
    )
