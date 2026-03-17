import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import plotly.express as px

# --- DATABASE SETUP ---
conn = sqlite3.connect('church_attendance.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS attendance 
             (id INTEGER PRIMARY KEY, name TEXT, mobile TEXT, residence TEXT, 
              year_of_study TEXT, timestamp DATETIME)''')
conn.commit()

# --- APP CONFIG & BRANDING ---
st.set_page_config(page_title="TUKCU Attendance", page_icon="⛪", layout="wide")

# Simplified Text-Only Header (Fixes the MediaFileStorageError)
st.markdown("<h1 style='text-align: center; color: #004B87;'>THE TECHNICAL UNIVERSITY OF KENYA CHRISTIAN UNION</h1>",
            unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center;'>USHERING FAMILY || SUNDAY SERVICE ATTENDANCE SHEET</h3>",
            unsafe_allow_html=True)
st.write(f"<p style='text-align: center;'><b>Date:</b> {datetime.now().strftime('%A, %d %B %Y')}</p>",
         unsafe_allow_html=True)
st.divider()

# --- SIDEBAR: LINKS & SOCIALS ---
with st.sidebar:
    st.header("Quick Links")
    st.markdown("🔗 [YouTube Channel](https://www.youtube.com/@tukchristianunion)")
    st.markdown("📘 [Facebook Page](https://www.facebook.com/TUKChristianUnion)")
    st.markdown("📸 [Instagram](https://www.instagram.com/tuk_christian_union)")
    st.divider()
    st.info("📍 Haile Selassie Ave, Nairobi\n\n📞 +254 757761784")

# --- NAVIGATION TABS ---
tabs = st.tabs(["Check-in Form", "Attendance Table", "Trends & Analytics"])

# --- TAB 1: FORM (WITH AUTOCOMPLETE) ---
with tabs[0]:
    st.header("Member Check-in")
    existing_data = pd.read_sql("SELECT DISTINCT name, mobile, residence, year_of_study FROM attendance", conn)
    name_search = st.selectbox("Search Member Name", options=[""] + list(existing_data['name'].unique()))

    if name_search:
        member = existing_data[existing_data['name'] == name_search].iloc[0]
        def_mob, def_res, def_yr = member['mobile'], member['residence'], member['year_of_study']
    else:
        def_mob, def_res, def_yr = "", "", "1.1"

    with st.form("entry_form", clear_on_submit=True):
        f_name = st.text_input("Full Name", value=name_search if name_search else "")
        f_mobile = st.text_input("Mobile Number", value=def_mob)
        f_res = st.text_input("Residence", value=def_res)
        f_year = st.selectbox("Year of Study",
                              ["1.1", "1.2", "2.1", "2.2", "3.1", "3.2", "4.1", "4.2", "5.1", "5.2", "ASSOCIATE",
                               "VISITOR"],
                              index=0 if not name_search else ["1.1", "1.2", "2.1", "2.2", "3.1", "3.2", "4.1", "4.2",
                                                               "5.1", "5.2", "ASSOCIATE", "VISITOR"].index(def_yr))

        if st.form_submit_button("Submit Record"):
            if f_name and f_mobile:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                c.execute(
                    "INSERT INTO attendance (name, mobile, residence, year_of_study, timestamp) VALUES (?,?,?,?,?)",
                    (f_name, f_mobile, f_res, f_year, now))
                conn.commit()
                st.success(f"Welcome {f_name}! Record saved.")
                st.rerun()
            else:
                st.error("Please fill in Name and Mobile Number.")

# --- TAB 2: DATA LOGS ---
with tabs[1]:
    st.header("Attendance Logs")
    all_records = pd.read_sql(
        "SELECT name, mobile, residence, year_of_study, timestamp FROM attendance ORDER BY timestamp DESC", conn)
    st.dataframe(all_records, use_container_width=True)

    if not all_records.empty:
        csv = all_records.to_csv(index=False).encode('utf-8')
        st.download_button(label="📥 Download Attendance CSV", data=csv, file_name="TUKCU_Attendance.csv",
                           mime="text/csv")
        st.divider()
        st.write("**Usher on Duty:** ____________________")
        st.write("**Signature:** ____________________")

# --- TAB 3: ANALYTICS ---
with tabs[2]:
    st.header("Service Trends")
    if not all_records.empty:
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(px.pie(all_records, names='year_of_study', title="Year of Study Distribution"))
        with c2:
            st.plotly_chart(px.bar(all_records['residence'].value_counts(), title="Attendance by Residence"))
    else:
        st.info("Analytics will appear once data is recorded.")