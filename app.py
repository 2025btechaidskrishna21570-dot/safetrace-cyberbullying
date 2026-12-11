import streamlit as st
import streamlit.components.v1 as components
import hashlib
import json
import io
import os
import time
import random
import urllib.parse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import plotly.express as px
import qrcode
from PIL import Image
from fpdf import FPDF
from google import genai
from google.genai import types

# ================= 1. PAGE CONFIG =================
st.set_page_config(
    page_title="KAVACH | Citizen Cyber Forensics & Fraud Reporting Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ================= 2. INDIAN GOVT PORTAL CSS (DESKTOP + MOBILE RESPONSIVE) =================
st.markdown("""
<style>
    html, body, .stApp {
        background-color: #F3F5F8 !important;
        color: #1E293B !important;
        font-family: 'Segoe UI', 'Noto Sans', Arial, sans-serif !important;
        overflow-x: hidden !important;
    }
    .gov-topbar {
        background-color: #072540;
        color: #F8FAFC;
        padding: 6px 22px;
        font-size: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #1E3A5F;
        margin: -3rem -4rem 0 -4rem;
    }
    .gov-topbar span.helpline-pill {
        background-color: #B91C1C;
        color: #FFFFFF;
        padding: 2px 10px;
        border-radius: 3px;
        font-weight: 700;
        letter-spacing: 0.3px;
        display: inline-block;
    }
    .gov-masthead {
        background-color: #FFFFFF;
        border-bottom: 1px solid #CBD5E1;
        border-top: 3px solid #FF9933;
        padding: 16px 24px;
        margin: 0 -4rem 0 -4rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 4px rgba(15, 23, 42, 0.05);
    }
    .gov-brand {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .gov-title-main {
        font-size: 21px;
        font-weight: 800;
        color: #0B3B60;
        letter-spacing: 0.3px;
        line-height: 1.2;
        margin: 0;
    }
    .gov-title-sub {
        font-size: 12.5px;
        color: #475569;
        font-weight: 500;
        margin-top: 2px;
    }
    .gov-docket-box {
        background-color: #F8FAFC;
        border: 1px solid #94A3B8;
        border-left: 4px solid #0B3B60;
        padding: 8px 14px;
        border-radius: 4px;
        text-align: right;
        font-size: 12px;
        color: #0F172A;
    }
    .gov-advisory {
        background-color: #FFFBEB;
        border-top: 2px solid #138808;
        border-bottom: 1px solid #FDE68A;
        color: #92400E;
        padding: 8px 24px;
        margin: 0 -4rem 18px -4rem;
        font-size: 12.5px;
        font-weight: 600;
    }
    /* Responsive 6-Step Progress Bar (6 cols on Desktop, 2x3 grid on Mobile) */
    .gov-steps-wrap {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 10px;
        margin-bottom: 16px;
    }
    .gov-step {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 4px;
        padding: 9px 8px;
        text-align: center;
        font-size: 12.5px;
        font-weight: 600;
        color: #475569;
    }
    .gov-step-active {
        background-color: #0B3B60;
        border: 1px solid #0B3B60;
        color: #FFFFFF;
        box-shadow: 0 2px 4px rgba(11, 59, 96, 0.2);
    }
    .gov-step-done {
        background-color: #F0FDF4;
        border: 1px solid #86EFAC;
        color: #166534;
    }
    .gov-sec-hdr {
        background-color: #E2E8F0;
        border-left: 5px solid #0B3B60;
        padding: 10px 14px;
        font-size: 15.5px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 6px;
        border-radius: 0 4px 4px 0;
    }
    .gov-sec-sub {
        font-size: 13px;
        color: #475569;
        margin-bottom: 14px;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 5px !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important;
    }
    .stTextInput input, .stNumberInput input, .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        -webkit-text-fill-color: #0F172A !important;
        caret-color: #0F172A !important;
        border: 1.5px solid #64748B !important;
        border-radius: 4px !important;
        font-size: 14px !important;
    }
    .stTextInput input::placeholder, .stTextArea textarea::placeholder {
        color: #64748B !important;
        -webkit-text-fill-color: #64748B !important;
        opacity: 1 !important;
    }
    div[data-baseweb="select"] > div, div[data-baseweb="base-input"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1.5px solid #64748B !important;
        border-radius: 4px !important;
    }
    div[data-baseweb="select"] span, div[data-baseweb="select"] div {
        color: #0F172A !important;
        -webkit-text-fill-color: #0F172A !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background-color: #F8FAFC !important;
        border: 1.5px dashed #64748B !important;
        color: #0F172A !important;
    }
    [data-testid="stFileUploaderDropzone"] * {
        color: #1E293B !important;
        -webkit-text-fill-color: #1E293B !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background-color: #FFFFFF !important;
        color: #0B3B60 !important;
        -webkit-text-fill-color: #0B3B60 !important;
        border: 1px solid #0B3B60 !important;
    }
    label, .stMarkdown p, .stMarkdown li, .stCaption {
        color: #1E293B !important;
    }
    .stProgress > div > div > div > div {
        background-color: #0B3B60 !important;
    }
    .stProgress > div > div {
        background-color: #CBD5E1 !important;
    }
    button[kind="primary"] {
        background-color: #0B3B60 !important;
        color: #FFFFFF !important;
        border: 1px solid #072540 !important;
        border-radius: 4px !important;
        font-weight: 600 !important;
    }
    button[kind="primary"] p, button[kind="primary"] span {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }
    button[kind="primary"]:hover {
        background-color: #164E78 !important;
    }
    button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #0B3B60 !important;
        border: 1.5px solid #0B3B60 !important;
        border-radius: 4px !important;
        font-weight: 600 !important;
    }
    button[kind="secondary"] p, button[kind="secondary"] span {
        color: #0B3B60 !important;
        -webkit-text-fill-color: #0B3B60 !important;
    }
    /* KPI Metric Cards — Full Text Wrap Without Truncation */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-top: 3px solid #0B3B60 !important;
        padding: 12px 14px !important;
        border-radius: 4px !important;
        min-height: 98px !important;
    }
    div[data-testid="stMetricLabel"] p {
        color: #475569 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        white-space: normal !important;
    }
    div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] > div {
        color: #0B3B60 !important;
        font-weight: 800 !important;
        font-size: 21px !important;
        line-height: 1.25 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        word-break: break-word !important;
    }
    .gov-footer {
        background-color: #0B3B60;
        color: #E2E8F0;
        padding: 16px 24px;
        margin: 30px -4rem -4rem -4rem;
        font-size: 12px;
        text-align: center;
        border-top: 3px solid #FF9933;
    }

    /* ================= MOBILE VIEWPORT OVERRIDES (<= 768px) ================= */
    @media (max-width: 768px) {
        .gov-topbar {
            margin: -2.5rem -1rem 0 -1rem !important;
            padding: 8px 12px !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            gap: 5px !important;
            font-size: 11px !important;
            line-height: 1.4 !important;
        }
        .gov-masthead {
            margin: 0 -1rem 0 -1rem !important;
            padding: 12px !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            gap: 10px !important;
        }
        .gov-brand {
            align-items: flex-start !important;
            gap: 10px !important;
        }
        .gov-brand svg {
            width: 36px !important;
            height: 36px !important;
            flex-shrink: 0 !important;
        }
        .gov-title-main {
            font-size: 15.5px !important;
            line-height: 1.25 !important;
        }
        .gov-title-sub {
            font-size: 11.5px !important;
        }
        .gov-docket-box {
            width: 100% !important;
            text-align: left !important;
            padding: 7px 10px !important;
            box-sizing: border-box !important;
        }
        .gov-advisory {
            margin: 0 -1rem 14px -1rem !important;
            padding: 8px 12px !important;
            font-size: 11.5px !important;
            line-height: 1.4 !important;
        }
        .gov-steps-wrap {
            grid-template-columns: repeat(2, 1fr) !important;
            gap: 6px !important;
            margin-bottom: 12px !important;
        }
        .gov-step {
            padding: 7px 6px !important;
            font-size: 11.5px !important;
        }
        .gov-sec-hdr {
            font-size: 14px !important;
            padding: 8px 10px !important;
        }
        .gov-sec-sub {
            font-size: 12px !important;
        }
        div[data-testid="stMetric"] {
            min-height: auto !important;
            padding: 10px 12px !important;
        }
        div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] > div {
            font-size: 18px !important;
        }
        .gov-footer {
            margin: 24px -1rem -3rem -1rem !important;
            padding: 14px 12px !important;
            font-size: 11px !important;
        }
    }
</style>
""", unsafe_allow_html=True)

PRIMARY_MODEL = "gemini-2.5-flash"
FALLBACK_MODEL = "gemini-3.5-flash-lite"

# ================= 3. 8 INDIAN LANGUAGES (100% SEPARATE & PURE) =================
LANGUAGES = {
    "English": {"native": "English", "sub": "Proceed in English"},
    "Hindi": {"native": "हिन्दी", "sub": "हिन्दी में आगे बढ़ें"},
    "Marathi": {"native": "मराठी", "sub": "मराठीत पुढे जा"},
    "Punjabi": {"native": "ਪੰਜਾਬੀ", "sub": "ਪੰਜਾਬੀ ਵਿੱਚ ਅੱਗੇ ਵਧੋ"},
    "Gujarati": {"native": "ગુજરાતી", "sub": "ગુજરાતીમાં આગળ વધੋ"},
    "Kannada": {"native": "ಕನ್ನಡ", "sub": "ಕನ್ನಡದಲ್ಲಿ ಮುಂದುವರಿಯಿರಿ"},
    "Tamil": {"native": "தமிழ்", "sub": "தமிழில் தொடரவும்"},
    "Telugu": {"native": "తెలుగు", "sub": "తెలుగులో కొనసాగండి"},
}

UI_TEXT = {
    "English": {
        "topbar_left": "GOVERNMENT OF INDIA &nbsp;|&nbsp; Citizen Cyber Forensics &amp; Digital Evidence Portal",
        "p1_title": "PORTAL LANGUAGE SELECTION",
        "p1_sub": "Select your preferred official or regional language to proceed with cybercrime documentation and legal dossier generation.",
        "steps": ["01. Language", "02. Applicant Details", "03. Evidence & Logs", "04. Forensic Analysis", "05. Legal Dossier & GPS", "06. Filing Procedure"],
        "p2_title": "SECTION A: COMPLAINANT / APPLICANT PARTICULARS",
        "p2_sub": "Provide accurate personal particulars below. These details will be automatically populated into your formal Cyber Cell Application and Section 63(4) BSA Certificate.",
        "p3_title": "SECTION B: DIGITAL EVIDENCE & SUSPICIOUS COMMUNICATION SUBMISSION",
        "p3_sub": "Upload supporting digital files (screenshots, video, audio recordings), enter suspicious URLs, or paste fraudulent SMS/chat text for forensic evaluation.",
        "p4_title": "SECTION C: FORENSIC RISK & FRAUD EVALUATION REPORT",
        "p4_sub": "Automated assessment of fraud probability, threat severity, required financial records, and chronological evidence log.",
        "bank_alert": "STATUTORY NOTICE: FINANCIAL / BANKING FRAUD INDICATORS DETECTED",
        "bank_hdr": "Mandatory Supporting Financial & Banking Documents",
        "bank_desc": "Because this complaint involves suspected banking or financial fraud, please attach the following documents for Cyber Cell investigation and account freeze action:",
        "bank_up": "Attach Bank Account Statement / UTR Transaction Receipt (Optional — auto-appended to PDF Dossier):",
        "p5_title": "SECTION D: GENERATED POLICE COMPLAINT APPLICATION, PDF DOSSIER & POLICE STATION LOCATOR",
        "p5_sub": "Review and download your official signed-ready PDF dossier first, then use the GPS locator below to find your nearest Cyber Crime Police Station.",
        "gps_hdr": "NEAREST CYBER CRIME POLICE STATION, LOCAL POLICE STATION & CSC LOCATOR",
        "gps_desc": "Locate the nearest authorized police station or Common Service Centre (Cyber Cafe) to print and submit your physical dossier:",
        "p6_title": "SECTION E: OFFICIAL SUBMISSION & REDRESSAL PROCEDURE",
        "p6_sub": "Follow the official channels below to submit your generated PDF dossier and initiate immediate fraud mitigation."
    },
    "Hindi": {
        "topbar_left": "भारत सरकार &nbsp;|&nbsp; नागरिक साइबर फॉरेंसिक एवं डिजिटल साक्ष्य पोर्टल",
        "p1_title": "पोर्टल भाषा का चयन करें",
        "p1_sub": "साइबर अपराध दस्तावेजीकरण और कानूनी डोजियर तैयार करने के लिए अपनी पसंदीदा भाषा चुनें।",
        "steps": ["01. भाषा चयन", "02. आवेदक विवरण", "03. डिजिटल साक्ष्य", "04. फॉरेंसिक विश्लेषण", "05. आवेदन और GPS", "06. जमा प्रक्रिया"],
        "p2_title": "खंड अ: शिकायतकर्ता / आवेदक का व्यक्तिगत विवरण",
        "p2_sub": "नीचे अपना सही व्यक्तिगत विवरण दर्ज करें। यह जानकारी आपके आधिकारिक साइबर सेल आवेदन और धारा 63(4) BSA प्रमाणपत्र में स्वतः भरी जाएगी।",
        "p3_title": "खंड ब: डिजिटल साक्ष्य एवं संदिग्ध संदेश प्रस्तुति",
        "p3_sub": "समर्थनकारी डिजिटल फाइलें (स्क्रीनशॉट, वीडियो, ऑडियो रिकॉर्डिंग), संदिग्ध वेबसाइट लिंक अपलोड करें या बैंक फ्रॉड/धमकी संदेश पेस्ट करें।",
        "p4_title": "खंड स: फॉरेंसिक जोखिम एवं धोखाधड़ी मूल्यांकन रिपोर्ट",
        "p4_sub": "धोखाधड़ी की संभावना, खतरे की गंभीरता, आवश्यक बैंकिंग दस्तावेजों और क्रोनोलॉजिकल साक्ष्य का स्वचालित मूल्यांकन।",
        "bank_alert": "वैधानिक सूचना: वित्तीय / बैंकिंग धोखाधड़ी के संकेत पाए गए हैं",
        "bank_hdr": "आवश्यक बैंकिंग एवं लेनदेन समर्थन दस्तावेज",
        "bank_desc": "चूंकि यह शिकायत बैंकिंग या वित्तीय धोखाधड़ी से संबंधित है, कृपया साइबर सेल जांच और खाता फ्रीज कार्रवाई हेतु निम्नलिखित दस्तावेज संलग्न करें:",
        "bank_up": "बैंक खाता स्टेटमेंट / UTR लेनदेन रसीद संलग्न करें (वैकल्पिक — PDF डोजियर में स्वतः जुड़ जाएगा):",
        "p5_title": "खंड द: तैयार पुलिस शिकायत आवेदन, PDF डोजियर एवं पुलिस स्टेशन लोकेटर",
        "p5_sub": "पहले अपना आधिकारिक PDF डोजियर डाउनलोड करें, तत्पश्चात नीचे दिए गए GPS लोकेटर से नजदीकी साइबर अपराध पुलिस स्टेशन खोजें।",
        "gps_hdr": "नजदीकी साइबर अपराध पुलिस स्टेशन, स्थानीय थाना एवं जन सेवा केंद्र (GPS)",
        "gps_desc": "रिपोर्ट प्रिंट करने और भौतिक रूप से जमा करने के लिए नजदीकी अधिकृत पुलिस स्टेशन या साइबर कैफे खोजें:",
        "p6_title": "खंड य: आधिकारिक प्रस्तुति एवं निवारण प्रक्रिया",
        "p6_sub": "अपना जनरेट किया गया PDF डोजियर जमा करने और तत्काल कार्रवाई हेतु नीचे दिए गए आधिकारिक माध्यमों का पालन करें।"
    },
    "Marathi": {
        "topbar_left": "भारत सरकार &nbsp;|&nbsp; नागरिक सायबर फॉरेन्सिक आणि डिजिटल पुरावा पोर्टल",
        "p1_title": "पोर्टल भाषा निवडा",
        "p1_sub": "सायबर गुन्हा दस्तऐवजीकरण आणि कायदेशीर अहवाल तयार करण्यासाठी तुमची पसंतीची भाषा निवडा.",
        "steps": ["01. भाषा", "02. अर्जदार तपशील", "03. डिजिटल पुरावे", "04. फॉरेन्सिक अहवाल", "05. अर्ज आणि GPS", "06. सादर प्रक्रिया"],
        "p2_title": "विभाग अ: तक्रारदार / अर्जदाराचा वैयक्तिक तपशील",
        "p2_sub": "खाली अचूक वैयक्तिक माहिती भरा. हा तपशील तुमच्या अधिकृत सायबर सेल अर्जात आपोआप भरला जाईल.",
        "p3_title": "विभाग ब: डिजिटल पुरावे आणि संशयास्पद संदेश",
        "p3_sub": "स्क्रीनशॉट, व्हिडिओ, ऑडिओ रेकॉर्डिंग, संशयास्पद लिंक अपलोड करा किंवा संदेश पेस्ट करा.",
        "p4_title": "विभाग क: फॉरेन्सिक जोखीम आणि फसवणूक मूल्यांकन अहवाल",
        "p4_sub": "फसवणुकीची शक्यता, धोक्याची तीव्रता आणि आवश्यक बँक कागदपत्रांचे मूल्यांकन.",
        "bank_alert": "वैधानिक सूचना: आर्थिक / बँकिंग फसवणुकीचे संकेत आढळले आहेत",
        "bank_hdr": "आवश्यक बँकिंग आणि व्यवहार कागदपत्रे",
        "bank_desc": "हे प्रकरण बँकिंग फसवणुकीशी संबंधित असल्याने कृपया खालील कागदपत्रे जोडा:",
        "bank_up": "बँक स्टेटमेंट / व्यवहार पावती जोडा (पर्यायी):",
        "p5_title": "विभाग ड: तयार पोलीस तक्रार अर्ज, PDF अहवाल आणि पोलीस स्टेशन लोकेटर",
        "p5_sub": "प्रथम तुमचा अधिकृत PDF अहवाल डाउनलोड करा आणि नंतर जवळचे सायबर पोलीस स्टेशन शोधा.",
        "gps_hdr": "जवळचे सायबर पोलीस स्टेशन, स्थानिक पोलीस ठाणे आणि सायबर कॅफे (GPS)",
        "gps_desc": "अहवाल प्रिंट करण्यासाठी आणि सादर करण्यासाठी जवळचे केंद्र शोधा:",
        "p6_title": "विभाग इ: अधिकृत तक्रार सादर करण्याची प्रक्रिया",
        "p6_sub": "PDF अहवाल सादर करण्यासाठी खालील अधिकृत पोर्टलचा वापर करा."
    },
    "Punjabi": {
        "topbar_left": "ਭਾਰਤ ਸਰਕਾਰ &nbsp;|&nbsp; ਨਾਗਰਿਕ ਸਾਈਬਰ ਫੋਰੈਂਸਿਕ ਅਤੇ ਡਿਜੀਟਲ ਸਬੂਤ ਪੋਰਟਲ",
        "p1_title": "ਪੋਰਟਲ ਭਾਸ਼ਾ ਚੁਣੋ",
        "p1_sub": "ਸਾਈਬਰ ਅਪਰਾਧ ਦਸਤਾਵੇਜ਼ ਅਤੇ ਕਾਨੂੰਨੀ ਰਿਪੋਰਟ ਤਿਆਰ ਕਰਨ ਲਈ ਆਪਣੀ ਪਸੰਦੀਦਾ ਭਾਸ਼ਾ ਚੁਣੋ।",
        "steps": ["01. ਭਾਸ਼ਾ", "02. ਬਿਨੈਕਾਰ ਵੇਰਵੇ", "03. ਡਿਜੀਟਲ ਸਬੂਤ", "04. ਫੋਰੈਂਸਿਕ ਰਿਪੋਰਟ", "05. ਅਰਜ਼ੀ ਅਤੇ GPS", "06. ਜਮ੍ਹਾਂ ਪ੍ਰਕਿਰਿਆ"],
        "p2_title": "ਭਾਗ ੳ: ਸ਼ਿਕਾਇਤਕਰਤਾ / ਬਿਨੈਕਾਰ ਦੇ ਨਿੱਜੀ ਵੇਰਵੇ",
        "p2_sub": "ਹੇਠਾਂ ਸਹੀ ਨਿੱਜੀ ਵੇਰਵੇ ਦਰਜ ਕਰੋ। ਇਹ ਵੇਰਵੇ ਤੁਹਾਡੀ ਅਧਿਕਾਰਤ ਪੁਲਿਸ ਅਰਜ਼ੀ ਵਿੱਚ ਆਪਣੇ ਆਪ ਭਰੇ ਜਾਣਗੇ।",
        "p3_title": "ਭਾਗ ਅ: ਡਿਜੀਟਲ ਸਬੂਤ ਅਤੇ ਸ਼ੱਕੀ ਸੁਨੇਹਾ",
        "p3_sub": "ਸਕ੍ਰੀਨਸ਼ਾਟ, ਵੀਡੀਓ, ਆਡੀਓ ਰਿਕਾਰਡਿੰਗ, ਲਿੰਕ ਅੱਪਲੋਡ ਕਰੋ ਜਾਂ ਸ਼ੱਕੀ ਸੁਨੇਹਾ ਪੇਸਟ ਕਰੋ।",
        "p4_title": "ਭਾਗ ੲ: ਫੋਰੈਂਸਿਕ ਜੋਖਮ ਅਤੇ ਧੋਖਾਧੜੀ ਮੁਲਾਂਕਣ ਰਿਪੋਰਟ",
        "p4_sub": "ਧੋਖਾਧੜੀ ਦੀ ਸੰਭਾਵਨਾ, ਖ਼ਤਰੇ ਦੀ ਗੰਭੀਰਤਾ ਅਤੇ ਲੋੜੀਂਦੇ ਬੈਂਕ ਦਸਤਾਵੇਜ਼ਾਂ ਦਾ ਮੁਲਾਂਕਣ।",
        "bank_alert": "ਕਾਨੂੰਨੀ ਸੂਚਨਾ: ਵਿੱਤੀ / ਬੈਂਕਿੰਗ ਧੋਖਾਧੜੀ ਦੇ ਸੰਕੇਤ ਮਿਲੇ ਹਨ",
        "bank_hdr": "ਲੋੜੀਂਦੇ ਬੈਂਕਿੰਗ ਅਤੇ ਲੈਣ-ਦੇਣ ਦਸਤਾਵੇਜ਼",
        "bank_desc": "ਕਿਉਂਕਿ ਇਹ ਮਾਮਲਾ ਬੈਂਕਿੰਗ ਧੋਖਾਧੜੀ ਨਾਲ ਸਬੰਧਤ ਹੈ, ਕਿਰਪਾ ਕਰਕੇ ਹੇਠ ਲਿਖੇ ਦਸਤਾਵੇਜ਼ ਨੱਥੀ ਕਰੋ:",
        "bank_up": "ਬੈਂਕ ਸਟੇਟਮੈਂਟ / ਲੈਣ-ਦੇਣ ਰਸੀਦ ਨੱਥੀ ਕਰੋ:",
        "p5_title": "ਭਾਗ ਸ: ਤਿਆਰ ਪੁਲਿਸ ਅਰਜ਼ੀ, PDF ਰਿਪੋਰਟ ਅਤੇ ਪੁਲਿਸ ਸਟੇਸ਼ਨ ਲੋਕੇਟਰ",
        "p5_sub": "ਪਹਿਲਾਂ ਆਪਣੀ ਅਧਿਕਾਰਤ PDF ਰਿਪੋਰਟ ਡਾਊਨਲੋਡ ਕਰੋ, ਫਿਰ ਨੇੜਲਾ ਸਾਈਬਰ ਪੁਲਿਸ ਸਟੇਸ਼ਨ ਲੱਭੋ।",
        "gps_hdr": "ਨੇੜਲਾ ਸਾਈਬਰ ਪੁਲਿਸ ਸਟੇਸ਼ਨ, ਸਥਾਨਕ ਥਾਣਾ ਅਤੇ ਸਾਈਬਰ ਕੈਫੇ (GPS)",
        "gps_desc": "ਰਿਪੋਰਟ ਪ੍ਰਿੰਟ ਕਰਨ ਅਤੇ ਜਮ੍ਹਾਂ ਕਰਵਾਉਣ ਲਈ ਨੇੜਲਾ ਕੇਂਦਰ ਲੱਭੋ:",
        "p6_title": "ਭਾਗ ਹ: ਅਧਿਕਾਰਤ ਜਮ੍ਹਾਂ ਪ੍ਰਕਿਰਿਆ",
        "p6_sub": "ਆਪਣੀ PDF ਰਿਪੋਰਟ ਜਮ੍ਹਾਂ ਕਰਵਾਉਣ ਲਈ ਹੇਠ ਲਿਖੇ ਅਧਿਕਾਰਤ ਪੋਰਟਲਾਂ ਦੀ ਵਰਤੋਂ ਕਰੋ।"
    },
    "Gujarati": {
        "topbar_left": "ભારત સરકાર &nbsp;|&nbsp; નાગરિક સાયબર ફોરેન્સિક અને ડિજિટલ પુરાવા પોર્ટલ",
        "p1_title": "પોર્ટલ ભાષા પસંદ કરો",
        "p1_sub": "સાયબર ગુનાના દસ્તાવેજીકરણ અને કાનૂની રિપોર્ટ તૈયાર કરવા માટે તમારી પસંદગીની ભાષા પસંદ કરો.",
        "steps": ["01. ભાષા", "02. અરજદાર વિગતો", "03. ડિજિટલ પુરાવા", "04. ફોરેન્સિક રિપોર્ટ", "05. અરજી અને GPS", "06. સબમિશન પ્રક્રિયા"],
        "p2_title": "વિભાગ અ: ફરિયાદી / અરજદારની અંગત વિગતો",
        "p2_sub": "નીચે ચોક્કસ અંગત વિગતો ભરો. આ વિગતો તમારી સત્તાવાર પોલીસ અરજીમાં આપમેળે ભરાઈ જશે.",
        "p3_title": "વિભાગ બ: ડિજિટલ પુરાવા અને શંકાસ્પદ સંદેશ",
        "p3_sub": "સ્ક્રીનશોટ, વીડિયો, ઓડિયો રેકોર્ડિંગ, લિંક અપલોડ કરો અથવા સંદેશ પેસ્ટ કરો.",
        "p4_title": "વિભાગ ક: ફોરેન્સિક જોખમ અને છેતરપિંડી મૂલ્યાંકન અહેવાલ",
        "p4_sub": "છેતરપિંડીની શક્યતા, જોખમની ગંભીરતા અને જરૂરી બેંક દસ્તાવેજોનું મૂલ્યાંકન.",
        "bank_alert": "વૈધાનિક સૂચના: નાણાકીય / બેંકિંગ છેતરપિંડીના સંકેતો મળ્યા છે",
        "bank_hdr": "જરૂરી બેંકિંગ અને વ્યવહાર દસ્તાવેજો",
        "bank_desc": "આ ફરિયાદ બેંકિંગ છેતરપિંડી સંબંધિત હોવાથી કૃપા કરીને નીચેના દસ્તાવેજો જોડો:",
        "bank_up": "બેંક સ્ટેટમેન્ટ / વ્યવહાર રસીદ જોડો:",
        "p5_title": "વિભાગ ડ: તૈયાર પોલીસ અરજી, PDF રિપોર્ટ અને પોલીસ સ્ટેશન લોકેટર",
        "p5_sub": "પહેલા તમારો સત્તાવાર PDF રિપોર્ટ ડાઉનલોડ કરો અને પછી નજીકનું સાયબર પોલીસ સ્ટેશન શોધો.",
        "gps_hdr": "નજીકનું સાયબર પોલીસ સ્ટેશન, સ્થાનિક પોલીસ સ્ટેશન અને સાયબર કાફે (GPS)",
        "gps_desc": "રિપોર્ટ પ્રિન્ટ કરવા અને સબમિટ કરવા માટે નજીકનું કેન્દ્ર શોધો:",
        "p6_title": "વિભાગ ઇ: સત્તાવાર સબમિશન પ્રક્રિયા",
        "p6_sub": "તમારો PDF રિપોર્ટ સબમિટ કરવા માટે નીચેના સત્તાવાર પોર્ટલનો ઉપયોગ કરો."
    },
    "Kannada": {
        "topbar_left": "ಭಾರತ ಸರ್ಕಾರ &nbsp;|&nbsp; ನಾಗರಿಕ ಸೈಬರ್ ವಿಧಿವಿಜ್ಞಾನ ಮತ್ತು ಡಿಜಿಟಲ್ ಸಾಕ್ಷ್ಯ ಪೋರ್ಟಲ್",
        "p1_title": "ಪೋರ್ಟಲ್ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "p1_sub": "ಸೈಬರ್ ಅಪರಾಧ ದಾಖಲಾತಿ ಮತ್ತು ಕಾನೂನು ವರದಿಯನ್ನು ರಚಿಸಲು ನಿಮ್ಮ ಆದ್ಯತೆಯ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
        "steps": ["01. ಭಾಷೆ", "02. ಅರ್ಜಿದಾರರ ವಿವರ", "03. ಡಿಜಿಟಲ್ ಸಾಕ್ಷ್ಯ", "04. ವಿಧಿವಿಜ್ಞಾನ ವರದಿ", "05. ಅರ್ಜಿ ಮತ್ತು GPS", "06. ಸಲ್ಲಿಕೆ ವಿಧಾನ"],
        "p2_title": "ವಿಭಾಗ ಅ: ದೂರುದಾರರ / ಅರ್ಜಿದಾರರ ವೈಯಕ್ತಿಕ ವಿವರಗಳು",
        "p2_sub": "ಕೆಳಗೆ ನಿಖರವಾದ ವೈಯಕ್ತಿಕ ವಿವರಗಳನ್ನು ನಮೂದಿಸಿ. ಈ ವಿವರಗಳು ನಿಮ್ಮ ಪೊಲೀಸ್ ಅರ್ಜಿಯಲ್ಲಿ ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಭರ್ತಿಯಾಗುತ್ತವೆ.",
        "p3_title": "ವಿಭಾಗ ಆ: ಡಿಜಿಟಲ್ ಸಾಕ್ಷ್ಯ ಮತ್ತು ಅನುಮಾನಾಸ್ಪದ ಸಂದೇಶ",
        "p3_sub": "ಸ್ಕ್ರೀನ್‌ಶಾಟ್, ವೀಡಿಯೊ, ಆಡಿಯೊ ರೆಕಾರ್ಡಿಂಗ್, ಲಿಂಕ್ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಅಥವಾ ಸಂದೇಶವನ್ನು ಅಂಟಿಸಿ.",
        "p4_title": "ವಿಭಾಗ ಇ: ವಿಧಿವಿಜ್ಞಾನ ಅಪಾಯ ಮತ್ತು ವಂಚನೆ ಮೌಲ್ಯಮಾಪನ ವರದಿ",
        "p4_sub": "ವಂಚನೆಯ ಸಂಭವನೀಯತೆ, ಅಪಾಯದ ತೀವ್ರತೆ ಮತ್ತು ಅಗತ್ಯ ಬ್ಯಾಂಕ್ ದಾಖಲೆಗಳ ಮೌಲ್ಯಮಾಪನ.",
        "bank_alert": "ಶಾಸನಬದ್ಧ ಸೂಚನೆ: ಹಣಕಾಸು / ಬ್ಯಾಂಕಿಂಗ್ ವಂಚನೆಯ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿವೆ",
        "bank_hdr": "ಅಗತ್ಯವಿರುವ ಬ್ಯಾಂಕಿಂಗ್ ಮತ್ತು ವಹಿವಾಟು ದಾಖಲೆಗಳು",
        "bank_desc": "ಈ ದೂರು ಬ್ಯಾಂಕಿಂಗ್ ವಂಚನೆಗೆ ಸಂಬಂಧಿಸಿರುವುದರಿಂದ ದಯವಿಟ್ಟು ಕೆಳಗಿನ ದಾಖಲೆಗಳನ್ನು ಲಗತ್ತಿಸಿ:",
        "bank_up": "ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್ / ವಹಿವಾಟು ರಸೀದಿ ಲಗತ್ತಿಸಿ:",
        "p5_title": "ವಿಭಾಗ ಈ: ಸಿದ್ಧ ಪೊಲೀಸ್ ಅರ್ಜಿ, PDF ವರದಿ ಮತ್ತು ಪೊಲೀಸ್ ಠಾಣೆ ಲೊಕೇಟರ್",
        "p5_sub": "ಮೊದಲು ನಿಮ್ಮ ಅಧಿಕೃತ PDF ವರದಿಯನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ, ನಂತರ ಹತ್ತಿರದ ಸೈಬರ್ ಪೊಲೀಸ್ ಠಾಣೆಯನ್ನು ಹುಡುಕಿ.",
        "gps_hdr": "ಹತ್ತಿರದ ಸೈಬರ್ ಪೊಲೀಸ್ ಠಾಣೆ, ಸ್ಥಳೀಯ ಠಾಣೆ ಮತ್ತು ಸೈಬರ್ ಕೆಫೆ (GPS)",
        "gps_desc": "ವರದಿಯನ್ನು ಮುದ್ರಿಸಲು ಮತ್ತು ಸಲ್ಲಿಸಲು ಹತ್ತಿರದ ಕೇಂದ್ರವನ್ನು ಹುಡುಕಿ:",
        "p6_title": "ವಿಭಾಗ ಉ: ಅಧಿಕೃತ ಸಲ್ಲಿಕೆ ವಿಧಾನ",
        "p6_sub": "ನಿಮ್ಮ PDF ವರದಿಯನ್ನು ಸಲ್ಲಿಸಲು ಕೆಳಗಿನ ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ಗಳನ್ನು ಬಳಸಿ."
    },
    "Tamil": {
        "topbar_left": "இந்திய அரசு &nbsp;|&nbsp; குடிமக்கள் சைபர் தடயவியல் மற்றும் டிஜிட்டல் ஆதார இணையதளம்",
        "p1_title": "இணையதள மொழியைத் தேர்ந்தெடுக்கவும்",
        "p1_sub": "சைபர் குற்ற ஆவணப்படுத்தல் மற்றும் சட்ட அறிக்கையை உருவாக்க உங்கள் விருப்பமான மொழியைத் தேர்ந்தெடுக்கவும்.",
        "steps": ["01. மொழி", "02. விண்ணப்பதாரர் விவரம்", "03. டிஜிட்டல் ஆதாரம்", "04. தடயவியல் அறிக்கை", "05. விண்ணப்பம் & GPS", "06. சமர்ப்பிப்பு முறை"],
        "p2_title": "பிரிவு அ: புகார்தாரர் / விண்ணப்பதாரரின் தனிப்பட்ட விவரங்கள்",
        "p2_sub": "கீழே சரியான தனிப்பட்ட விவரங்களை உள்ளிடவும். இவை உங்கள் காவல் விண்ணப்பத்தில் தானாகவே நிரப்பப்படும்.",
        "p3_title": "பிரிவு ஆ: டிஜிட்டல் ஆதாரம் மற்றும் சந்தேகத்திற்கிடமான செய்தி",
        "p3_sub": "திரைப்படம், வீடியோ, ஆடியோ பதிவு, இணையதள இணைப்பு பதிவேற்றவும் அல்லது செய்தியை உள்ளிடவும்.",
        "p4_title": "பிரிவு இ: தடயவியல் அபாய மற்றும் மோசடி மதிப்பீட்டு அறிக்கை",
        "p4_sub": "மோசடி சாத்தியக்கூறு, அபாய அளவு மற்றும் தேவையான வங்கி ஆவணங்களின் மதிப்பீடு.",
        "bank_alert": "சட்டப்பூர்வ அறிவிப்பு: நிதி / வங்கி மோசடி அறிகுறிகள் கண்டறியப்பட்டுள்ளன",
        "bank_hdr": "தேவையான வங்கி மற்றும் பரிவர்த்தனை ஆவணங்கள்",
        "bank_desc": "இந்தப் புகார் வங்கி மோசடி தொடர்பானது என்பதால் கீழ்க்கண்ட ஆவணங்களை இணைக்கவும்:",
        "bank_up": "வங்கி அறிக்கை / பரிவர்த்தனை ரசீதை இணைக்கவும்:",
        "p5_title": "பிரிவு ஈ: தயாரான காவல் விண்ணப்பம், PDF அறிக்கை & காவல் நிலைய இருப்பிடம்",
        "p5_sub": "முதலில் உங்கள் அதிகாரப்பூர்வ PDF அறிக்கையைப் பதிவிறக்கவும், பின்னர் அருகிலுள்ள சைபர் காவல் நிலையத்தைக் கண்டறியவும்.",
        "gps_hdr": "அருகிலுள்ள சைபர் காவல் நிலையம், உள்ளூர் காவல் நிலையம் & இணைய மையம் (GPS)",
        "gps_desc": "அறிக்கையை அச்சிடவும் சமர்ப்பிக்கவும் அருகிலுள்ள மையத்தைக் கண்டறியவும்:",
        "p6_title": "பிரிவு உ: அதிகாரப்பூர்வ சமர்ப்பிப்பு நடைமுறை",
        "p6_sub": "உங்கள் PDF அறிக்கையைச் சமர்ப்பிக்க கீழ்க்கண்ட அதிகாரப்பூர்வ இணையதளங்களைப் பயன்படுத்தவும்."
    },
    "Telugu": {
        "topbar_left": "భారత ప్రభుత్వం &nbsp;|&nbsp; పౌర సైబర్ ఫోరెన్సిక్ &amp; డిజిటల్ ఆధారాల పోర్టల్",
        "p1_title": "పోర్టల్ భాషను ఎంచుకోండి",
        "p1_sub": "సైబర్ నేరాల డాక్యుమెంటేషన్ మరియు చట్టపరమైన నివేదికను రూపొందించడానికి మీ ప్రాధాన్య భాషను ఎంచుకోండి.",
        "steps": ["01. భాష", "02. దరఖాస్తుదారు వివరాలు", "03. డిజిటల్ ఆధారాలు", "04. ఫోరెన్సిక్ నివేదిక", "05. దరఖాస్తు & GPS", "06. సమర్పణ విధానం"],
        "p2_title": "విభాగం అ: ఫిర్యాదుదారుని / దరఖాస్తుదారుని వ్యక్తిగత వివరాలు",
        "p2_sub": "దిగువ ఖచ్చితమైన వ్యక్తిగత వివరాలను నమోదు చేయండి. ఈ వివరాలు మీ పోలీసు దరఖాస్తులో స్వయంచాలకంగా నింపబడతాయి.",
        "p3_title": "విభాగం ఆ: డిజిటల్ ఆధారాలు మరియు అనుమానాస్పద సందేశం",
        "p3_sub": "స్క్రీన్‌షాట్, వీడియో, ఆడియో రికార్డింగ్, లింక్ అప్‌లోడ్ చేయండి లేదా సందేశాన్ని పేస్ట్ చేయండి.",
        "p4_title": "విభాగం ఇ: ఫోరెన్సిక్ ప్రమాద మరియు మోసం అంచనా నివేదిక",
        "p4_sub": "మోసం సంభావ్యత, ప్రమాద తీవ్రత మరియు అవసరమైన బ్యాంక్ పత్రాల అంచనా.",
        "bank_alert": "చట్టపరమైన నోటీసు: ఆర్థిక / బ్యాంకింగ్ మోసం సూచనలు గుర్తించబడ్డాయి",
        "bank_hdr": "అవసరమైన బ్యాంకింగ్ మరియు లావాదేవీ పత్రాలు",
        "bank_desc": "ఈ ఫిర్యాదు బ్యాంకింగ్ మోసానికి సంబంధించినది కనుక దయచేసి క్రింది పత్రాలను జతచేయండి:",
        "bank_up": "బ్యాంక్ స్టేట్‌మెంట్ / లావాదేవీ రసీదును జతచేయండి:",
        "p5_title": "విభాగం ఈ: సిద్ధమైన పోలీసు దరఖాస్తు, PDF నివేదిక & పోలీసు స్టేషన్ లొకేటర్",
        "p5_sub": "ముందుగా మీ అధికారిక PDF నివేదికను డౌన్‌లోడ్ చేసుకోండి, ఆపై సమీప సైబర్ పోలీసు స్టేషన్‌ను కనుగొనండి.",
        "gps_hdr": "సమీప సైబర్ పోలీసు స్టేషన్, స్థానిక పోలీసు స్టేషన్ & సైబర్ కేఫ్ (GPS)",
        "gps_desc": "నివేదికను ప్రింట్ చేయడానికి మరియు సమర్పించడానికి సమీప కేంద్రాన్ని కనుగొనండి:",
        "p6_title": "విభాగం ఉ: అధికారిక సమర్పణ విధానం",
        "p6_sub": "మీ PDF నివేదికను సమర్పించడానికి క్రింది అధికారిక పోర్టల్‌లను ఉపయోగించండి."
    }
}

def get_t(key):
    lang = st.session_state.selected_lang
    pack = UI_TEXT.get(lang, UI_TEXT["English"])
    return pack.get(key, UI_TEXT["English"][key])

# ================= 4. SESSION STATE INITIALIZATION =================
if "page" not in st.session_state:
    st.session_state.page = 1
if "selected_lang" not in st.session_state:
    st.session_state.selected_lang = "English"
if "case_id" not in st.session_state:
    st.session_state.case_id = f"IND-CYB-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
if "profile" not in st.session_state:
    st.session_state.profile = {
        "name": "", "gender": "Male", "age": 22, "address": "",
        "mobile": "", "id_masked": "", "city": "", "device": "Android Smartphone / Windows PC"
    }
if "vault" not in st.session_state:
    st.session_state.vault = []
if "pasted_text" not in st.session_state:
    st.session_state.pasted_text = ""
if "incident_location" not in st.session_state:
    st.session_state.incident_location = ""
if "website_url" not in st.session_state:
    st.session_state.website_url = ""
if "extracted_df" not in st.session_state:
    st.session_state.extracted_df = pd.DataFrame()
if "required_docs" not in st.session_state:
    st.session_state.required_docs = []
if "is_bank_fraud" not in st.session_state:
    st.session_state.is_bank_fraud = False

# ================= 5. HELPER FUNCTIONS =================
def get_sha256(data_bytes):
    return hashlib.sha256(data_bytes).hexdigest()

def get_master_hash(vault_items):
    if not vault_items:
        return hashlib.sha256(st.session_state.case_id.encode()).hexdigest()
    combined = "".join(sorted([item["hash"] for item in vault_items]))
    return hashlib.sha256(combined.encode()).hexdigest()

def mask_id_number(raw_id):
    cleaned = "".join([c for c in str(raw_id) if c.isalnum()])
    if not cleaned:
        return "Not Provided"
    if len(cleaned) <= 4:
        return "ID-XXXX"
    return "ID-XXXX-" + cleaned[-4:]

def optimize_image_fast(file_bytes):
    try:
        img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        img.thumbnail((1024, 1024))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=75)
        return buf.getvalue(), "image/jpeg"
    except Exception:
        return file_bytes, "image/png"

def clean_pdf_text(text, unicode_enabled=False):
    if text is None or str(text).strip() == "":
        return "-"
    raw = str(text)
    if not unicode_enabled:
        raw = raw.encode("latin-1", "replace").decode("latin-1")
    words = raw.split(" ")
    wrapped = []
    for w in words:
        while len(w) > 60:
            wrapped.append(w[:60])
            w = w[60:]
        wrapped.append(w)
    return " ".join(wrapped)

def generate_police_application(df, prof, case_id, master_hash, is_fraud, req_docs):
    platforms = ", ".join(df["platform"].astype(str).unique()) if not df.empty else "Digital / Online Platforms"
    accused_series = df[df["sender"].astype(str).str.lower() != "unknown"]["sender"].astype(str).unique() if not df.empty else []
    accused = ", ".join(accused_series) if len(accused_series) > 0 else "Unknown Perpetrator(s)"
    laws = ", ".join(df["applicable_law"].astype(str).unique()) if not df.empty else "Information Technology Act, 2000 & Bharatiya Nyaya Sanhita (BNS), 2023"
    subject_type = "Financial / Banking Cyber Fraud & Phishing" if is_fraud else "Online Harassment, Cyberbullying & Criminal Intimidation"

    name = prof.get("name") or "Complainant"
    gender = prof.get("gender") or "Male"
    age = prof.get("age") or "Adult"
    mobile = prof.get("mobile") or "Not Provided"
    city = prof.get("city") or "Concerned District"
    address = prof.get("address") or city
    id_ref = prof.get("id_masked") or "Not Provided"

    fraud_para = ""
    if is_fraud:
        docs_str = ", ".join(req_docs) if req_docs else "Bank Account Statement, Transaction UTR Receipt & SMS Alerts"
        fraud_para = f"\n3. Financial / Bank Fraud Details:\nThis incident involves suspected financial/banking deception. Supporting banking records ({docs_str}) are being enclosed/prepared for immediate account freeze action via National Cyber Helpline 1930.\n"

    return f"""To,
The Station House Officer (SHO) / Nodal Cyber Officer,
Cyber Crime Police Station, {city}

Docket / Case Reference ID: {case_id}
Master Evidence SHA-256 Hash: {master_hash[:32]}...
Date: {datetime.now().strftime('%d-%m-%Y')}
Subject: Formal Complaint regarding {subject_type} on {platforms}

Respected Sir/Madam,

I, {name} ({gender}, Age: {age} yrs), ID Reference: {id_ref}, residing at {address}, am submitting this formal complaint regarding {subject_type} directed at me.

1. Accused / Fraudster Identifiers:
The suspicious/abusive communications originated from: {accused} via {platforms}.

2. Incident Summary:
A total of {max(len(df), 1)} digital evidence record(s) (including screenshots, media recordings, URLs, and/or text transcripts) have been preserved chronologically.
{fraud_para}
4. Preliminary Applicable Laws (Indian IT Act & BNS):
Based on forensic classification, the acts attract provisions under: {laws}.

5. Digital Integrity & Chain of Custody:
All original files remain untouched on my device ({prof.get('device', 'Personal Device')}). Their SHA-256 cryptographic fingerprints and Section 63(4) BSA Electronic Evidence Certificate are enclosed in Dossier {case_id}.

I request you to kindly register my complaint, initiate technical investigation, and take strict legal action against the perpetrators.

Yours faithfully,

{name}
Gender / Age: {gender} / {age} yrs
Contact Number: {mobile}
Address: {address}"""

def generate_sec63_cert(prof, vault_items, case_id):
    name = prof.get("name") or "Complainant"
    address = prof.get("address") or "Not Provided"
    mobile = prof.get("mobile") or "Not Provided"
    device = prof.get("device") or "Personal Smartphone / Computer"
    files_desc = "\n".join([f"   - {f['name']} ({f['type']}) | SHA-256: {f['hash']}" for f in vault_items]) or "   - [Digital Text / URL Exhibits Logged in Dossier]"

    return f"""CERTIFICATE UNDER SECTION 63(4) OF BHARATIYA SAKSHYA ADHINIYAM, 2023
(Corresponding to erstwhile Section 65B of the Indian Evidence Act, 1872)

Docket / Case Reference ID: {case_id}
Date: {datetime.now().strftime('%d-%m-%Y')}

I, {name}, Mobile: {mobile}, residing at {address}, do hereby solemnly affirm and certify as follows:

1. That the electronic records annexed in Evidence Dossier {case_id} were produced/captured using my personal electronic device ({device}) which was regularly used by me in the ordinary course of activities.
2. That during the relevant period, the said device was operating properly and there was no malfunction affecting the accuracy of the electronic records.
3. That the digital outputs reproduced in this dossier are true, unaltered copies verified via SHA-256 cryptographic hashing:
{files_desc}

Signature of Complainant: ______________________
Full Name: {name} | Contact: {mobile}"""

# ================= 6. PARALLEL FAST MULTI-VIDEO & EVIDENCE ANALYZER =================
def _build_fast_video_part(client, item):
    video_bytes = item["bytes"]
    mime = item["mime"]
    use_meta = hasattr(types, "VideoMetadata")

    if len(video_bytes) > 8 * 1024 * 1024:
        uploaded = client.files.upload(
            file=io.BytesIO(video_bytes),
            config={"mime_type": mime}
        )
        while getattr(uploaded.state, "name", "") == "PROCESSING":
            time.sleep(1)
            uploaded = client.files.get(name=uploaded.name)
        if use_meta:
            part = types.Part(
                file_data=types.FileData(file_uri=uploaded.uri, mime_type=mime),
                video_metadata=types.VideoMetadata(fps=0.5)
            )
        else:
            part = types.Part.from_uri(file_uri=uploaded.uri, mime_type=mime)
        return part, uploaded.name

    if use_meta:
        part = types.Part(
            inline_data=types.Blob(data=video_bytes, mime_type=mime),
            video_metadata=types.VideoMetadata(fps=0.5)
        )
    else:
        part = types.Part.from_bytes(data=video_bytes, mime_type=mime)
    return part, None


def _analyze_single_task(task, api_key, target_lang, location_text):
    kind, payload = task
    client = genai.Client(api_key=api_key)

    response_schema = types.Schema(
        type=types.Type.OBJECT,
        properties={
            "is_financial_or_bank_fraud": types.Schema(type=types.Type.BOOLEAN),
            "required_supporting_documents": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING)
            ),
            "records": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "sender": types.Schema(type=types.Type.STRING),
                        "evidence_type": types.Schema(type=types.Type.STRING),
                        "platform": types.Schema(type=types.Type.STRING),
                        "incident_type": types.Schema(type=types.Type.STRING),
                        "fraud_probability": types.Schema(type=types.Type.INTEGER),
                        "harassment_severity": types.Schema(type=types.Type.INTEGER),
                        "message": types.Schema(type=types.Type.STRING),
                        "english_translation": types.Schema(type=types.Type.STRING),
                        "local_explanation": types.Schema(type=types.Type.STRING),
                        "date": types.Schema(type=types.Type.STRING),
                        "time": types.Schema(type=types.Type.STRING),
                        "applicable_law": types.Schema(type=types.Type.STRING)
                    },
                    required=["sender", "evidence_type", "platform", "incident_type", "fraud_probability", "harassment_severity", "message", "english_translation", "local_explanation", "date", "time", "applicable_law"]
                )
            )
        },
        required=["is_financial_or_bank_fraud", "required_supporting_documents", "records"]
    )

    if target_lang == "English":
        lang_rule = (
            "CRITICAL: Output EVERY field 100% in formal English. "
            "Do NOT use any Hindi, Devanagari, or Hinglish words."
        )
    else:
        lang_rule = (
            f"CRITICAL: Write 'local_explanation' and 'required_supporting_documents' 100% in pure {target_lang} script. "
            "Keep 'english_translation' and 'applicable_law' in formal English."
        )

    base_prompt = (
        f"You are an Indian Cyber Forensics & Anti-Fraud AI Expert. {lang_rule} "
        "Classify Financial/Bank Fraud vs Cyberbullying/Harassment/Threat vs Safe. "
        f"Location context: {location_text or 'Not specified'}. Use 'unknown' if date/time is missing."
    )

    uploaded_remote_name = None
    last_err = "Unknown error"
    try:
        if kind == "file":
            src_name = payload["name"]
            if payload["type"] == "Photo / Screenshot":
                opt_b, opt_m = optimize_image_fast(payload["bytes"])
                contents = [base_prompt, types.Part.from_bytes(data=opt_b, mime_type=opt_m)]
            elif payload["type"] == "Video Evidence":
                vid_part, uploaded_remote_name = _build_fast_video_part(client, payload)
                contents = [f"{base_prompt}\nAnalyze visual frames, on-screen text, and speech in this video.", vid_part]
            else:
                contents = [f"{base_prompt}\nTranscribe and analyze this audio recording.", types.Part.from_bytes(data=payload["bytes"], mime_type=payload["mime"])]
        elif kind == "text":
            src_name = "Pasted_Message_Text"
            contents = [f"{base_prompt}\nAnalyze this SMS/message:\n{payload}"]
        else:
            src_name = "Submitted_Website_URL"
            contents = [f"{base_prompt}\nAnalyze these URLs:\n{payload}"]

        cfg_kwargs = {
            "response_mime_type": "application/json",
            "response_schema": response_schema,
            "temperature": 0.1
        }
        if hasattr(types, "MediaResolution"):
            cfg_kwargs["media_resolution"] = types.MediaResolution.MEDIA_RESOLUTION_LOW

        for model_name in [PRIMARY_MODEL, FALLBACK_MODEL]:
            try:
                res = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(**cfg_kwargs)
                )
                parsed = json.loads(res.text)
                recs = parsed.get("records", [])
                for r in recs:
                    r["source_file"] = src_name
                return recs, bool(parsed.get("is_financial_or_bank_fraud", False)), parsed.get("required_supporting_documents", []), None
            except Exception as e:
                last_err = str(e)
        return [], False, [], f"{src_name}: {last_err}"
    finally:
        if uploaded_remote_name:
            try:
                client.files.delete(name=uploaded_remote_name)
            except Exception:
                pass


def run_comprehensive_ai_analysis(vault_items, pasted_text, url_text, location_text, target_lang):
    if "GEMINI_API_KEY" not in st.secrets or not st.secrets["GEMINI_API_KEY"]:
        st.error("Configuration Error: GEMINI_API_KEY is missing in `.streamlit/secrets.toml`.")
        return [], False, []

    api_key = st.secrets["GEMINI_API_KEY"]
    tasks = [("file", item) for item in vault_items]
    if pasted_text.strip():
        tasks.append(("text", pasted_text.strip()))
    if url_text.strip():
        tasks.append(("url", url_text.strip()))

    if not tasks:
        return [], False, []

    all_rows = []
    detected_bank_fraud = False
    needed_documents = set()
    progress_bar = st.progress(0, text=f"Processing {len(tasks)} exhibit(s) in parallel...")

    completed = 0
    with ThreadPoolExecutor(max_workers=min(4, len(tasks))) as executor:
        futures = [executor.submit(_analyze_single_task, t, api_key, target_lang, location_text) for t in tasks]
        for fut in as_completed(futures):
            recs, is_fraud, docs, err = fut.result()
            if err:
                st.warning(f"Notice: {err}")
            if is_fraud:
                detected_bank_fraud = True
            for d in docs:
                needed_documents.add(d)
            all_rows.extend(recs)
            completed += 1
            progress_bar.progress(completed / len(tasks), text=f"Completed {completed} of {len(tasks)} exhibit(s)...")

    progress_bar.empty()
    return all_rows, detected_bank_fraud, list(needed_documents)

# ================= 7. QR-VERIFIED PDF DOSSIER BUILDER =================
def build_pdf_dossier(df, vault_items, prof, app_text, cert_text, case_id, master_hash):
    pdf = FPDF()
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    page_w = pdf.epw

    font_family = "Helvetica"
    unicode_ok = False
    if os.path.exists("NotoSansDevanagari-Regular.ttf"):
        try:
            pdf.add_font("NotoHindi", "", "NotoSansDevanagari-Regular.ttf")
            pdf.add_font("NotoHindi", "B", "NotoSansDevanagari-Regular.ttf")
            pdf.add_font("NotoHindi", "I", "NotoSansDevanagari-Regular.ttf")
            pdf.set_text_shaping(True)
            font_family = "NotoHindi"
            unicode_ok = True
        except Exception:
            font_family = "Helvetica"

    try:
        qr_img = qrcode.make(f"KAVACH-VERIFIED|DOCKET:{case_id}|HASH:{master_hash[:24]}")
        qr_buf = io.BytesIO()
        qr_img.save(qr_buf, format="PNG")
        qr_buf.seek(0)
        pdf.image(qr_buf, x=170, y=14, w=25)
    except Exception:
        pass

    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "B", 14)
    pdf.multi_cell(148, 8, clean_pdf_text("CYBER FORENSIC & DIGITAL EVIDENCE DOSSIER", unicode_ok))
    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "", 9)
    pdf.multi_cell(148, 5, clean_pdf_text(f"Docket ID: {case_id} | Applicant: {prof.get('name')} ({prof.get('gender')}, {prof.get('age')} yrs)", unicode_ok))
    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "", 9)
    pdf.multi_cell(148, 5, clean_pdf_text(f"Contact: {prof.get('mobile')} | ID Ref: {prof.get('id_masked')}", unicode_ok))
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Courier", "", 7)
    pdf.multi_cell(148, 4, clean_pdf_text(f"Master SHA-256: {master_hash}", False))
    pdf.ln(6)

    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "B", 11)
    pdf.multi_cell(page_w, 7, "1. Chronological Forensic Evidence & Evaluation Log")
    pdf.ln(2)

    if df.empty:
        pdf.set_x(pdf.l_margin)
        pdf.set_font(font_family, "", 9)
        pdf.multi_cell(page_w, 5, clean_pdf_text("Evidence summary compiled directly from applicant submission.", unicode_ok))
    else:
        for _, row in df.iterrows():
            pdf.set_x(pdf.l_margin)
            pdf.set_font(font_family, "B", 9)
            hdr = f"[{row.get('date', 'unknown')} {row.get('time', 'unknown')}] {row.get('platform', '-')} | {row.get('incident_type', '-')} | Fraud: {row.get('fraud_probability', 0)}% | Severity: {row.get('harassment_severity', 0)}/10"
            pdf.multi_cell(page_w, 5, clean_pdf_text(hdr, unicode_ok))

            pdf.set_x(pdf.l_margin)
            pdf.set_font(font_family, "", 9)
            pdf.multi_cell(page_w, 5, clean_pdf_text(f"Content: \"{row.get('message', '-')}\"", unicode_ok))

            pdf.set_x(pdf.l_margin)
            pdf.set_font(font_family, "I", 8)
            pdf.multi_cell(page_w, 5, clean_pdf_text(f"English Legal Transcript: \"{row.get('english_translation', '-')}\" | Law: {row.get('applicable_law', '-')}", unicode_ok))
            pdf.ln(3)

    pdf.add_page()
    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "B", 11)
    pdf.multi_cell(page_w, 7, "2. Formal Police / Cyber Cell Complaint Application")
    pdf.ln(2)
    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "", 9)
    pdf.multi_cell(page_w, 5, clean_pdf_text(app_text, unicode_ok))

    pdf.add_page()
    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "B", 11)
    pdf.multi_cell(page_w, 7, "3. Section 63(4) BSA Electronic Evidence Certificate")
    pdf.ln(2)
    pdf.set_x(pdf.l_margin)
    pdf.set_font(font_family, "", 9)
    pdf.multi_cell(page_w, 5, clean_pdf_text(cert_text, unicode_ok))

    if vault_items:
        pdf.add_page()
        pdf.set_x(pdf.l_margin)
        pdf.set_font(font_family, "B", 11)
        pdf.multi_cell(page_w, 7, "4. Digital Exhibits & SHA-256 Fingerprints")
        pdf.ln(3)
        for idx, item in enumerate(vault_items):
            if pdf.get_y() > 210:
                pdf.add_page()
            pdf.set_x(pdf.l_margin)
            pdf.set_font(font_family, "B", 9)
            pdf.multi_cell(page_w, 5, clean_pdf_text(f"Exhibit #{idx+1}: {item['name']} [{item['type']}]", unicode_ok))
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Courier", "", 8)
            pdf.multi_cell(page_w, 5, clean_pdf_text(f"SHA-256: {item['hash']}", False))
            pdf.ln(2)
            if item["type"] in ["Photo / Screenshot", "Bank Supporting Document"]:
                try:
                    img = Image.open(io.BytesIO(item["bytes"])).convert("RGB")
                    buf = io.BytesIO()
                    img.save(buf, format="JPEG", quality=75)
                    buf.seek(0)
                    pdf.set_x(pdf.l_margin)
                    pdf.image(buf, w=62)
                    pdf.ln(5)
                except Exception:
                    pass

    return bytes(pdf.output())

# ================= 8. OFFICIAL GOVT PORTAL MASTHEAD & UTILITY BAR =================
st.markdown(f"""
<div class="gov-topbar">
    <div>{get_t("topbar_left")}</div>
    <div>
        Language: <b>{st.session_state.selected_lang}</b> &nbsp;|&nbsp;
        <span class="helpline-pill">NATIONAL CYBER HELPLINE: 1930</span> &nbsp;|&nbsp;
        <span>POLICE EMERGENCY: <b>112</b></span>
    </div>
</div>

<div class="gov-masthead">
    <div class="gov-brand">
        <svg width="46" height="46" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M32 4L8 14V30C8 45.5 18.2 58.6 32 62C45.8 58.6 56 45.5 56 30V14L32 4Z" fill="#0B3B60" stroke="#D97706" stroke-width="2.5"/>
            <circle cx="32" cy="31" r="11" stroke="#FFFFFF" stroke-width="2"/>
            <circle cx="32" cy="31" r="3" fill="#FF9933"/>
            <line x1="32" y1="20" x2="32" y2="42" stroke="#FFFFFF" stroke-width="1.2"/>
            <line x1="21" y1="31" x2="43" y2="31" stroke="#FFFFFF" stroke-width="1.2"/>
            <line x1="24.2" y1="23.2" x2="39.8" y2="38.8" stroke="#FFFFFF" stroke-width="1.2"/>
            <line x1="39.8" y1="23.2" x2="24.2" y2="38.8" stroke="#FFFFFF" stroke-width="1.2"/>
        </svg>
        <div>
            <div class="gov-title-main">KAVACH — CITIZEN CYBER FORENSICS &amp; FRAUD REPORTING PORTAL</div>
            <div class="gov-title-sub">Digital Evidence Preservation (BSA Sec 63(4)), Fraud Assessment &amp; Automated Police Dossier System</div>
        </div>
    </div>
    <div class="gov-docket-box">
        <div><b>DOCKET REFERENCE NO.</b></div>
        <div style="font-family:monospace; font-size:13.5px; color:#0B3B60; font-weight:700;">{st.session_state.case_id}</div>
        <div style="color:#15803D; font-weight:600; font-size:11px;">● SESSION ENCRYPTED (ZERO-STORAGE)</div>
    </div>
</div>

<div class="gov-advisory">
    PUBLIC ADVISORY: Report unauthorized financial transactions immediately on National Helpline 1930 within the Golden Hour. Preserve all original screenshots, SMS headers, URLs, and call recordings unaltered.
</div>
""", unsafe_allow_html=True)

# ================= 9. OFFICIAL 6-STEP BREADCRUMB BAR =================
if st.session_state.page > 1:
    step_labels = get_t("steps")
    steps_html = '<div class="gov-steps-wrap">'
    for i, lbl in enumerate(step_labels, start=1):
        if st.session_state.page == i:
            css_cls = "gov-step gov-step-active"
        elif st.session_state.page > i:
            css_cls = "gov-step gov-step-done"
        else:
            css_cls = "gov-step"
        steps_html += f'<div class="{css_cls}">{lbl}</div>'
    steps_html += "</div>"
    st.markdown(steps_html, unsafe_allow_html=True)

# ==============================================================================
# PAGE 1: OFFICIAL LANGUAGE GATEWAY
# ==============================================================================
if st.session_state.page == 1:
    st.markdown(f'<div class="gov-sec-hdr">{get_t("p1_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gov-sec-sub">{get_t("p1_sub")}</div>', unsafe_allow_html=True)

    lang_keys = list(LANGUAGES.keys())
    for row_start in range(0, len(lang_keys), 4):
        cols = st.columns(4)
        for idx, l_key in enumerate(lang_keys[row_start:row_start + 4]):
            info = LANGUAGES[l_key]
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"<div style='text-align:center; font-size:22px; font-weight:700; color:#0B3B60; padding-top:6px;'>{info['native']}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div style='text-align:center; color:#475569; font-size:12.5px; margin-bottom:10px;'>{info['sub']}</div>", unsafe_allow_html=True)
                    if st.button(f"Proceed ({l_key})", key=f"btn_{l_key}", use_container_width=True, type="primary" if l_key in ["English", "Hindi"] else "secondary"):
                        st.session_state.selected_lang = l_key
                        st.session_state.page = 2
                        st.rerun()

# ==============================================================================
# PAGE 2: COMPLAINANT PERSONAL DETAILS FORM
# ==============================================================================
elif st.session_state.page == 2:
    st.markdown(f'<div class="gov-sec-hdr">{get_t("p2_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gov-sec-sub">{get_t("p2_sub")}</div>', unsafe_allow_html=True)

    prof = st.session_state.profile
    with st.container(border=True):
        c1, c2, c3 = st.columns([1.5, 1, 0.8])
        with c1:
            name_in = st.text_input("Full Name of Applicant *", value=prof["name"], placeholder="Enter full legal name")
        with c2:
            g_list = ["Male", "Female", "Other"]
            gender_in = st.selectbox("Gender *", g_list, index=g_list.index(prof["gender"]))
        with c3:
            age_in = st.number_input("Age (Years) *", min_value=10, max_value=100, value=int(prof["age"]))

        c4, c5, c6 = st.columns([1.2, 1.2, 1.2])
        with c4:
            mobile_in = st.text_input("Primary Contact Number *", value=prof["mobile"], placeholder="+91 9876543210")
        with c5:
            id_in = st.text_input("Govt. Photo ID Reference (Voter ID / PAN / DL - Optional)", value="", placeholder="Last 4 characters retained for privacy")
        with c6:
            city_in = st.text_input("District / City *", value=prof["city"], placeholder="e.g. Jaipur, Rajasthan")

        c7, c8 = st.columns([2, 1])
        with c7:
            addr_in = st.text_input("Complete Residential Address *", value=prof["address"], placeholder="House/Flat No., Street, Locality, District, PIN Code")
        with c8:
            dev_in = st.text_input("Primary Device Used", value=prof["device"], placeholder="Android Smartphone / Windows PC")

    nav1, _, nav2 = st.columns([1, 2, 1])
    with nav1:
        if st.button("Previous: Language Selection", use_container_width=True):
            st.session_state.page = 1
            st.rerun()
    with nav2:
        if st.button("Save & Proceed to Evidence Submission", type="primary", use_container_width=True):
            if not name_in.strip() or not mobile_in.strip() or not addr_in.strip():
                st.warning("Mandatory fields missing: Please enter Full Name, Contact Number, and Residential Address.")
            else:
                masked_val = mask_id_number(id_in) if id_in.strip() else (prof["id_masked"] or "Not Provided")
                st.session_state.profile = {
                    "name": name_in.strip(), "gender": gender_in, "age": age_in,
                    "address": addr_in.strip(), "mobile": mobile_in.strip(),
                    "id_masked": masked_val, "city": city_in.strip() or "Jaipur",
                    "device": dev_in.strip() or "Personal Smartphone"
                }
                st.session_state.page = 3
                st.rerun()

# ==============================================================================
# PAGE 3: MULTI-MODAL EVIDENCE & FRAUD MESSAGE INPUT
# ==============================================================================
elif st.session_state.page == 3:
    st.markdown(f'<div class="gov-sec-hdr">{get_t("p3_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gov-sec-sub">{get_t("p3_sub")}</div>', unsafe_allow_html=True)

    with st.container(border=True):
        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.markdown("**1. Photographic / Screenshot Exhibits**")
            photos = st.file_uploader("Upload PNG / JPG / JPEG files", type=["png", "jpg", "jpeg"], accept_multiple_files=True, key="p3_img")
        with col_m2:
            st.markdown("**2. Screen / Video Recording Exhibits**")
            videos = st.file_uploader("Upload MP4 / MOV / WEBM files", type=["mp4", "mov", "webm"], accept_multiple_files=True, key="p3_vid")
        with col_m3:
            st.markdown("**3. Voice Call / Audio Exhibits**")
            audios = st.file_uploader("Upload MP3 / WAV / M4A files", type=["mp3", "wav", "ogg", "m4a"], accept_multiple_files=True, key="p3_aud")

        st.divider()
        col_t1, col_t2 = st.columns([1.6, 1])
        with col_t1:
            st.markdown("**4. Suspicious SMS / Banking Fraud Message / Chat Transcript**")
            pasted_msg = st.text_area(
                "Paste exact message content received from suspect:",
                value=st.session_state.pasted_text,
                placeholder="Example: Dear Customer, your bank account will be suspended today. Update PAN KYC at http://bit.ly/kyc-verify...",
                height=130
            )
        with col_t2:
            st.markdown("**5. Suspect URL & Incident Location**")
            url_in = st.text_input("Suspicious Website / Phishing / Profile URL:", value=st.session_state.website_url, placeholder="https://suspicious-domain.in")
            loc_in = st.text_input("Incident Location / Jurisdiction (Optional):", value=st.session_state.incident_location, placeholder="e.g. Jaipur, Rajasthan / Online")

    vault_list = []
    mime_map = {"mp3": "audio/mp3", "wav": "audio/wav", "ogg": "audio/ogg", "m4a": "audio/mp4", "mp4": "video/mp4", "mov": "video/quicktime", "webm": "video/webm"}
    for f in (photos or []):
        b = f.getvalue()
        vault_list.append({"name": f.name, "type": "Photo / Screenshot", "hash": get_sha256(b), "bytes": b, "mime": f.type})
    for f in (videos or []):
        b = f.getvalue()
        ext = f.name.split(".")[-1].lower()
        vault_list.append({"name": f.name, "type": "Video Evidence", "hash": get_sha256(b), "bytes": b, "mime": mime_map.get(ext, "video/mp4")})
    for f in (audios or []):
        b = f.getvalue()
        ext = f.name.split(".")[-1].lower()
        vault_list.append({"name": f.name, "type": "Audio / Call Recording", "hash": get_sha256(b), "bytes": b, "mime": mime_map.get(ext, "audio/mp3")})

    if not vault_list and st.session_state.vault:
        vault_list = st.session_state.vault

    if vault_list:
        st.success(f"[CRYPTOGRAPHIC INTEGRITY LOCKED] {len(vault_list)} digital exhibit(s) hashed via SHA-256.")

    st.divider()
    nav1, _, nav2 = st.columns([1, 1.5, 1.5])
    with nav1:
        if st.button("Previous: Applicant Details", use_container_width=True):
            st.session_state.page = 2
            st.rerun()
    with nav2:
        if st.button("Execute Forensic Evaluation & Proceed", type="primary", use_container_width=True):
            if not vault_list and not pasted_msg.strip() and not url_in.strip():
                st.warning("No evidence provided: Please upload a file, paste a message, or enter a URL before proceeding.")
            else:
                st.session_state.vault = vault_list
                st.session_state.pasted_text = pasted_msg
                st.session_state.website_url = url_in
                st.session_state.incident_location = loc_in
                rows, is_fraud, req_docs = run_comprehensive_ai_analysis(
                    vault_list, pasted_msg, url_in, loc_in, st.session_state.selected_lang
                )
                if rows:
                    st.session_state.extracted_df = pd.DataFrame(rows)
                    st.session_state.is_bank_fraud = is_fraud
                    st.session_state.required_docs = req_docs
                    st.session_state.page = 4
                    st.rerun()

# ==============================================================================
# PAGE 4: FORENSIC ANALYTICS & BANKING DOCUMENT CHECKLIST
# ==============================================================================
elif st.session_state.page == 4:
    st.markdown(f'<div class="gov-sec-hdr">{get_t("p4_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gov-sec-sub">{get_t("p4_sub")}</div>', unsafe_allow_html=True)

    df = st.session_state.extracted_df.copy()
    if df.empty:
        st.info("No forensic records found. Please return to Section B to submit evidence.")
    else:
        df["fraud_probability"] = pd.to_numeric(df["fraud_probability"], errors="coerce").fillna(0).astype(int)
        df["harassment_severity"] = pd.to_numeric(df["harassment_severity"], errors="coerce").fillna(0).astype(int)
        df["platform"] = df["platform"].fillna("Unknown").astype(str)
        df["incident_type"] = df["incident_type"].fillna("Cyber Incident").astype(str)

        avg_fraud = int(df["fraud_probability"].mean())
        max_sev = int(df["harassment_severity"].max())
        m1, m2, m3, m4 = st.columns([1, 1, 0.9, 1.4])
        m1.metric("Fraud Probability Index", f"{avg_fraud}%")
        m2.metric("Threat Severity Score", f"{max_sev} / 10")
        m3.metric("Total Exhibits Logged", len(df))
        m4.metric("Primary Offence Category", df["incident_type"].iloc[0])

        if st.session_state.is_bank_fraud or avg_fraud >= 50:
            st.error(f"**{get_t('bank_alert')}**")
            with st.container(border=True):
                st.markdown(f"#### {get_t('bank_hdr')}")
                st.write(get_t("bank_desc"))
                default_docs = [
                    "Bank Account Statement (PDF or Official Screenshot)",
                    "UTR / Transaction Reference Number Receipt",
                    "Fraudulent SMS / Call Log Screenshot"
                ]
                for doc_req in (st.session_state.required_docs or default_docs):
                    st.markdown(f"- **[REQUIRED]** {doc_req}")

                extra_bank_docs = st.file_uploader(
                    get_t("bank_up"),
                    type=["png", "jpg", "jpeg", "pdf"],
                    accept_multiple_files=True,
                    key="bank_docs_up"
                )
                if extra_bank_docs:
                    existing_names = {x["name"] for x in st.session_state.vault}
                    for bf in extra_bank_docs:
                        if bf.name not in existing_names:
                            b_bytes = bf.getvalue()
                            st.session_state.vault.append({
                                "name": bf.name, "type": "Bank Supporting Document",
                                "hash": get_sha256(b_bytes), "bytes": b_bytes, "mime": bf.type
                            })
                    st.success(f"[ATTACHED] {len(extra_bank_docs)} supporting financial document(s) hashed and appended to dossier.")

        # HIGH-CONTRAST NON-OVERLAPPING CHARTS
        g1, g2 = st.columns(2)
        with g1:
            with st.container(border=True):
                st.markdown("**Figure 1: Fraud Probability (%) by Source Platform**")
                fig_bar = px.bar(
                    df,
                    x="platform",
                    y="fraud_probability",
                    color="incident_type",
                    text="fraud_probability",
                    labels={
                        "platform": "Source Platform",
                        "fraud_probability": "Fraud Probability (%)",
                        "incident_type": "Offence Type"
                    },
                    color_discrete_sequence=["#B91C1C", "#0B3B60", "#D97706", "#15803D"]
                )
                fig_bar.update_traces(
                    textposition="outside",
                    cliponaxis=False,
                    textfont=dict(color="#0F172A", size=13, family="Arial")
                )
                fig_bar.update_layout(
                    height=350,
                    autosize=False,
                    margin=dict(l=65, r=25, t=45, b=65),
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font=dict(color="#0F172A", size=12, family="Arial"),
                    xaxis=dict(
                        title=dict(text="Source Platform", font=dict(color="#0F172A", size=13), standoff=14),
                        tickfont=dict(color="#0F172A", size=12),
                        automargin=True,
                        linecolor="#475569",
                        showgrid=False
                    ),
                    yaxis=dict(
                        title=dict(text="Fraud Probability (%)", font=dict(color="#0F172A", size=13), standoff=14),
                        tickfont=dict(color="#0F172A", size=12),
                        automargin=True,
                        linecolor="#475569",
                        gridcolor="#CBD5E1",
                        range=[0, 120]
                    ),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.04,
                        xanchor="left",
                        x=0,
                        title=dict(text="Offence Type: ", font=dict(color="#0F172A", size=12)),
                        font=dict(color="#0F172A", size=12),
                        itemclick=False,
                        itemdoubleclick=False
                    ),
                    clickmode="none"
                )
                st.plotly_chart(fig_bar, use_container_width=True, theme=None, key="kavach_bar_chart", config={"displayModeBar": False})

        with g2:
            with st.container(border=True):
                st.markdown("**Figure 2: Offence Classification Distribution**")
                fig_pie = px.pie(
                    df,
                    names="incident_type",
                    hole=0.45,
                    labels={"incident_type": "Offence Type"},
                    color_discrete_sequence=["#B91C1C", "#0B3B60", "#D97706", "#15803D"]
                )
                fig_pie.update_traces(
                    textfont=dict(color="#FFFFFF", size=13, family="Arial")
                )
                fig_pie.update_layout(
                    height=350,
                    autosize=False,
                    margin=dict(l=20, r=20, t=45, b=20),
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font=dict(color="#0F172A", size=12, family="Arial"),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.04,
                        xanchor="left",
                        x=0,
                        title=dict(text="Offence Type: ", font=dict(color="#0F172A", size=12)),
                        font=dict(color="#0F172A", size=12),
                        itemclick=False,
                        itemdoubleclick=False
                    ),
                    clickmode="none"
                )
                st.plotly_chart(fig_pie, use_container_width=True, theme=None, key="kavach_pie_chart", config={"displayModeBar": False})

        st.markdown(f'<div class="gov-sec-hdr">FORENSIC ASSESSMENT ({st.session_state.selected_lang.upper()}) & CHRONOLOGICAL LOG</div>', unsafe_allow_html=True)
        for _, row in df.iterrows():
            with st.container(border=True):
                st.markdown(f"**[{row['incident_type'].upper()}]** | Fraud Risk: **{row['fraud_probability']}%** | Severity: **{row['harassment_severity']}/10** | Platform: `{row['platform']}` | Timestamp: `{row.get('date', 'unknown')} {row.get('time', 'unknown')}`")
                st.write(f"**Recorded Content:** \"{row.get('message', '-')}\"")
                st.info(f"**Assessment ({st.session_state.selected_lang}):** {row.get('local_explanation', '-')}")
                st.caption(f"**Applicable Statutory Provisions:** {row.get('applicable_law', '-')} | **Source Exhibit:** `{row.get('source_file', '-')}`")

        st.markdown("**Verification & Correction Register (Double-click any cell to amend record)**")
        edited_df = st.data_editor(df, num_rows="dynamic", use_container_width=True, key="forensic_data_editor")
        st.session_state.extracted_df = edited_df

    st.divider()
    nav1, _, nav2 = st.columns([1, 1.5, 1.5])
    with nav1:
        if st.button("Previous: Evidence Submission", use_container_width=True):
            st.session_state.page = 3
            st.rerun()
    with nav2:
        if st.button("Generate Official Police Application & PDF Dossier", type="primary", use_container_width=True):
            st.session_state.page = 5
            st.rerun()

# ==============================================================================
# PAGE 5: READY POLICE APPLICATION, PDF DOSSIER & GPS POLICE STATION LOCATOR
# ==============================================================================
elif st.session_state.page == 5:
    st.markdown(f'<div class="gov-sec-hdr">{get_t("p5_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gov-sec-sub">{get_t("p5_sub")}</div>', unsafe_allow_html=True)

    prof = st.session_state.profile
    df = st.session_state.extracted_df
    master_hash = get_master_hash(st.session_state.vault)

    st.success("[DOCUMENTATION READY] Your formal Police Complaint Application and Section 63(4) BSA Electronic Evidence Certificate have been compiled.")

    auto_app = generate_police_application(
        df, prof, st.session_state.case_id, master_hash, st.session_state.is_bank_fraud, st.session_state.required_docs
    )
    auto_cert = generate_sec63_cert(prof, st.session_state.vault, st.session_state.case_id)

    col_doc1, col_doc2 = st.columns(2)
    with col_doc1:
        with st.container(border=True):
            st.markdown("**Document 1: Formal Police / Cyber Cell Complaint Application**")
            final_app = st.text_area("Official Application Text (Pre-filled from applicant particulars):", value=auto_app, height=340)
    with col_doc2:
        with st.container(border=True):
            st.markdown("**Document 2: Section 63(4) BSA Electronic Evidence Certificate**")
            final_cert = st.text_area("Statutory Electronic Evidence Certificate:", value=auto_cert, height=340)

    pdf_data = build_pdf_dossier(df, st.session_state.vault, prof, final_app, final_cert, st.session_state.case_id, master_hash)
    st.download_button(
        label="DOWNLOAD OFFICIAL QR-VERIFIED POLICE DOSSIER & APPLICATION (PDF)",
        data=pdf_data,
        file_name=f"{st.session_state.case_id}_Official_Cyber_Dossier.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True
    )

    st.write("")
    st.markdown(f'<div class="gov-sec-hdr">{get_t("gps_hdr")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gov-sec-sub">{get_t("gps_desc")}</div>', unsafe_allow_html=True)

    components.html("""
    <div style="background:#FFFFFF; border:1px solid #CBD5E1; border-left:5px solid #0B3B60; border-radius:4px; padding:14px; color:#0F172A; font-family:'Segoe UI', sans-serif; box-sizing:border-box;">
        <button onclick="findNearby()" style="background:#0B3B60; color:#FFFFFF; border:none; padding:10px 16px; border-radius:4px; font-weight:600; cursor:pointer; font-size:13px; width:100%; max-width:440px;">
            Detect Current GPS Coordinates &amp; Locate Nearest Police Stations
        </button>
        <p id="gps-status" style="margin-top:10px; font-size:12.5px; color:#475569; line-height:1.4;">Click the button above to authorize browser GPS and generate direct map directions to nearby law enforcement offices.</p>
        <div id="map-links" style="display:none; margin-top:10px; gap:8px; flex-wrap:wrap;">
            <a id="link-cyber" target="_blank" style="background:#B91C1C; color:#FFFFFF; padding:8px 12px; border-radius:4px; text-decoration:none; font-weight:600; font-size:12.5px;">Nearest Cyber Crime Police Station</a>
            <a id="link-police" target="_blank" style="background:#0B3B60; color:#FFFFFF; padding:8px 12px; border-radius:4px; text-decoration:none; font-weight:600; font-size:12.5px;">Nearest Local Police Station</a>
            <a id="link-cafe" target="_blank" style="background:#15803D; color:#FFFFFF; padding:8px 12px; border-radius:4px; text-decoration:none; font-weight:600; font-size:12.5px;">Nearest CSC / Cyber Cafe (Print Dossier)</a>
        </div>
    </div>
    <script>
    function findNearby() {
        const status = document.getElementById("gps-status");
        const links = document.getElementById("map-links");
        if (!navigator.geolocation) {
            status.innerText = "Geolocation is not supported by this browser. Please use the district search links below.";
            return;
        }
        status.innerText = "Acquiring GPS coordinates...";
        navigator.geolocation.getCurrentPosition(
            (pos) => {
                const lat = pos.coords.latitude;
                const lon = pos.coords.longitude;
                status.innerHTML = "<b>GPS Coordinates Locked:</b> Latitude " + lat.toFixed(4) + ", Longitude " + lon.toFixed(4);
                document.getElementById("link-cyber").href = `https://www.google.com/maps/search/Cyber+Crime+Police+Station/@${lat},${lon},14z`;
                document.getElementById("link-police").href = `https://www.google.com/maps/search/Police+Station/@${lat},${lon},14z`;
                document.getElementById("link-cafe").href = `https://www.google.com/maps/search/Cyber+Cafe+CSC/@${lat},${lon},15z`;
                links.style.display = "flex";
            },
            (err) => {
                status.innerText = "Location access unavailable or declined. Please use the district-level map links below.";
            }
        );
    }
    </script>
    """, height=195)

    city_q = urllib.parse.quote(prof.get("city") or "Jaipur")
    g1, g2, g3 = st.columns(3)
    with g1:
        st.link_button(f"Cyber Crime Police Station ({prof.get('city') or 'District'})", f"https://www.google.com/maps/search/Cyber+Crime+Police+Station+in+{city_q}", use_container_width=True)
    with g2:
        st.link_button(f"Local Police Station ({prof.get('city') or 'District'})", f"https://www.google.com/maps/search/Police+Station+in+{city_q}", use_container_width=True)
    with g3:
        st.link_button(f"Common Service Centre / Cyber Cafe ({prof.get('city') or 'District'})", f"https://www.google.com/maps/search/Cyber+Cafe+near+{city_q}", use_container_width=True)

    st.divider()
    nav1, _, nav2 = st.columns([1, 1.5, 1.5])
    with nav1:
        if st.button("Previous: Forensic Report", use_container_width=True):
            st.session_state.page = 4
            st.rerun()
    with nav2:
        if st.button("Proceed to Official Filing & Submission Guide", type="primary", use_container_width=True):
            st.session_state.page = 6
            st.rerun()

# ==============================================================================
# PAGE 6: OFFICIAL SUBMISSION & REDRESSAL PROCEDURE
# ==============================================================================
elif st.session_state.page == 6:
    st.markdown(f'<div class="gov-sec-hdr">{get_t("p6_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gov-sec-sub">{get_t("p6_sub")}</div>', unsafe_allow_html=True)

    if st.session_state.is_bank_fraud:
        st.error("**IMMEDIATE ACTION REQUIRED (GOLDEN HOUR PROTOCOL):** Dial **1930** within 1 to 2 hours of an unauthorized financial debit to initiate immediate lien/freeze on the beneficiary account.")

    col_s1, col_s2 = st.columns(2)

    with col_s1:
        with st.container(border=True):
            st.markdown("#### 1. National Cyber Crime Reporting Portal (MHA)")
            st.write("**Documents to Upload:** Your downloaded `Official_Cyber_Dossier.pdf` along with original screenshots or bank account statements.")
            st.markdown("""
            **Step-by-Step Filing Procedure:**
            1. Open the official portal below and select **'File a Complaint'**.
            2. Select **'Report Financial Fraud'** for banking/UPI scams, or **'Report Other Cyber Crime'** for harassment/impersonation.
            3. Authenticate your mobile number via OTP and enter the suspect identifiers.
            4. Under the **Evidence Upload** section, attach your downloaded PDF Dossier and submit.
            """)
            st.link_button("Open cybercrime.gov.in (Official MHA Portal)", "https://cybercrime.gov.in", type="primary", use_container_width=True)

        with st.container(border=True):
            st.markdown("#### 3. Sanchar Saathi — Chakshu Portal (DoT, Govt. of India)")
            st.write("**Purpose:** Report suspected fraud communications, fake bank KYC SMS messages, or malicious links so telecom authorities can block the numbers.")
            st.link_button("Report Fraud Number on Sanchar Saathi", "https://sancharsaathi.gov.in/sfc/", use_container_width=True)

    with col_s2:
        with st.container(border=True):
            st.markdown("#### 2. Physical Police Station / Cyber Cell Submission")
            st.write("**Mandatory Physical Checklist:**")
            st.markdown("""
            1. **Printed Dossier:** Print all pages of the downloaded PDF Dossier (use the CSC / Cyber Cafe locator in Section D if required).
            2. **Applicant Signature:** Affix your physical signature at the bottom of the Police Application and the **Section 63(4) BSA Certificate**.
            3. **Identity Proof:** Attach a self-attested photocopy of your Government Photo ID.
            4. **Acknowledgment Receipt:** Obtain a stamped receiving copy containing your **FIR / NCR Complaint Number** from the duty officer.
            """)

        with st.container(border=True):
            st.markdown("#### 4. National Helplines & Platform Takedown Channels")
            st.error("**24x7 National Emergency Helplines (India):**\n- National Cyber Financial Fraud Helpline: **1930**\n- National Police Emergency Response: **112**\n- Women Safety & Cyber Helpline: **181**")
            st.markdown("""
            - **Instagram / Facebook Impersonation:** [Official Impersonation Report Form](https://help.instagram.com/contact/636276399721841)
            - **WhatsApp Scam / Harassment:** Open Chat -> Contact Info -> **Report & Block** (after preserving screenshots)
            - **RBI Banking Ombudsman (Unresolved Bank Disputes):** [cms.rbi.org.in](https://cms.rbi.org.in)
            """)

    st.divider()
    nav1, _, nav2 = st.columns([1, 1.5, 1.5])
    with nav1:
        if st.button("Previous: Legal Dossier & GPS", use_container_width=True):
            st.session_state.page = 5
            st.rerun()
    with nav2:
        if st.button("Register New Case / Reset Session", type="secondary", use_container_width=True):
            st.session_state.page = 1
            st.session_state.vault = []
            st.session_state.extracted_df = pd.DataFrame()
            st.session_state.pasted_text = ""
            st.session_state.website_url = ""
            st.session_state.incident_location = ""
            st.session_state.case_id = f"IND-CYB-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
            st.rerun()

# ================= 10. OFFICIAL PORTAL FOOTER =================
st.markdown("""
<div class="gov-footer">
    <b>KAVACH — CITIZEN CYBER FORENSICS &amp; DIGITAL EVIDENCE PORTAL</b><br>
    Designed in accordance with Indian Government GIGW &amp; NIC Citizen Portal Standards | Evidence Integrity Compliant with Section 63(4) of Bharatiya Sakshya Adhiniyam (BSA), 2023<br>
    <span style="color:#94A3B8; font-size:11px;">Disclaimer: This portal assists citizens in cryptographic evidence preservation and preliminary complaint drafting. Always obtain an official stamped acknowledgment from your local Cyber Cell or cybercrime.gov.in.</span>
</div>
""", unsafe_allow_html=True)