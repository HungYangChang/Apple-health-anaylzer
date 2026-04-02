"""Streamlit dashboard for Apple Health data analysis."""

import streamlit as st


def main() -> None:
    st.set_page_config(
        page_title="Apple Health Analyzer",
        page_icon="",
        layout="wide",
    )

    st.title("Apple Health Analyzer")

    page = st.sidebar.radio(
        "Navigation",
        ["Overview", "Trends", "Correlations", "Anomalies", "Data Explorer"],
    )

    if page == "Overview":
        from src.dashboard.pages.overview import render
    elif page == "Trends":
        from src.dashboard.pages.trends import render
    elif page == "Correlations":
        from src.dashboard.pages.correlations import render
    elif page == "Anomalies":
        from src.dashboard.pages.anomalies import render
    else:
        from src.dashboard.pages.explorer import render

    render()


if __name__ == "__main__":
    main()
