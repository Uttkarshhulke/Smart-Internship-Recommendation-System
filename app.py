import streamlit as st
import mysql.connector
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from pymongo import MongoClient
from datetime import datetime

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Smart Internship System",
    page_icon="🎓",
    layout="wide"
)

# ================= MONGODB =================
client = MongoClient("mongodb://localhost:27017/")
mongo_db = client["internship_db"]

logs_collection = mongo_db["logs"]
profiles_collection = mongo_db["user_profiles"]

# ================= LOGGING HELPER =================
def log_action(user_id, action_type, additional_details=None):

    log_document = {
        "user_id": str(user_id),
        "action": action_type,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    if additional_details:
        log_document.update(additional_details)

    logs_collection.insert_one(log_document)

# ================= DATABASE =================
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="password="YOUR_PASSWORD"",
        database="internship_db"
    )

# ================= SYSTEM HEALTH =================
def check_system_health():
    try:
        db = get_connection()
        db.close()
        return True
    except Exception:
        return False

# ================= MAINTENANCE MODE =================
if not check_system_health():

    st.error("System Under Maintenance")

    st.warning(
        "Primary database server is offline. "
        "Please try again later."
    )

    st.stop()

st.toast("🟢 Systems Online")

# ================= SESSION =================
if "matches" not in st.session_state:
    st.session_state.matches = []

if "current_profile" not in st.session_state:
    st.session_state.current_profile = None

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_user_id" not in st.session_state:
    st.session_state.current_user_id = None

if "current_user_name" not in st.session_state:
    st.session_state.current_user_name = None

# ================= METRICS =================
def get_counts():

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM applications")
    apps = cursor.fetchone()[0]

    db.close()

    return users, apps

def get_log_count():
    return logs_collection.count_documents({})

def get_mongo_logs():
    return list(
        logs_collection.find({}, {"_id": 0})
        .sort("timestamp", -1)
    )

def get_mongo_profiles():

    try:
        return list(
            profiles_collection.find({}, {"_id": 0})
        )

    except Exception as e:
        st.error(f"MongoDB Error: {e}")
        return []

# ================= AUTH =================
def authenticate_user(email):

    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT user_id,name FROM users WHERE email=%s",
        (email,)
    )

    user = cursor.fetchone()

    db.close()

    return user

# ================= SKILLS =================
def get_skills():

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SELECT skill_name FROM skills")

    skills = [row[0] for row in cursor.fetchall()]

    db.close()

    return skills

# ================= USER DETAILS =================
def get_user_details(user_id):

    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT name FROM users WHERE user_id=%s",
        (user_id,)
    )

    user = cursor.fetchone()

    db.close()

    if not user:
        return None

    name = user["name"]

    profile = profiles_collection.find_one(
        {"user_id": str(user_id)}
    )

    bio = (
        profile.get("bio", "No bio provided.")
        if profile
        else "No bio provided."
    )

    return {
        "name": name,
        "bio": bio
    }

# ================= ADD USER =================
def add_user(name, email, cgpa, branch, skills, bio):

    db = get_connection()
    cursor = db.cursor()

    try:

        # INSERT USER
        cursor.execute(
            """
            INSERT INTO users(name,email,cgpa,branch)
            VALUES(%s,%s,%s,%s)
            """,
            (name, email, cgpa, branch)
        )

        user_id = cursor.lastrowid

        print("USER INSERTED")
        print(user_id)

        # INSERT SKILLS
        for skill in skills:

            cursor.execute(
                "SELECT skill_id FROM skills WHERE skill_name=%s",
                (skill,)
            )

            result = cursor.fetchone()

            if result:

                cursor.execute(
                    """
                    INSERT IGNORE INTO user_skills(user_id,skill_id)
                    VALUES(%s,%s)
                    """,
                    (user_id, result[0])
                )

        # INSERT MONGODB PROFILE
        if bio and bio.strip():

            profiles_collection.insert_one({
                "user_id": str(user_id),
                "name": name,
                "bio": bio.strip(),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        # LOG ACTION
        log_action(
            user_id,
            "Account Created",
            {
                "name": name,
                "branch": branch
            }
        )

        # IMPORTANT
        db.commit()

        return user_id

    except mysql.connector.IntegrityError:

        db.rollback()

        st.error("Email already exists.")

        return None

    except Exception as e:

        db.rollback()

        st.error(f"Database Error: {e}")

        return None

    finally:

        cursor.close()
        db.close()

# ================= RECOMMENDATION =================
def recommend(user_id):

    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT GROUP_CONCAT(s.skill_name SEPARATOR ' ') AS skills
        FROM user_skills us
        JOIN skills s
        ON us.skill_id=s.skill_id
        WHERE us.user_id=%s
    """, (user_id,))

    user_data = cursor.fetchone()

    if not user_data or not user_data["skills"]:
        return []

    user_skills_text = user_data["skills"]

    user_skill_list = user_skills_text.split()

    cursor.execute("""
        SELECT 
            i.internship_id,
            i.title,
            c.company_name,
            GROUP_CONCAT(s.skill_name SEPARATOR ' ') AS skills
        FROM internships i
        JOIN companies c
        ON i.company_id=c.company_id
        JOIN internship_skills iskill
        ON i.internship_id=iskill.internship_id
        JOIN skills s
        ON iskill.skill_id=s.skill_id
        GROUP BY i.internship_id
    """)

    jobs = cursor.fetchall()

    texts = [user_skills_text] + [
        job["skills"] for job in jobs
    ]

    vectorizer = CountVectorizer()

    vectors = vectorizer.fit_transform(texts).toarray()

    scores = cosine_similarity(
        [vectors[0]],
        vectors[1:]
    )[0]

    results = []

    for i, job in enumerate(jobs):

        job_skills = job["skills"].split()

        matched = list(
            set(user_skill_list) &
            set(job_skills)
        )

        missing = list(
            set(job_skills) -
            set(user_skill_list)
        )

        score = int(scores[i] * 100)

        if score == 0:
            continue

        results.append({
            "internship_id": job["internship_id"],
            "title": job["title"],
            "company": job["company_name"],
            "score": score,
            "matched_skills": matched,
            "missing_skills": missing,
            "required_skills": job_skills
        })

    db.close()

    return sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )

# ================= APPLY =================
def apply(user_id, internship_id):

    db = get_connection()
    cursor = db.cursor()

    try:

        cursor.execute("""
            INSERT INTO applications(user_id,internship_id)
            VALUES(%s,%s)
        """, (user_id, internship_id))

        db.commit()

        log_action(
            user_id,
            "Internship Application",
            {"internship_id": internship_id}
        )

        st.success("Applied Successfully")

    except mysql.connector.errors.IntegrityError:

        db.rollback()

        st.warning("Already Applied")

    except Exception as e:

        db.rollback()

        st.error(f"Application Error: {e}")

    finally:

        db.close()

# ================= APPLIED IDS =================
def get_applied_ids(user_id):

    db = get_connection()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT internship_id
        FROM applications
        WHERE user_id=%s
        """,
        (user_id,)
    )

    ids = [i[0] for i in cursor.fetchall()]

    db.close()

    return ids

# ================= CUSTOM CSS =================
st.markdown("""
<style>

[data-testid="stSidebar"] label{
    font-size:24px !important;
    font-weight:bold !important;
}

.stSelectbox label,
.stTextInput label,
.stNumberInput label,
.stMultiSelect label{
    font-size:18px !important;
    font-weight:600 !important;
}

[data-testid="stMetricValue"]{
    font-size:36px !important;
    color:#4CAF50;
}

.stDataFrame{
    border-radius:10px;
    overflow:hidden;
}

.perfect-match{
    background-color:rgba(46,204,113,0.1);
    border-left:5px solid #2ecc71;
    padding:15px;
    border-radius:5px;
    margin-bottom:10px;
}

.gap-match{
    background-color:rgba(241,196,15,0.1);
    border-left:5px solid #f1c40f;
    padding:15px;
    border-radius:5px;
    margin-bottom:10px;
}

.low-match{
    background-color:rgba(231,76,60,0.1);
    border-left:5px solid #e74c3c;
    padding:15px;
    border-radius:5px;
    margin-bottom:10px;
}

</style>
""", unsafe_allow_html=True)

# ================= TITLE =================
st.title("🎓 Smart Internship System")

# ================= METRICS =================
with st.container(border=True):

    users_count, apps_count = get_counts()

    log_count = get_log_count()

    col1, col2, col3 = st.columns(3)

    col1.metric("Users", users_count)
    col2.metric("Applications", apps_count)
    col3.metric("Mongo Logs", log_count)

# ================= SIDEBAR =================
menu = [
    "Login",
    "Add User",
    "Recommendations",
    "Admin Dashboard"
]

choice = st.sidebar.selectbox(
    "Navigation Menu",
    menu
)

if st.session_state.logged_in:

    st.sidebar.success(
        f"Logged in as: "
        f"{st.session_state.current_user_name}"
    )

# ================= LOGIN =================
if choice == "Login":

    st.header("Login")

    st.info("Your login logic will go here.")

# ================= ADD USER =================
elif choice == "Add User":

    st.header("Create Profile")

    with st.container(border=True):

        name = st.text_input("Name")

        email = st.text_input("Email")

        cgpa = st.number_input(
            "CGPA",
            0.0,
            10.0
        )

        branch = st.selectbox(
            "Branch",
            ["AI", "CS", "IT", "DS"]
        )

        skills = st.multiselect(
            "Skills",
            get_skills()
        )

        st.markdown("---")

        st.subheader("Profile Details")

        bio = st.text_area(
            "Resume Objective / Bio"
        )

        if st.button(
            "Create User",
            type="primary",
            use_container_width=True
        ):

            user_id = add_user(
                name,
                email,
                cgpa,
                branch,
                skills,
                bio
            )

            if user_id:

                st.success(
                    f"User Created Successfully. "
                    f"User ID: {user_id}"
                )

                st.info(
                    "Structured data inserted "
                    "into MySQL. "
                    "Bio stored in MongoDB."
                )

                # IMPORTANT FIX
                st.rerun()

# ================= RECOMMENDATIONS =================
elif choice == "Recommendations":

    st.header("AI Internship Matches")

    with st.container(border=True):

        user_id = st.number_input(
            "Enter User ID",
            min_value=1,
            step=1,
            value=1,
            format="%d"
        )

        if st.button(
            "Get Matches",
            type="primary"
        ):

            user_details = get_user_details(
                user_id
            )

            if user_details:

                st.session_state.current_profile = user_details

                st.session_state.matches = recommend(
                    user_id
                )

                log_action(
                    user_id,
                    "Requested Recommendations"
                )

                if not st.session_state.matches:

                    st.warning(
                        "No matching internships found."
                    )

            else:

                st.session_state.current_profile = None

                st.session_state.matches = []

                st.error("User not found.")

    if st.session_state.current_profile:

        st.markdown(
            f"### 👤 Applicant: "
            f"{st.session_state.current_profile['name']}"
        )

        st.info(
            f"Bio: "
            f"{st.session_state.current_profile['bio']}"
        )

        st.markdown("---")

    applied_ids = get_applied_ids(user_id)

    # ONLY ONE LOOP (FIXED)
    for idx, r in enumerate(st.session_state.matches):

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.subheader(r["title"])

                st.markdown(
                    f"**Company:** {r['company']}"
                )

            with col2:

                st.metric(
                    "Match Score",
                    f"{r['score']}%"
                )

            st.progress(r["score"] / 100)

            if r["matched_skills"]:

                st.success(
                    "Matched Skills: " +
                    ", ".join(r["matched_skills"])
                )

            if r["required_skills"]:

                st.warning(
                    "Required Skills: " +
                    ", ".join(r["required_skills"])
                )

            if r["missing_skills"]:

                st.error(
                    "Skill Gap: " +
                    ", ".join(r["missing_skills"])
                )

            if r["score"] >= 90:

                st.markdown("""
                <div class="perfect-match">
                🌟 <b>Outstanding!</b>
                Perfect fit for this role.
                </div>
                """, unsafe_allow_html=True)

            elif r["score"] >= 60:

                boost = 100 - r["score"]

                st.markdown(f"""
                <div class="gap-match">
                🚀 <b>Good potential!</b>
                Improve skill gap by {boost}%.
                </div>
                """, unsafe_allow_html=True)

            else:

                st.markdown("""
                <div class="low-match">
                📚 Learn more skills to improve eligibility.
                </div>
                """, unsafe_allow_html=True)

            if r["internship_id"] in applied_ids:

                st.button(
                    "Already Applied",
                    disabled=True,
                    key=f"done_{r['internship_id']}_{idx}",
                    use_container_width=True
                )

            else:

                if st.button(
                    "Apply Now",
                    key=f"apply_{r['internship_id']}_{idx}",
                    type="primary",
                    use_container_width=True
                ):

                    apply(
                        user_id,
                        r["internship_id"]
                    )

                    st.rerun()

# ================= ADMIN DASHBOARD =================
elif choice == "Admin Dashboard":

    st.header("Admin Dashboard")

    db = get_connection()

    tab1, tab2, tab3, tab4 = st.tabs([
        "👥 Users",
        "📝 Applications",
        "⚙️ Logs",
        "📖 User Bios"
    ])

    # USERS
    with tab1:

        st.subheader("Users Database")

        df_users = pd.read_sql(
            "SELECT * FROM users",
            db
        )

        df_users["user_id"] = (
            df_users["user_id"].astype(str)
        )

        st.dataframe(
            df_users,
            use_container_width=True,
            hide_index=True
        )

    # APPLICATIONS
    with tab2:

        st.subheader("Applications")

        df_apps = pd.read_sql("""
            SELECT
                a.application_id,
                u.name,
                i.title,
                c.company_name,
                a.status
            FROM applications a
            JOIN users u
            ON a.user_id=u.user_id
            JOIN internships i
            ON a.internship_id=i.internship_id
            JOIN companies c
            ON i.company_id=c.company_id
        """, db)

        st.dataframe(
            df_apps,
            use_container_width=True,
            hide_index=True
        )

    # LOGS
    with tab3:

        st.subheader("MongoDB Logs")

        logs = get_mongo_logs()

        if logs:

            df_logs = pd.DataFrame(logs)

            st.dataframe(
                df_logs,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No logs found.")

    # BIOS
    with tab4:

        st.subheader("User Bios")

        profiles = get_mongo_profiles()

        if profiles:

            df_profiles = pd.DataFrame(profiles)

            st.dataframe(
                df_profiles,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No profiles found.")

    db.close()