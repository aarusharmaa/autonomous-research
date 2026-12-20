
import streamlit as st

from research_agent import run_research


# Page Configuration
st.set_page_config(
    page_title="Autonomous Research System",
    page_icon="🔍",
    layout="wide"
)


# Application Heading
st.title("Autonomous Research & Analysis System")

st.write(
    "An AI-powered system that researches, "
    "analyses and verifies information "
    "to generate detailed research reports."
)


# Research Topic Input
topic = st.text_area(
    "Enter your research topic:",
    placeholder="Example: Impact of AI agents on software development",
    height=120
)


# Generate Report Button
if st.button("Generate Research Report"):

    if topic.strip():

        with st.spinner("Researching your topic... Please wait."):

            result = run_research(topic)

        st.success("Research report generated successfully!")

        # Display Research Plan
        st.subheader("Research Plan")
        st.write(result["plan"])

        # Display Analysis
        st.subheader("Research Analysis")
        st.write(result["analysis"])

        # Display Verification
        st.subheader("Fact Verification")
        st.write(result["verification"])

        # Display Final Report
        st.subheader("Final Research Report")

        st.markdown(result["report"])

        # Download Report
        st.download_button(
            label="Download Research Report",
            data=result["report"],
            file_name="research_report.md",
            mime="text/markdown"
        )

    else:

        st.warning("Please enter a research topic.")
