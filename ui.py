"""Look and feel: CSS, logo and small HTML pieces."""
import base64
from html import escape

import pandas as pd

GRADIENT = "linear-gradient(90deg, #7b3ff2, #4f46e5)"

CSS = """
<style>
.stApp {background:
  radial-gradient(circle at 85% 8%, #f3d9fb 0, transparent 30%),
  radial-gradient(circle at 30% 12%, #cfe0ff 0, transparent 32%),
  linear-gradient(135deg, #eef1ff, #f8f2fd 55%, #eaf6fb);}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 2rem; max-width: 1150px;}
[data-testid="stSidebar"] {background: linear-gradient(180deg, #e9e6fd, #dfe3fc);}
[data-testid="stSidebar"] a {border-radius: 12px; padding: .55rem .8rem;}
[data-testid="stSidebar"] a:hover {background: #ffffff;}
.st-key-newchat button {background: GRADIENT; color: #fff; border: 0; border-radius: 12px; width: 100%; padding: .7rem;}
.st-key-newchat button p {color: #fff; font-weight: 600;}
.brand, .hero {text-align: center;}
.brand b {font-size: 1.25rem; display: block;}
.brand small {color: #55527a;}
.card {background: #ffffffb8; border-radius: 14px; padding: .8rem 1rem; box-shadow: 0 4px 14px #5b4bd51a; margin-bottom: .7rem;}
.promo {text-align: center; background: linear-gradient(135deg, #d5ccfb, #c4d4fb); font-weight: 600; font-size: .85rem;}
.badge {float: right; background: #d3f5e2; color: #12743f; border-radius: 10px; padding: 0 .6rem; font-size: .8rem;}
.badge.off {background: #fde0e0; color: #b42318;}
.avatar {display: inline-block; width: 34px; height: 34px; line-height: 34px; border-radius: 50%; background: GRADIENT; color: #fff; text-align: center; margin-right: .6rem; font-weight: 700;}
.greet {text-align: right; font-size: .85rem; font-weight: 600;}
.hero .title {font-size: 2.3rem; font-weight: 700; color: #17154a;}
.hero .accent {color: #6a35e8;}
.st-key-newchat, .st-key-newchat div, .st-key-newchat button {width: 100% !important;}
.st-key-askbar [data-testid="stForm"], .st-key-followbar [data-testid="stForm"] {background: #ffffffd0; border: 0; border-radius: 20px; padding: .7rem 1rem; box-shadow: 0 6px 20px #5b4bd51f;}
.st-key-askbar [data-testid="stFormSubmitButton"] button, .st-key-followbar [data-testid="stFormSubmitButton"] button {background: GRADIENT; border: 0; border-radius: 12px; width: 100%;}
.st-key-askbar [data-testid="stFormSubmitButton"] button p, .st-key-followbar [data-testid="stFormSubmitButton"] button p {color: #fff; font-weight: 600;}
.st-key-chips button {background: #ffffffd0; border: 0; border-radius: 12px; width: 100%; box-shadow: 0 3px 10px #5b4bd51a;}
.st-key-answer {background: #ffffffa8; border-radius: 18px; padding: 1.2rem; box-shadow: 0 6px 20px #5b4bd514;}
[data-testid="stCode"] pre {background: #17163a !important; border-radius: 12px;}
[data-testid="stCode"] code, [data-testid="stCode"] code span {color: #e8e6ff !important; background: transparent !important;}
[data-testid="stCode"] code .token.keyword {color: #c792ff !important; font-weight: 700;}
[data-testid="stCode"] code .token.function {color: #ffd866 !important;}
[data-testid="stCode"] button {color: #fff !important;}
.ok {background: #d3f5e2; color: #12743f; border-radius: 14px; padding: .8rem; text-align: center; font-weight: 600;}
.results {overflow-x: auto;}
.results table {width: 100%; border-collapse: collapse; background: #fff; font-size: .9rem;}
.results th {background: #eceafd; text-align: left !important; padding: .45rem .8rem; border: 1px solid #e2e0f5;}
.results td {padding: .35rem .8rem; border: 1px solid #e2e0f5;}
.summary {background: linear-gradient(135deg, #e6defc, #dde6fd); border-radius: 14px; padding: 1rem;}
.summary b {color: #6a35e8;}
</style>
""".replace("GRADIENT", GRADIENT)

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 100">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#2563eb"/></linearGradient></defs>
<path fill="url(#g)" d="M30 22v54c0 8 13 14 30 14s30-6 30-14V22z"/>
<ellipse cx="60" cy="22" rx="30" ry="13" fill="#a78bfa"/>
<path fill="none" stroke="#fff" stroke-width="4" d="M30 40c0 8 13 14 30 14s30-6 30-14M30 58c0 8 13 14 30 14s30-6 30-14"/>
<path fill="#8b5cf6" d="M103 52l4 10 10 4-10 4-4 10-4-10-10-4 10-4z"/></svg>"""

LOGO = "data:image/svg+xml;base64," + base64.b64encode(LOGO_SVG.encode()).decode()

MONEY_WORDS = ("sales", "amount", "price", "revenue", "spent")


def logo(width):
    return f"<img src='{LOGO}' width='{width}' alt='database logo'>"


def results_table(df):
    """HTML table with friendly headings and rupee formatting."""
    view = df.copy()
    for position, name in enumerate(view.columns):
        if any(word in str(name).lower() for word in MONEY_WORDS):
            values = view.iloc[:, position]
            numbers = pd.to_numeric(values, errors="coerce")
            if numbers.notna().all():
                view.isetitem(position, numbers.map(lambda v: f"₹ {v:,.0f}" if v == int(v) else f"₹ {v:,.2f}"))
    view.columns = [str(name).replace("_", " ").title() for name in view.columns]
    return f"<div class='results'>{view.to_html(index=False, border=0)}</div>"


def summary_card(text):
    body = escape(text).replace("\n", "<br>")
    return f"<div class='summary'><b>✨ Summary</b><br>{body}</div>"
