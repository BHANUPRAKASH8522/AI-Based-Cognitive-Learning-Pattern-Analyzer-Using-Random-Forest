import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import bcrypt
import plotly.express as px

st.set_page_config(layout="wide")

# ==========================
# Custom CSS (Modern UI)
# ==========================
st.markdown("""
<style>

body {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    color: white;
}

.main-container {
    background-color: white;
    padding: 40px;
    border-radius: 20px;
    box-shadow: 0px 10px 40px rgba(0,0,0,0.2);
}

.glass-card {
    background: rgba(255,255,255,0.15);
    backdrop-filter: blur(10px);
    padding: 30px;
    border-radius: 20px;
    box-shadow: 0px 8px 30px rgba(0,0,0,0.3);
    transition: 0.3s;
}

.glass-card:hover {
    transform: translateY(-5px);
}

button[kind="primary"] {
    background: linear-gradient(90deg,#6366f1,#3b82f6);
    border: none;
    border-radius: 12px;
    padding: 8px 20px;
    transition: 0.3s;
}

button[kind="primary"]:hover {
    transform: scale(1.05);
}

.metric-card {
    background: white;
    padding: 25px;
    border-radius: 20px;
    box-shadow: 0px 8px 25px rgba(0,0,0,0.05);
    transition: 0.3s;
}

.metric-card:hover {
    transform: translateY(-5px);
}

</style>
""", unsafe_allow_html=True)

# ==========================
# User File
# ==========================
USER_FILE = "users.csv"
if not os.path.exists(USER_FILE):
    pd.DataFrame(columns=["username", "password"]).to_csv(USER_FILE, index=False)

def load_users():
    return pd.read_csv(USER_FILE)

def save_user(username, password):
    users = load_users()
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    users = pd.concat([users, pd.DataFrame([[username, hashed]], columns=["username","password"])])
    users.to_csv(USER_FILE, index=False)

def authenticate(username, password):
    users = load_users()
    user = users[users["username"] == username]
    if not user.empty:
        stored = user.iloc[0]["password"].encode()
        return bcrypt.checkpw(password.encode(), stored)
    return False

# ==========================
# Session State
# ==========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = None

# ==========================
# LOGIN / REGISTER UI
# ==========================
if not st.session_state.logged_in:

    st.markdown("<h1 style='text-align:center;'>CogniLearn AI</h1>", unsafe_allow_html=True)

    menu = st.radio("", ["Login", "Register"], horizontal=True)

    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)

        if menu == "Login":
            st.subheader("Welcome Back")

            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            if st.button("Login", use_container_width=True):
                if authenticate(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.success("Login Successful")
                    st.rerun()
                else:
                    st.error("Invalid Credentials")

        else:
            st.subheader("Create Account")

            new_user = st.text_input("Username")
            new_pass = st.text_input("Password", type="password")

            if st.button("Register", use_container_width=True):
                users = load_users()
                if new_user in users["username"].values:
                    st.error("Username already exists")
                else:
                    save_user(new_user, new_pass)
                    st.success("Registration Successful")

        st.markdown("</div>", unsafe_allow_html=True)

# ==========================
# MAIN APP AFTER LOGIN
# ==========================
else:

    model = joblib.load("rf_model.pkl")
    le = joblib.load("label_encoder.pkl")

    if "data" not in st.session_state:
        st.session_state.data = pd.read_csv("final_student_learning_data.csv")

    df = st.session_state.data

    st.sidebar.title("CogniLearn")
    st.sidebar.write(f"Welcome {st.session_state.username}")

    menu = st.sidebar.radio("Navigation", ["Dashboard","Start Session","Analytics"])

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.rerun()

    # ======================
    # DASHBOARD
    # ======================
    if menu == "Dashboard":

        st.title("Learning Dashboard")

        col1, col2, col3 = st.columns(3)

        avg_accuracy = round((1 - df["mistake_frequency"].mean())*100,2)
        avg_response = round(df["response_time"].mean(),2)
        total_sessions = len(df)

        with col1:
            st.markdown(f"<div class='metric-card'><h3>Avg Accuracy</h3><h2>{avg_accuracy}%</h2></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='metric-card'><h3>Avg Response</h3><h2>{avg_response}s</h2></div>", unsafe_allow_html=True)
        with col3:
            st.markdown(f"<div class='metric-card'><h3>Total Sessions</h3><h2>{total_sessions}</h2></div>", unsafe_allow_html=True)

        trend_df = df.tail(10).copy()
        trend_df["Session"] = range(1,len(trend_df)+1)

        col4, col5 = st.columns(2)

        with col4:
            fig1 = px.line(trend_df, x="Session",
                           y=(1-trend_df["mistake_frequency"])*100,
                           markers=True,
                           title="Accuracy Trend")
            st.plotly_chart(fig1, use_container_width=True)

        with col5:
            fig2 = px.line(trend_df, x="Session",
                           y="response_time",
                           markers=True,
                           title="Response Time Trend")
            st.plotly_chart(fig2, use_container_width=True)

    # ======================
    # START SESSION
    # ======================
    elif menu == "Start Session":

        st.title("Start Learning Session")

        col1, col2 = st.columns(2)

        with col1:
            response_time = st.slider("Response Time",5,60,25)
            num_retries = st.slider("Retries",0,5,2)
            mistake_frequency = st.slider("Mistake Frequency",0.0,1.0,0.4)

        with col2:
            study_duration = st.slider("Study Duration",1.0,5.0,3.0)
            focus_score = st.slider("Focus Score",1,10,6)
            engagement_score = st.slider("Engagement Score",1,10,6)

        if st.button("Analyze Learning Pattern", use_container_width=True):

            input_data = np.array([[response_time,num_retries,
                                    mistake_frequency,study_duration,
                                    focus_score,engagement_score]])

            prediction = model.predict(input_data)
            result = le.inverse_transform(prediction)[0]

            st.success(f"Predicted Learning Type: {result}")

            new_row = pd.DataFrame([{
                "response_time":response_time,
                "num_retries":num_retries,
                "mistake_frequency":mistake_frequency,
                "study_duration":study_duration,
                "focus_score":focus_score,
                "engagement_score":engagement_score,
                "learning_type":result
            }])

            st.session_state.data = pd.concat([df,new_row],ignore_index=True)

            st.success("Session Saved Successfully!")

    # ======================
    # ANALYTICS
    # ======================
    elif menu == "Analytics":

        st.title("Analytics")

        fig = px.bar(df["learning_type"].value_counts(),
                     title="Learning Distribution")
        st.plotly_chart(fig, use_container_width=True)

        importances = model.feature_importances_
        features = df.drop("learning_type",axis=1).columns

        importance_df = pd.DataFrame({
            "Feature":features,
            "Importance":importances
        }).sort_values(by="Importance",ascending=False)

        fig2 = px.bar(importance_df,x="Importance",
                      y="Feature",orientation="h",
                      title="Feature Importance")
        st.plotly_chart(fig2,use_container_width=True)