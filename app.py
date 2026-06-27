import streamlit as st
import pandas as pd
import numpy as np
import re
import plotly.graph_objects as go
import pdfplumber

st.set_page_config(page_title="Future Job Market Skills Analysis Dashboard", layout="wide")

st.markdown("""
<style>
.stApp {
    background: linear-gradient(180deg,#0a0a0a,#111111);
    color: white;
}
.card {
    padding: 15px;
    border-radius: 15px;
    background: rgba(255,255,255,0.05);
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

df = pd.read_csv("job_skills.csv")
df = df[['required_skills','job_title','salary_usd']].dropna()

def clean_text(text):
    return re.sub(r'[^a-zA-Z, ]','',str(text).lower())

df['required_skills'] = df['required_skills'].apply(clean_text)

FUTURE_SKILLS = [
    "ai","machine learning","deep learning","nlp","computer vision",
    "cloud","aws","azure","gcp","cybersecurity","devops","python"
]

def predict_demand(skill):
    if any(fs in skill.lower() for fs in FUTURE_SKILLS):
        return "🚀 High Demand"
    return "📉 Low Demand"

def get_salary(skill):
    skill = skill.lower()

    if skill == "ai":
        keywords = ["ai","machine learning","deep learning"]
    elif skill == "cloud":
        keywords = ["cloud","aws","azure","gcp"]
    else:
        keywords = [skill]

    filtered = df[df['required_skills'].apply(
        lambda x: any(k in x for k in keywords)
    )]

    if len(filtered) < 2:
        return "Not enough data"

    return f"${int(filtered['salary_usd'].mean()):,}"

def get_trend(skill):
    skill = skill.lower()

    if skill == "ai":
        keywords = ["ai","machine learning","deep learning"]
    elif skill == "cloud":
        keywords = ["cloud","aws","azure","gcp"]
    else:
        keywords = [skill]

    df['year'] = np.random.choice(range(2022,2028), len(df))

    trend = []

    for year in sorted(df['year'].unique()):
        yearly = df[df['year']==year]

        count = yearly['required_skills'].apply(
            lambda x: any(k in x for k in keywords)
        ).sum()

        trend.append((year, count))

    return pd.DataFrame(trend, columns=["Year","Demand"])

def recommend_jobs(skill):
    skill = skill.lower()

    if any(s in skill for s in ["ai","machine learning","deep learning","nlp"]):
        return ["AI Engineer","ML Engineer","Data Scientist","NLP Engineer"]

    elif any(s in skill for s in ["cloud","aws","azure"]):
        return ["Cloud Engineer","DevOps Engineer"]

    elif any(s in skill for s in ["data","sql"]):
        return ["Data Analyst","Data Engineer"]

    else:
        return ["Software Engineer","Full Stack Developer"]

def chatbot(q):
    q = q.lower().strip()

    if any(word in q for word in ["hi","hello","hey","hii"]):
        return (
            "Hello! Welcome to Future Job Market Dashboard.\n\n"
            "I can help you with:\n"
            "🔹 Future skills\n"
            "🔹 Salary insights\n"
            "🔹 Job recommendations\n\n"
            "👉 Try typing a skill like 'AI', 'Cloud', or 'Data Science'"
        )

    elif "thank" in q:
        return "😊 You're welcome!"

    elif "ai" in q:
        return "🤖 AI is high demand 🚀\nJobs: AI Engineer, ML Engineer\nSalary: High"

    elif "salary" in q:
        return "💰 High paying fields: AI, Cloud, Cybersecurity"

    elif "future" in q or "skills" in q:
        return "🚀 Future skills: AI, Cloud, Cybersecurity, Data Science"

    elif "job" in q:
        return "💼 Jobs: Data Scientist, AI Engineer, Cloud Engineer"

    else:
        return "Ask about skills, salary, or jobs"

def extract_resume_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text.lower()

def extract_skills(text):
    dataset_skills = list(set(" ".join(df['required_skills']).split()))
    return [skill for skill in dataset_skills if skill in text][:10]

company_data = {

    "ai": [
        ("Google", "California", 37.4221, -122.0841),
        ("Google", "New York", 40.7128, -74.0060),
        ("Google", "Bangalore", 12.9716, 77.5946),
        ("Google", "Hyderabad", 17.3850, 78.4867),
        ("Google", "London", 51.5072, -0.1276),

        ("Microsoft", "Washington", 47.6062, -122.3321),
        ("Microsoft", "Hyderabad", 17.3850, 78.4867),
        ("Microsoft", "Bangalore", 12.9716, 77.5946),
        ("Microsoft", "London", 51.5072, -0.1276),
        ("Microsoft", "Toronto", 43.6532, -79.3832),

        ("OpenAI", "California", 37.7749, -122.4194),
        ("OpenAI", "London", 51.5072, -0.1276)
    ],

    "cloud": [
        ("Amazon", "Washington", 47.6062, -122.3321),
        ("Amazon", "Hyderabad", 17.3850, 78.4867),
        ("Amazon", "Bangalore", 12.9716, 77.5946),
        ("Amazon", "Chennai", 13.0827, 80.2707),
        ("Amazon", "Dublin", 53.3498, -6.2603),

        ("IBM", "New York", 40.7128, -74.0060),
        ("IBM", "Bangalore", 12.9716, 77.5946),
        ("IBM", "Pune", 18.5204, 73.8567),
        ("IBM", "London", 51.5072, -0.1276)
    ],

    "data": [
        ("Meta", "California", 37.4845, -122.1477),
        ("Meta", "New York", 40.7128, -74.0060),
        ("Meta", "London", 51.5072, -0.1276),

        ("TCS", "Chennai", 13.0827, 80.2707),
        ("TCS", "Bangalore", 12.9716, 77.5946),
        ("TCS", "Hyderabad", 17.3850, 78.4867),
        ("TCS", "Mumbai", 19.0760, 72.8777)
    ],

    "software": [
        ("Infosys", "Bangalore", 12.9716, 77.5946),
        ("Infosys", "Pune", 18.5204, 73.8567),
        ("Infosys", "Chennai", 13.0827, 80.2707),
        ("Infosys", "Hyderabad", 17.3850, 78.4867),

        ("Wipro", "Hyderabad", 17.3850, 78.4867),
        ("Wipro", "Bangalore", 12.9716, 77.5946),
        ("Wipro", "Pune", 18.5204, 73.8567),

        ("Capgemini", "Chennai", 13.0827, 80.2707),
        ("Capgemini", "Mumbai", 19.0760, 72.8777),
        ("Capgemini", "Pune", 18.5204, 73.8567)
    ]
}

def detect_category(skills):
    skills = [s.lower() for s in skills]

    if any(s in skills for s in ["ai","machine learning"]):
        return "ai"
    elif any(s in skills for s in ["aws","azure","cloud"]):
        return "cloud"
    elif any(s in skills for s in ["data","sql"]):
        return "data"
    else:
        return "software"

def recommend_companies(skills):
    return company_data.get(detect_category(skills), [])

st.title("Future Job Market Skills Analysis Dashboard")


st.subheader("🔍 Skill Analysis")
skill = st.text_input("Enter Skill")

if st.button("Analyze"):
    col1, col2 = st.columns(2)

    col1.markdown(f"<div class='card'>{predict_demand(skill)}</div>", unsafe_allow_html=True)
    col2.markdown(f"<div class='card'>{get_salary(skill)}</div>", unsafe_allow_html=True)

    st.subheader("📈 Future Skill Trend")
    trend_df = get_trend(skill)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=trend_df["Year"],
        y=trend_df["Demand"],
        mode='lines+markers'
    ))
    fig.update_layout(template="plotly_dark")

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("💼 Recommended Jobs")
    for job in recommend_jobs(skill):
        st.markdown(f"<div class='card'>🚀 {job}</div>", unsafe_allow_html=True)

st.subheader("🤖 AI Chatbot")
q = st.text_input("Ask your question")

if st.button("Ask"):
    st.success(chatbot(q))


st.subheader("📄 Resume Matcher")
file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

if file:
    text = extract_resume_text(file)
    skills = extract_skills(text)
    companies = recommend_companies(skills)

  
    st.subheader("🧠 Skills")
    for s in skills:
        st.markdown(f"<div class='card'>{s}</div>", unsafe_allow_html=True)

   
    st.subheader("💼 Jobs")
    for j in recommend_jobs(" ".join(skills)):
        st.markdown(f"<div class='card'>🚀 {j}</div>", unsafe_allow_html=True)

    
    st.subheader("🏢 Company Branch Locations")
    if companies:
        df_comp = pd.DataFrame(companies, columns=["Company","Location","lat","lon"])
        grouped = df_comp.groupby("Company")["Location"].apply(list)

        for comp, locs in grouped.items():
            st.markdown(
                f"<div class='card'>🏢 {comp}<br>📍 {', '.join(locs)}</div>",
                unsafe_allow_html=True
            )

        
        st.subheader("🗺️ Company Map")
        st.map(df_comp.rename(columns={"lat":"latitude","lon":"longitude"}))

    else:
        st.warning("No company data found")