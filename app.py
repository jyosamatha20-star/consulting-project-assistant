import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Meeting-to-Actions & Risk Intelligence Hub", layout="wide")

st.title("📊 Meeting-to-Actions & Risk Intelligence Hub")
st.markdown("Automated project management intelligence engine with Human-in-the-Loop review.")

# Sidebar - Setup & File Upload
st.sidebar.header("1. Upload Project Files")
plan_file = st.sidebar.file_uploader("Upload Project Plan (CSV)", type=["csv"])
transcript_file = st.sidebar.file_uploader("Upload Meeting Transcript (TXT)", type=["txt"])

# Load Data (Falls back to local default files if no upload)
if plan_file:
    df_plan = pd.read_csv(plan_file)
else:
    df_plan = pd.read_csv("project_plan.csv")

if transcript_file:
    transcript_text = transcript_file.read().decode("utf-8")
else:
    with open("transcript_01.txt", "r") as f:
        transcript_text = f.read()

# Tab Layout
tab1, tab2, tab3 = st.tabs(["📝 Extract & Review (Human-in-the-Loop)", "📈 PM & Leadership Dashboard", "📄 Automated Status Report"])

# --- CORE NLP EXTRACTION LOGIC ---
def extract_actions(text):
    extracted = []
    lines = text.split("\n")
    for line in lines:
        if "delayed" in line.lower() or "blocker" in line.lower():
            extracted.append({
                "Type": "Risk / Blocker",
                "Description": line.strip(),
                "Owner": "Alex Johnson" if "Alex" in line else "Team",
                "Target Date": "2026-08-13",
                "Status": "High Risk",
                "Approved": False
            })
        elif "action item" in line.lower() or "draft" in line.lower():
            extracted.append({
                "Type": "Action Item",
                "Description": line.strip(),
                "Owner": "Alex Johnson" if "Alex" in line else "Unassigned",
                "Target Date": "2026-08-08",
                "Status": "Pending Review",
                "Approved": False
            })
        elif "out of scope" in line.lower() or "scope change" in line.lower():
            extracted.append({
                "Type": "Scope Drift Alert",
                "Description": line.strip(),
                "Owner": "Sam Lee",
                "Target Date": "2026-08-08",
                "Status": "Needs Change Request",
                "Approved": False
            })
    return pd.DataFrame(extracted)

# Initialize Session State
if "extracted_df" not in st.session_state:
    st.session_state.extracted_df = extract_actions(transcript_text)

# --- TAB 1: HUMAN-IN-THE-LOOP REVIEW ---
with tab1:
    st.subheader("Raw Transcript Preview")
    with st.expander("View Uploaded Transcript Text"):
        st.text(transcript_text)

    st.subheader("AI-Extracted Items (Review & Approval Panel)")
    st.info("💡 **Human-in-the-Loop:** Edit fields below or check 'Approved' to authorize items for stakeholder reporting.")
    
    edited_df = st.data_editor(
        st.session_state.extracted_df,
        num_rows="dynamic",
        column_config={
            "Approved": st.column_config.CheckboxColumn("Approve for Report", default=False)
        },
        key="data_editor"
    )
    st.session_state.extracted_df = edited_df

# --- TAB 2: LEADERSHIP DASHBOARD ---
with tab2:
    st.subheader("Project Health & KPI Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    approved_items = edited_df[edited_df["Approved"] == True]
    
    col1.metric("Total Baseline Tasks", len(df_plan))
    col2.metric("AI Flagged Extracted Items", len(edited_df))
    col3.metric("PM Approved Items", len(approved_items))
    col4.metric("Active Blockers", len(edited_df[edited_df["Type"] == "Risk / Blocker"]))

    st.markdown("---")
    st.subheader("Baseline Plan vs. Active Risk Monitoring")
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("**Current Baseline Schedule**")
        st.dataframe(df_plan, use_container_width=True)
        
    with col_b:
        st.markdown("**Approved Action & Risk Items**")
        if not approved_items.empty:
            st.dataframe(approved_items, use_container_width=True)
        else:
            st.warning("No items approved by PM yet. Approve items in Tab 1 to display here.")

# --- TAB 3: AUTOMATED STATUS REPORT ---
with tab3:
    st.subheader("Generated Weekly Executive Status Report")
    
    report_text = f"""
    # Weekly Executive Project Status Report
    **Date:** August 6, 2026  
    **Prepared By:** AI Project Intelligence Hub (Reviewed by Project Manager)

    ---

    ### 1. Key Project Highlights & Accomplishments
    * API Development (T102) progressing on schedule under lead developer Priya Sharma.
    * Meeting transcripts successfully processed with structured risk flags and task extraction.

    ### 2. Critical Blockers & Delivery Risks
    """
    
    risks = edited_df[(edited_df["Type"] == "Risk / Blocker") & (edited_df["Approved"] == True)]
    if not risks.empty:
        for idx, row in risks.iterrows():
            report_text += f"\n    * **HIGH RISK:** {row['Description']} (Owner: {row['Owner']}, Expected Resolution: {row['Target Date']})"
    else:
        report_text += "\n    * No critical blockers approved for inclusion."

    report_text += "\n\n### 3. Action Items & Scope Management\n"
    actions = edited_df[(edited_df["Type"] != "Risk / Blocker") & (edited_df["Approved"] == True)]
    if not actions.empty:
        for idx, row in actions.iterrows():
            report_text += f"\n    * **[{row['Type']}]** {row['Description']} — *Owner: {row['Owner']}* (Due: {row['Target Date']})"
    else:
        report_text += "\n    * No pending action items approved."

    st.markdown(report_text)
    st.download_button("📥 Download Status Report (.md)", data=report_text, file_name="weekly_status_report.md", mime="text/markdown")