
import pandas as pd

def stable_matching():

    candidates = pd.read_csv("data/candidates.csv")
    internships = pd.read_csv("data/internships.csv")

    preferences = {}
    scores = {}

    for i, candidate in candidates.iterrows():

        preferences[i] = []

        student_skills = [
            s.strip().lower()
            for s in str(candidate["Skills"]).split(",")
        ]

        for j, internship in internships.iterrows():

            if str(candidate["Sector"]).lower() != str(internship["Sector"]).lower():
                continue

            required = str(
                internship["Required_Skills"]
            ).lower().split()

            matched = [
                skill for skill in required
                if skill in student_skills
            ]

            skill_score = (
                len(matched) / len(required) * 100
                if required else 0
            )

            location_match = (
                str(candidate["Location"]).lower().strip()
                == str(internship["Location"]).lower().strip()
            )

            final_score = (
                skill_score * 0.8
                + (20 if location_match else 0)
            )

            scores[(i, j)] = final_score

            preferences[i].append(j)

        preferences[i].sort(
            key=lambda j: scores[(i, j)],
            reverse=True
        )

    capacity = 2

    next_choice = {i: 0 for i in preferences}
    free_candidates = list(preferences.keys())
    allocated = {}

    while free_candidates:

        candidate = free_candidates.pop(0)

        if next_choice[candidate] >= len(preferences[candidate]):
            continue

        internship = preferences[candidate][
            next_choice[candidate]
        ]

        next_choice[candidate] += 1

        allocated.setdefault(internship, [])

        allocated[internship].append(candidate)

        allocated[internship].sort(
            key=lambda c: scores[(c, internship)],
            reverse=True
        )

        if len(allocated[internship]) > capacity:

            rejected = allocated[internship].pop()

            if next_choice[rejected] < len(preferences[rejected]):
                free_candidates.append(rejected)

    results = []

    for internship, selected in allocated.items():

        for candidate in selected:

            results.append({
                "Student": candidates.iloc[candidate]["Name"],
                "Company": internships.iloc[internship]["Company"],
                "Role": internships.iloc[internship]["Role"],
                "Match Score": round(
                    scores[(candidate, internship)], 2
                ),
                "Status": "Allocated"
            })

    return pd.DataFrame(results)
