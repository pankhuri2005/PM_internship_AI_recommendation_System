
import streamlit as st
import pandas as pd
import os
import html

from modules.recommendation import recommend_internships
from modules.matching import stable_matching

# PAGE CONFIG
st.set_page_config(
    page_title="SkillSync | Career Platform",
    page_icon="🎯",
    layout="wide"
)

os.makedirs("data", exist_ok=True)

CANDIDATES_FILE = "data/candidates.csv"
INTERNSHIPS_FILE = "data/internships.csv"


# CUSTOM DESIGN
st.markdown("""
<style>
.stApp {
    background: #f4f7fb;
}

.block-container {
    padding-top: 2rem;
    max-width: 1250px;
}

.hero {
    background: linear-gradient(120deg, #101d35, #176b75);
    padding: 38px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 42px;
}

.hero p {
    color: #dce9f3;
    font-size: 17px;
}

.stat-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e1e8f0;
    margin-bottom: 12px;
}

.stat-number {
    font-size: 29px;
    font-weight: bold;
    color: #087f8c;
}

.stat-label {
    color: #526174;
    font-size: 14px;
}

.job-card {
    background: white;
    border: 1px solid #e1e8f0;
    border-radius: 15px;
    padding: 22px;
    margin: 10px 0 18px 0;
    box-shadow: 0 3px 12px rgba(20,40,70,0.06);
}

.job-card h3 {
    color: #152b46;
}

.job-card p {
    color: #526174;
}

.stButton > button {
    background: #087f8c;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 22px;
    font-weight: 600;
}

.stButton > button:hover {
    background: #075e68;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# DATA FUNCTION
def load_data(file):
    if os.path.exists(file):
        return pd.read_csv(file)
    return pd.DataFrame()


# SESSION STATE
if "recommendations" not in st.session_state:
    st.session_state.recommendations = []


# HEADER
st.markdown("""
<div class="hero">
    <h1>🎯 SkillSync</h1>
    <p>Connecting students with the right internship opportunities.</p>
    <p>Discover opportunities. Identify skill gaps. Build your future.</p>
</div>
""", unsafe_allow_html=True)


# SIDEBAR
st.sidebar.title("SkillSync")
st.sidebar.caption("Internship Recommendation Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Register & Recommend",
        "Browse Internships",
        "Fair Allocation",
        "Analytics",
        "About Project"
    ]
)


# DASHBOARD
if page == "Dashboard":

    st.title("Dashboard")
    st.write("Overview of the SkillSync platform.")

    candidates = load_data(CANDIDATES_FILE)
    internships = load_data(INTERNSHIPS_FILE)

    try:
        allocations = stable_matching()
    except Exception:
        allocations = pd.DataFrame()

    total_students = len(candidates)
    total_internships = len(internships)
    total_allocations = len(allocations)

    average_score = (
        allocations["Match Score"].mean()
        if not allocations.empty else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    stats = [
        (c1, total_students, "Total Students"),
        (c2, total_internships, "Available Internships"),
        (c3, total_allocations, "Total Allocations"),
        (c4, round(average_score, 2), "Average Match Score")
    ]

    for column, number, label in stats:
        with column:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{number}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.subheader("Welcome to SkillSync")

    st.write(
        "SkillSync helps students discover suitable internships "
        "based on their skills, preferred sector and location."
    )

    st.info("Use the sidebar to explore the platform.")


# REGISTRATION AND RECOMMENDATION
elif page == "Register & Recommend":

    st.title("Student Registration")
    st.write("Enter your details to discover suitable internships.")

    with st.form("registration_form"):

        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        location = st.text_input("Preferred Location")

        sector = st.selectbox(
            "Interested Sector",
            ["IT", "Healthcare", "Finance", "Education"]
        )

        skills = st.text_input(
            "Your Skills",
            placeholder="Example: Python, SQL, Java"
        )

        submitted = st.form_submit_button(
            "Register & Find Internships"
        )

    if submitted:

        if not name or not email or not location or not skills:

            st.warning("Please fill in all the fields.")

        elif "@" not in email or "." not in email:

            st.warning("Please enter a valid email address.")

        else:

            candidates = load_data(CANDIDATES_FILE)

            existing_emails = []

            if not candidates.empty and "Email" in candidates.columns:
                existing_emails = (
                    candidates["Email"]
                    .fillna("")
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .tolist()
                )

            if email.strip().lower() in existing_emails:

                st.error(
                    "This email is already registered! "
                    "Please use another email address."
                )

            else:

                new_candidate = pd.DataFrame([{
                    "Name": name,
                    "Email": email.strip(),
                    "Location": location,
                    "Sector": sector,
                    "Skills": skills
                }])

                updated_data = pd.concat(
                    [candidates, new_candidate],
                    ignore_index=True
                )

                updated_data.to_csv(
                    CANDIDATES_FILE,
                    index=False
                )

                st.session_state.recommendations = (
                    recommend_internships(
                        skills,
                        sector,
                        location
                    )
                )

                st.success("Registration successful!")
                st.rerun()

    # RECOMMENDATION CARDS
    if st.session_state.recommendations:

        st.divider()
        st.subheader("Recommended Internships")

        results = st.session_state.recommendations

        col1, col2 = st.columns(2)

        for index, job in enumerate(results):

            column = col1 if index % 2 == 0 else col2

            with column:

                company = html.escape(str(job["Company"]))
                role = html.escape(str(job["Role"]))
                location = html.escape(str(job["Location"]))
                score = job["Match Score"]

                st.markdown(f"""
                <div class="job-card">
                    <h3>{role}</h3>
                    <p><b>{company}</b></p>
                    <p>📍 {location}</p>
                    <p>⭐ Match Score: {score}%</p>
                    <p>💰 Stipend: ₹{job["Stipend"]}</p>
                    <p>✅ Matched Skills:
                    {html.escape(str(job["Matched Skills"]))}</p>
                    <p>📚 Missing Skills:
                    {html.escape(str(job["Missing Skills"]))}</p>
                    <p>🎓 Suggested Courses:
                    {html.escape(str(job["Suggested Courses"]))}</p>
                    <p>💡
                    {html.escape(str(job["Why Recommended"]))}</p>
                </div>
                """, unsafe_allow_html=True)


# BROWSE INTERNSHIPS
elif page == "Browse Internships":

    st.title("Explore Internships")
    st.write("Search and filter available internship opportunities.")

    internships = load_data(INTERNSHIPS_FILE)

    if internships.empty:

        st.warning("No internship data available.")

    else:

        search = st.text_input(
            "🔍 Search by company, role or location",
            placeholder="Example: Google, Developer, Bangalore"
        )

        f1, f2, f3 = st.columns(3)

        sectors = ["All"] + sorted(
            internships["Sector"].dropna().unique().tolist()
        )

        locations = ["All"] + sorted(
            internships["Location"].dropna().unique().tolist()
        )

        with f1:
            selected_sector = st.selectbox("Sector", sectors)

        with f2:
            selected_location = st.selectbox("Location", locations)

        with f3:
            min_stipend = st.number_input(
                "Minimum Stipend (₹)",
                min_value=0,
                value=0,
                step=1000
            )

        filtered = internships.copy()

        if search:

            mask = (
                filtered["Company"].astype(str).str.contains(
                    search, case=False, na=False
                )
                |
                filtered["Role"].astype(str).str.contains(
                    search, case=False, na=False
                )
                |
                filtered["Location"].astype(str).str.contains(
                    search, case=False, na=False
                )
            )

            filtered = filtered[mask]

        if selected_sector != "All":
            filtered = filtered[
                filtered["Sector"] == selected_sector
            ]

        if selected_location != "All":
            filtered = filtered[
                filtered["Location"] == selected_location
            ]

        filtered["Stipend"] = pd.to_numeric(
            filtered["Stipend"], errors="coerce"
        ).fillna(0)

        filtered = filtered[
            filtered["Stipend"] >= min_stipend
        ]

        st.write(f"### {len(filtered)} internships found")

        if filtered.empty:

            st.info("No internships match your filters.")

        else:

            for _, job in filtered.iterrows():

                st.markdown(f"""
                <div class="job-card">
                    <h3>{html.escape(str(job["Role"]))}</h3>
                    <p><b>{html.escape(str(job["Company"]))}</b></p>
                    <p>📍 {html.escape(str(job["Location"]))}</p>
                    <p>🏢 Sector:
                    {html.escape(str(job["Sector"]))}</p>
                    <p>🛠 Required Skills:
                    {html.escape(str(job["Required_Skills"]))}</p>
                    <p>💰 Stipend: ₹{job["Stipend"]}</p>
                </div>
                """, unsafe_allow_html=True)


# FAIR ALLOCATION
elif page == "Fair Allocation":

    st.title("Fair Internship Allocation")

    st.write(
        "Allocate students to suitable internships using "
        "a simplified preference-based matching process."
    )

    if st.button("Run Fair Allocation"):

        try:

            allocations = stable_matching()

            if allocations.empty:

                st.warning("No candidates available for allocation.")

            else:

                st.success("Allocation completed successfully!")

                st.dataframe(
                    allocations,
                    use_container_width=True,
                    hide_index=True
                )

                csv = allocations.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇️ Download Allocation Report",
                    data=csv,
                    file_name="skillsync_allocations.csv",
                    mime="text/csv"
                )

        except Exception as e:

            st.error(f"Unable to complete allocation: {e}")


# ANALYTICS
elif page == "Analytics":

    st.title("Platform Analytics")

    candidates = load_data(CANDIDATES_FILE)
    internships = load_data(INTERNSHIPS_FILE)

    try:
        allocations = stable_matching()
    except Exception:
        allocations = pd.DataFrame()

    st.subheader("Students by Sector")

    if not candidates.empty and "Sector" in candidates.columns:

        st.bar_chart(candidates["Sector"].value_counts())

    else:

        st.info("Student data will appear here after registration.")

    st.divider()

    st.subheader("Internships by Sector")

    if not internships.empty and "Sector" in internships.columns:

        st.bar_chart(internships["Sector"].value_counts())

    else:

        st.info("Internship data is unavailable.")

    st.divider()

    st.subheader("Allocations by Company")

    if not allocations.empty:

        st.bar_chart(allocations["Company"].value_counts())

    else:

        st.info("Allocation data will appear after matching.")


# ABOUT PROJECT
elif page == "About Project":

    st.title("About SkillSync")
    st.caption("Smart Internship Recommendation Platform")

    st.markdown("""
    ### Project Overview

    SkillSync is a student-focused internship recommendation
    platform that helps students discover suitable internship
    opportunities based on their skills, preferred sector
    and location.

    It also identifies missing skills and suggests learning
    courses to help students improve their employability.
    """)

    st.divider()

    st.subheader("🎯 Problem Statement")

    st.write("""
    Students often find it difficult to identify internships
    that match their skills and career interests.

    SkillSync aims to simplify this process by providing
    personalized internship recommendations.
    """)

    st.subheader("🚀 Project Objectives")

    st.markdown("""
    - Connect students with suitable internships.
    - Identify matching and missing skills.
    - Consider preferred locations and sectors.
    - Suggest courses for skill improvement.
    - Support preference-based internship allocation.
    """)

    st.divider()

    st.subheader("⚙️ How SkillSync Works")

    steps = [
        ("01", "Student Registration",
         "Students enter their details, skills and preferences."),
        ("02", "Skill Analysis",
         "The system compares student skills with internship requirements."),
        ("03", "Match Scoring",
         "Recommendations use 80% skill matching and 20% location matching."),
        ("04", "Skill Gap Analysis",
         "Missing skills and suggested learning courses are displayed."),
        ("05", "Internship Allocation",
         "A simplified preference-based matching process allocates candidates.")
    ]

    for number, heading, description in steps:

        st.markdown(f"""
        <div class="job-card">
            <h3>{number} | {heading}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("💻 Technologies Used")

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("""
        - **Python:** Core programming
        - **Streamlit:** User interface
        - **Pandas:** Data processing
        """)

    with c2:

        st.markdown("""
        - **CSV:** Data storage
        - **Rule-based scoring:** Recommendations
        - **Preference-based matching:** Allocation
        """)

    st.divider()

    st.subheader("🌟 Future Enhancements")

    st.markdown("""
    - Implement machine learning models such as XGBoost.
    - Integrate real-time internship listings.
    - Add explainable AI techniques such as SHAP.
    - Introduce fairness-aware allocation and reservation quotas.
    - Provide verified learning resources.
    """)

    st.success(
        "SkillSync aims to make internship discovery "
        "simpler, smarter and more accessible for students."
    )

    st.caption(
        "Note: This prototype currently uses sample internship "
        "data and rule-based recommendation logic."
    )


# FOOTER
st.divider()

st.markdown(
    "<center>SkillSync | Smart Internship Recommendation Platform</center>",
    unsafe_allow_html=True
)
