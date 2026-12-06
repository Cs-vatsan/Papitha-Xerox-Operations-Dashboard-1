import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------------------------------
# Page configuration
# -------------------------------------------------------
st.set_page_config(
    page_title="Papitha Xerox Dashboard",
    layout="wide"
)

# -------------------------------------------------------
# Minimal styling for KPI display
# -------------------------------------------------------
st.markdown("""
<style>
.metric-box {
    padding: 15px;
    border-radius: 10px;
    background-color: #1f2937;
    color: white;
    text-align: center;
}
.metric-title {
    font-size: 14px;
    color: #9ca3af;
}
.metric-value {
    font-size: 26px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------
# Dashboard title and purpose
# -------------------------------------------------------
st.title("Papitha Xerox Operational Dashboard")
st.markdown(
    "This dashboard provides an overview of job workload, completion performance, and scheduling patterns. "
    "It supports operational monitoring and helps identify inefficiencies in task management."
)

# -------------------------------------------------------
# Load dataset
# -------------------------------------------------------
df = pd.read_csv("cleaned_jobs.csv")
df['Due Date'] = pd.to_datetime(df['Due Date'])

# -------------------------------------------------------
# Sidebar filters
# -------------------------------------------------------
st.sidebar.header("Filters")

job_type = st.sidebar.multiselect(
    "Job Type",
    options=df['Job Type'].unique(),
    default=df['Job Type'].unique()
)

status = st.sidebar.selectbox(
    "Completion Status",
    ["All", "Completed", "Pending"]
)

date_range = st.sidebar.date_input(
    "Date Range",
    [df['Due Date'].min(), df['Due Date'].max()]
)

# -------------------------------------------------------
# Apply filtering logic
# -------------------------------------------------------
filtered_df = df[df['Job Type'].isin(job_type)]

if status == "Completed":
    filtered_df = filtered_df[filtered_df['Completed'] == 1]
elif status == "Pending":
    filtered_df = filtered_df[filtered_df['Completed'] == 0]

if len(date_range) == 2:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered_df = filtered_df[
        (filtered_df['Due Date'] >= start) &
        (filtered_df['Due Date'] <= end)
    ]

# -------------------------------------------------------
# Compute key performance indicators
# -------------------------------------------------------
total = len(filtered_df)
completed = filtered_df['Completed'].sum()
pending = total - completed
overdue = filtered_df['Overdue'].sum()
completion_rate = (completed / total * 100) if total > 0 else 0

# -------------------------------------------------------
# KPI display
# -------------------------------------------------------
col1, col2, col3, col4, col5 = st.columns(5)

col1.markdown(f"""
<div class="metric-box">
<div class="metric-title">Total Jobs</div>
<div class="metric-value">{total}</div>
</div>
""", unsafe_allow_html=True)

col2.markdown(f"""
<div class="metric-box">
<div class="metric-title">Completed Jobs</div>
<div class="metric-value">{completed}</div>
</div>
""", unsafe_allow_html=True)

col3.markdown(f"""
<div class="metric-box">
<div class="metric-title">Pending Jobs</div>
<div class="metric-value">{pending}</div>
</div>
""", unsafe_allow_html=True)

col4.markdown(f"""
<div class="metric-box">
<div class="metric-title">Overdue Jobs</div>
<div class="metric-value">{overdue}</div>
</div>
""", unsafe_allow_html=True)

col5.markdown(f"""
<div class="metric-box">
<div class="metric-title">Completion Rate</div>
<div class="metric-value">{completion_rate:.1f}%</div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# -------------------------------------------------------
# Visualisation: Job Type Distribution
# -------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Job Type Distribution")

    job_counts = filtered_df['Job Type'].value_counts().reset_index()
    job_counts.columns = ['Job Type', 'Count']

    fig = px.bar(
        job_counts,
        x='Job Type',
        y='Count',
        color='Job Type'
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# Visualisation: Completion Distribution
# -------------------------------------------------------
with col2:
    st.subheader("Completion Distribution")

    temp_df = filtered_df.copy()
    temp_df['Status'] = temp_df['Completed'].map({0: 'Pending', 1: 'Completed'})

    fig = px.pie(
        temp_df,
        names='Status'
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# Visualisation: Overdue Jobs and Time Trends
# -------------------------------------------------------
col3, col4 = st.columns(2)

with col3:
    st.subheader("Overdue Jobs")

    overdue_counts = filtered_df['Overdue'].value_counts().reset_index()
    overdue_counts.columns = ['Overdue', 'Count']

    fig = px.bar(
        overdue_counts,
        x='Overdue',
        y='Count',
        color='Overdue'
    )
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("Jobs Over Time")

    time_df = filtered_df.groupby(filtered_df['Due Date'].dt.date).size().reset_index(name='Count')

    fig = px.line(
        time_df,
        x='Due Date',
        y='Count'
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# Visualisation: Days Remaining Distribution
# -------------------------------------------------------
st.subheader("Days Remaining Distribution")

fig = px.histogram(
    filtered_df,
    x="Days Remaining",
    nbins=10
)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# Conditional insight (dynamic feedback)
# -------------------------------------------------------
st.markdown("---")

if overdue > 5:
    st.error("A relatively high number of overdue jobs is observed, indicating potential delays in processing.")
elif pending > completed:
    st.warning("Pending jobs exceed completed jobs, suggesting workload pressure.")
else:
    st.success("Completion levels appear stable relative to workload.")

# -------------------------------------------------------
# Interactive data table
# -------------------------------------------------------
st.subheader("Filtered Job Records")

st.dataframe(
    filtered_df.sort_values(by="Due Date"),
    use_container_width=True
)

# -------------------------------------------------------
# Final analytical insights
# -------------------------------------------------------
st.markdown("""
### Key Insights

- Job demand is concentrated in a small number of service categories, particularly Print and Online Applications  
- The completion rate remains relatively low, indicating ongoing workload pressure  
- Overdue jobs highlight areas where deadline adherence can be improved  
- Job scheduling is uneven across dates, with occasional workload peaks  
- High-volume services tend to show lower completion efficiency  

This dashboard enables continuous monitoring of operational performance and supports data-driven decision-making.
""")