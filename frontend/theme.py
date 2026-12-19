"""Scoped, responsive styling for native Streamlit components."""

import streamlit as st


def apply_theme():
    st.html("""
<style>
 :root { --ef-text: #0f172a; --ef-muted: #475569; --ef-blue: #2563eb; }
 .stApp { background: #f8fafc; color: var(--ef-text); }
 .stApp, .stApp button, .stApp input, .stApp select {
   font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
 }
 [data-testid="stHeader"] { background: #f8fafc; }
 [data-testid="stMainBlockContainer"] { padding: 4.25rem 2rem 3rem; max-width: 1500px; }
 h1 { font-size: 1.8rem !important; font-weight: 650 !important; letter-spacing: -.045rem; padding-top: 0 !important; }
 h2, h3 { letter-spacing: -.02rem; }
 h3 { font-size: 1.12rem !important; font-weight: 600 !important; }
 [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--ef-muted); }
 [data-testid="stCaptionContainer"] { opacity: 1; }
 [data-testid="stMain"] [data-testid="stVerticalBlock"] { gap: .65rem; }
 .st-key-filters, .st-key-forecast_chart, .st-key-expected_card, .st-key-average_card, .st-key-period_card {
   background: #fff; border-color: #e2e8f0 !important; border-radius: 12px !important;
 }
 [data-testid="stMetric"] { padding: .15rem .2rem; }
 [data-testid="stMetricLabel"] { color: var(--ef-muted); font-size: .85rem; }
 [data-testid="stMetricValue"] { font-size: 2rem; font-weight: 650; font-variant-numeric: tabular-nums; letter-spacing: -.05rem; }
 .st-key-expected_card [data-testid="stMetricValue"] { color: #2563eb; }
 .st-key-period_card [data-testid="stMetricValue"] { font-size: clamp(1.1rem, 1.65vw, 1.55rem); letter-spacing: -.03rem; }
 .st-key-expected_card, .st-key-average_card, .st-key-period_card { min-height: 132px; }
 [data-testid="stMetricDelta"] { color: var(--ef-muted); }
 [data-testid="stSidebar"] { background: #14243d; width: 248px !important; min-width: 248px; }
 [data-testid="stSidebarUserContent"] { padding-top: 1.2rem; }
 [data-testid="stSidebar"] [data-testid="stSidebarContent"] { background: #14243d; }
 [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
 [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
 [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color: #cbd5e1; }
 [data-testid="stSidebar"] [data-testid="stRadio"] label { color: #e2e8f0; min-height: 46px; border-radius: 8px; padding: .45rem .65rem; margin: .12rem 0; }
 [data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: #203653; }
 [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) { background: #254576; color: #fff; }
 [data-testid="stSidebar"] [data-testid="stRadio"] label:focus-within { outline: 2px solid #93c5fd; outline-offset: 2px; }
 [data-testid="stSidebar"] [role="radiogroup"] { gap: .15rem; }
 [data-testid="stSidebar"] hr { border-color: #334155; }
 [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button { color: #e2e8f0; }
 [data-testid="stBaseButton-primary"] { background: #2563eb; border-color: #2563eb; color: #fff; }
 [data-testid="stBaseButton-secondary"], [data-testid="stDownloadButton"] button { border-color: #e2e8f0; background: #fff; color: #0f172a; }
 [data-testid="stButton"] button, [data-testid="stDownloadButton"] button, [data-testid="stLinkButton"] a { min-height: 44px; border-radius: 8px; }
 .stApp button:focus-visible, .stApp input:focus-visible { outline: 2px solid #2563eb; outline-offset: 2px; }
 [data-testid="stSelectbox"] > div > div, [data-testid="stNumberInput"] input { min-height: 44px; }
 .ef-brand { display: flex; align-items: center; gap: 10px; margin: 0 0 6px; color: #fff; font-size: 21px; font-weight: 700; letter-spacing: -.5px; }
 .ef-logo { display: inline-flex; align-items: center; justify-content: center; width: 32px; height: 32px; border-radius: 8px; background: #2563eb; font-size: 24px; }
 .ef-brand-sub { font-size: 11px; color: #aebfd5; margin: 0 0 22px 42px; }
 .ef-eyebrow { color: #64748b; font-size: 11px; letter-spacing: .1em; font-weight: 600; margin: 0 0 4px; }
 .ef-intro { margin: -10px 0 8px; color: #475569; font-size: 14px; }
 .ef-context { display: inline-flex; align-items: center; gap: 7px; color: #92400e; background: #fff7e6; padding: 5px 10px; border-radius: 6px; font-size: 12px; margin: 0 0 14px; }
 .ef-dot { width: 6px; height: 6px; border-radius: 50%; background: #b45309; }
 .ef-notice { padding: 10px 12px; border-radius: 7px; background: #fff7e6; color: #92400e; font-size: 13px; line-height: 1.5; }
 .ef-notice-neutral { background: #f1f5f9; color: #475569; }
 .ef-lineage { padding: 14px 18px; border: 1px solid #e2e8f0; border-radius: 10px; background: #fff; color: #475569; line-height: 2; font-size: 13px; }
 .ef-lineage span { color: #2563eb; padding: 0 8px; }
 .ef-footer { color: #64748b; font-size: 12px; border-top: 1px solid #e2e8f0; padding-top: 16px; margin-top: 16px; }
 [data-testid="stExpander"] { background: #fff; border-color: #e2e8f0; border-radius: 10px; }
 [data-testid="stExpander"] summary { min-height: 44px; }
 [data-testid="stDataFrame"] { font-variant-numeric: tabular-nums; }
 @media (max-width: 1024px) {
   [data-testid="stMainBlockContainer"] { padding: 4rem 1.1rem 2rem; }
   [data-testid="stMetricValue"] { font-size: 1.6rem; }
 }
 @media (max-width: 640px) {
   [data-testid="stMainBlockContainer"] { padding: 4rem .9rem 2rem; }
   [data-testid="stSidebar"] { min-width: 0; }
   [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .6rem; }
   [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { width: 100% !important; flex: 1 1 100% !important; min-width: 0 !important; }
   h1 { font-size: 1.6rem !important; }
   [data-testid="stMetricValue"] { font-size: 1.8rem; }
   .ef-context { font-size: 11px; }
 }
</style>
""")


def brand():
    st.html("""<div class="ef-brand">
<span class="ef-logo" aria-hidden="true">↗</span>EdForecast</div><div class="ef-brand-sub">ENROLLMENT ANALYTICS</div>""")
