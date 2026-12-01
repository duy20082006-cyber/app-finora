# -*- coding: utf-8 -*-
"""
FINANCELIFE 3.2
Streamlit + Turso Cloud + Personal Profile Code + Rule-based Finance Chatbox + Cloudinary Images
Run: streamlit run app.py
"""

import os
import html
import re
import uuid
import sqlite3
import json
import secrets
import hashlib
import unicodedata
from datetime import date, datetime, timedelta
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

# =========================================================
# PAGE CONFIG / THEME
# =========================================================
st.set_page_config(
    page_title="FINANCELIFE 3.2",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Be Vietnam Pro',sans-serif;}
.stApp {background:#F3F6FA;}
[data-testid="stSidebar"] {background:#0B1728;}
[data-testid="stSidebar"] * {color:#F4F8FC;}
[data-testid="stSidebar"] [data-testid="stButton"] > button {
  width:100%; min-height:42px; border-radius:12px; text-align:left;
  justify-content:flex-start; padding:8px 13px; margin:2px 0;
  background:#17263B; border:1px solid #344760; color:#F4F8FC;
  font-weight:600; transition:all .15s ease;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button:hover {
  background:#243A56; border-color:#D7B56D; color:#FFFFFF;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stButton"] > button[data-testid="baseButton-primary"] {
  background:linear-gradient(110deg,#F0DDA7,#D5B16A); color:#10223D;
  border-color:#F4E6BE; font-weight:800;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"] p,
[data-testid="stSidebar"] [data-testid="stButton"] > button[data-testid="baseButton-primary"] p {color:#10223D;}
.nav-kicker {font-size:10px;letter-spacing:2px;color:#AFC2D8;font-weight:800;margin:15px 0 7px;}
.page-guide {background:#FFFFFF;border:1px solid #E2EAF2;border-left:4px solid #D5B16A;border-radius:13px;padding:13px 16px;margin:8px 0 18px;}
.page-guide strong {color:#173B59;}
.page-guide .guide-label {font-size:11px;font-weight:800;letter-spacing:.6px;color:#718096;text-transform:uppercase;margin-bottom:3px;}
.profile-code {background:#FFF8E5;border:1px solid #E8D39D;border-radius:14px;padding:14px 16px;}
[data-testid="stMetric"] {
 background:white;border:1px solid #E5ECF3;padding:16px 18px;border-radius:16px;
 box-shadow:0 4px 14px rgba(16,34,61,.04);
}
[data-testid="stMetricLabel"] {color:#64748B;font-weight:600;}
[data-testid="stMetricValue"] {color:#153B5B;font-weight:800;}
.hero {
 background:linear-gradient(115deg,#10223D 0%,#174D70 58%,#16877F 100%);
 border-radius:22px;padding:25px 29px;color:white;margin-bottom:22px;
}
.hero h1 {color:white;font-size:32px;font-weight:800;margin:0;}
.hero p {color:#D8E9F1;font-size:14px;margin:6px 0 0;}
.section-head {color:#142B46;font-size:25px;font-weight:800;margin:3px 0 5px;}
.section-desc {color:#718096;font-size:14px;margin-bottom:18px;}
div[data-testid="stForm"] {background:white;border:1px solid #E5ECF4;border-radius:15px;padding:16px;}
.stButton>button {border-radius:10px;font-weight:700;}
div[data-testid="stDataFrame"] {border-radius:13px;overflow:hidden;}
hr {border-color:#E4EAF1;}

/* NEO FUTURE FINTECH THEME */
.stApp {background:radial-gradient(circle at 8% 0%,#182b58 0%,#0b1228 42%,#070d1c 100%); color:#eaf3ff;}
[data-testid="stHeader"] {background:rgba(7,13,28,.88);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#111b3a 0%,#0b1228 100%);border-right:1px solid #273c70;}
[data-testid="stSidebar"] * {color:#eaf3ff;}
[data-testid="stSidebar"] [data-testid="stButton"] > button {background:linear-gradient(120deg,#18284d,#121e3c);border:1px solid #344c82;color:#eaf3ff;box-shadow:0 5px 18px rgba(0,0,0,.18);}
[data-testid="stSidebar"] [data-testid="stButton"] > button:hover {background:linear-gradient(120deg,#263c78,#183e62);border-color:#54d9ff;box-shadow:0 0 16px rgba(63,193,255,.2);}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"], [data-testid="stSidebar"] [data-testid="stButton"] > button[data-testid="baseButton-primary"] {background:linear-gradient(110deg,#8c4dff,#347bff);border-color:#9b83ff;color:#fff;}
[data-testid="stMetric"] {background:linear-gradient(145deg,rgba(26,43,82,.96),rgba(14,25,52,.96));border:1px solid #344d83;border-radius:17px;box-shadow:0 10px 28px rgba(0,0,0,.24),inset 0 1px rgba(255,255,255,.04);}
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] {color:#edf6ff;}
.hero {background:linear-gradient(115deg,#171d48 0%,#263b80 48%,#087f9a 100%);border:1px solid #5966bb;box-shadow:0 12px 35px rgba(35,104,255,.18);}
.page-guide {background:linear-gradient(120deg,rgba(25,43,82,.96),rgba(15,33,64,.96));border:1px solid #3a548b;border-left:4px solid #48d9ff;color:#eaf3ff;}
.page-guide strong,.section-head {color:#f1f7ff;}
.page-guide .guide-label,.section-desc,.nav-kicker {color:#8fb8e9;}
input,textarea,[data-baseweb="select"]>div {background-color:#101d3a!important;color:#eef6ff!important;border-color:#354d80!important;}
[data-testid="stForm"], [data-testid="stExpander"] {background:rgba(16,29,58,.72);border:1px solid #304779;border-radius:16px;}
[data-testid="stDataFrame"] {border:1px solid #304779;border-radius:14px;}
.stButton>button {border:1px solid #4262a0;}
[data-testid="stAlert"] {border-radius:13px;}
.neon-card {background:linear-gradient(145deg,rgba(30,47,91,.94),rgba(12,25,53,.96));border:1px solid #3d5a96;border-radius:18px;padding:16px 18px;box-shadow:0 12px 30px rgba(0,0,0,.22),inset 0 1px rgba(255,255,255,.05);}
.neon-kicker {color:#77dfff;font-size:11px;font-weight:800;letter-spacing:1.4px;text-transform:uppercase;}
.neon-value {font-size:27px;font-weight:800;color:#fff;}
.neon-glow {text-shadow:0 0 18px rgba(77,206,255,.5);}


/* PROFILE ACCESS - HIGH CONTRAST + FINANCIAL MOTION */
.profile-access-hero{position:relative;overflow:hidden;isolation:isolate;min-height:220px;padding:30px 34px;margin:8px 0 26px;border-radius:24px;border:1px solid rgba(123,151,255,.62);background:linear-gradient(112deg,#101b43 0%,#1d3470 48%,#087f91 100%);box-shadow:0 18px 55px rgba(0,0,0,.28),0 0 35px rgba(50,160,255,.12)}
.profile-access-hero:before{content:"";position:absolute;inset:-40%;background:repeating-linear-gradient(115deg,transparent 0 38px,rgba(255,255,255,.035) 39px 40px);transform:translateX(-18%);animation:marketSweep 15s linear infinite;z-index:-1}
.profile-access-hero:after{content:"";position:absolute;width:380px;height:380px;right:-75px;top:-205px;border:1px solid rgba(118,232,255,.28);border-radius:50%;box-shadow:0 0 0 24px rgba(118,232,255,.035),0 0 0 52px rgba(118,232,255,.025);animation:orbitPulse 5s ease-in-out infinite}
.profile-access-hero h1{color:#fff!important;font-size:clamp(30px,3.3vw,43px)!important;font-weight:800!important;letter-spacing:-1px;margin:0 0 8px!important;text-shadow:0 4px 22px rgba(0,0,0,.25)}
.profile-access-hero .eyebrow{color:#a9f0ff;font-size:11px;letter-spacing:2.2px;font-weight:800;margin-bottom:12px}
.profile-access-hero .lead{color:#f0f7ff!important;font-size:15px;line-height:1.7;max-width:690px;margin:0}
.profile-access-hero .hero-bottom{display:flex;gap:9px;flex-wrap:wrap;margin-top:20px}
.profile-access-hero .hero-pill{border:1px solid rgba(213,236,255,.3);background:rgba(7,18,47,.28);color:#f3f8ff;padding:7px 11px;border-radius:999px;font-size:11px;font-weight:700;backdrop-filter:blur(8px)}
.profile-access-hero .sparkline{position:absolute;right:35px;bottom:24px;width:220px;height:74px;opacity:.9}.profile-access-hero .sparkline svg{width:100%;height:100%;overflow:visible}
.profile-access-hero .sparkline path{fill:none;stroke:#7df4e3;stroke-width:3;stroke-linecap:round;stroke-dasharray:420;stroke-dashoffset:420;animation:drawTrend 3.5s ease forwards,trendGlow 2.8s ease-in-out 3.5s infinite alternate}
.profile-access-hero .coin{position:absolute;border-radius:50%;display:grid;place-items:center;font-weight:900;color:#fff4c8;border:1px solid rgba(255,230,153,.75);background:linear-gradient(145deg,rgba(255,216,105,.28),rgba(171,111,24,.12));box-shadow:inset 0 0 12px rgba(255,232,157,.2),0 0 22px rgba(255,210,90,.14)}
.profile-access-hero .coin.one{width:43px;height:43px;right:26%;top:24px;animation:floatCoin 5s ease-in-out infinite}.profile-access-hero .coin.two{width:29px;height:29px;right:17%;top:92px;font-size:12px;animation:floatCoin 6s ease-in-out -2s infinite}.profile-access-hero .coin.three{width:22px;height:22px;right:34%;top:112px;font-size:10px;animation:floatCoin 4.5s ease-in-out -1s infinite}
@keyframes marketSweep{to{transform:translateX(18%)}}@keyframes orbitPulse{0%,100%{transform:scale(.96);opacity:.55}50%{transform:scale(1.04);opacity:1}}@keyframes floatCoin{0%,100%{transform:translateY(0) rotate(-8deg)}50%{transform:translateY(-13px) rotate(9deg)}}@keyframes drawTrend{to{stroke-dashoffset:0}}@keyframes trendGlow{from{filter:drop-shadow(0 0 2px #7df4e3)}to{filter:drop-shadow(0 0 9px #7df4e3)}}
@media(prefers-reduced-motion:reduce){.profile-access-hero:before,.profile-access-hero:after,.profile-access-hero .coin,.profile-access-hero .sparkline path{animation:none!important}}
.st-key-profile_access_layout{position:relative}.st-key-profile_access_layout h3{color:#f4f8ff!important;font-weight:800!important}.st-key-profile_access_layout p,.st-key-profile_access_layout li{color:#e5efff!important}
.st-key-profile_access_layout [data-testid="stCaptionContainer"] p{color:#c5d5ef!important;opacity:1!important}.st-key-profile_access_layout [data-testid="stRadio"] label,.st-key-profile_access_layout [data-testid="stRadio"] p,.st-key-profile_access_layout [data-testid="stWidgetLabel"] p{color:#f3f7ff!important;opacity:1!important}
.st-key-profile_access_layout [data-testid="stForm"]{background:linear-gradient(145deg,rgba(24,40,78,.98),rgba(12,24,51,.98))!important;border:1px solid #49669e!important;border-radius:19px!important;box-shadow:0 16px 38px rgba(0,0,0,.24),inset 0 1px rgba(255,255,255,.05);padding:22px!important}
.st-key-profile_access_layout [data-testid="stTextInput"] label,.st-key-profile_access_layout [data-testid="stTextInput"] label p{color:#f3f7ff!important;font-weight:700!important;opacity:1!important}.st-key-profile_access_layout input{background:#0b1732!important;color:#fff!important;border:1px solid #5874aa!important}.st-key-profile_access_layout input::placeholder{color:#9eb0d0!important;opacity:1!important}
.st-key-profile_access_layout [data-testid="stFormSubmitButton"] button{background:linear-gradient(105deg,#7656ef,#287fe8)!important;color:white!important;border:1px solid #9d91ff!important;border-radius:12px!important;min-height:46px!important;box-shadow:0 7px 22px rgba(83,102,255,.24);transition:transform .2s,box-shadow .2s}.st-key-profile_access_layout [data-testid="stFormSubmitButton"] button:hover{transform:translateY(-2px);box-shadow:0 10px 28px rgba(83,150,255,.4)}
.st-key-profile_access_layout [data-testid="stRadio"] [role="radiogroup"]{gap:12px}.st-key-profile_access_layout [data-testid="stExpander"]{background:rgba(16,29,58,.88)!important;border:1px solid #405b8d!important}.st-key-profile_access_layout [data-testid="stExpander"] summary,.st-key-profile_access_layout [data-testid="stExpander"] summary p{color:#f1f6ff!important}
.profile-intro-card{background:linear-gradient(145deg,rgba(24,42,82,.84),rgba(11,24,52,.9));border:1px solid #3d578b;border-radius:18px;padding:20px 22px;margin:2px 0 14px;box-shadow:0 12px 30px rgba(0,0,0,.18)}.profile-intro-card h3{margin:0 0 12px;color:#fff;font-size:21px}.profile-intro-card .intro-item{display:flex;align-items:flex-start;gap:10px;color:#e8f2ff;margin:10px 0;font-size:14px;line-height:1.55}.profile-intro-card .intro-icon{width:27px;height:27px;flex:0 0 27px;display:grid;place-items:center;border-radius:9px;background:rgba(78,151,255,.16);border:1px solid rgba(116,184,255,.25)}
.profile-info-note{background:rgba(39,117,177,.16);border:1px solid rgba(103,184,255,.38);border-radius:13px;padding:13px 15px;color:#e8f4ff;font-size:13px;line-height:1.6;margin:12px 0}.profile-small-note{color:#c5d5ef;font-size:12px;line-height:1.65;margin-top:11px}
@media(max-width:800px){.profile-access-hero{padding:24px 21px;min-height:235px}.profile-access-hero .sparkline{right:14px;bottom:12px;width:145px;opacity:.5}.profile-access-hero .coin.one{right:18%;top:20px}.profile-access-hero .coin.two{right:9%;top:88px}}


/* FULL-PAGE FINANCIAL MOTION BACKGROUND */
html, body, [data-testid="stAppViewContainer"] {
  background:#071020!important;
}
.stApp {
  background:transparent!important;
  position:relative;
  isolation:isolate;
}
.stApp::before {
  content:"";
  position:fixed;
  inset:-18%;
  z-index:-2;
  pointer-events:none;
  background:
    radial-gradient(ellipse at 12% 22%,rgba(48,91,190,.34) 0%,transparent 35%),
    radial-gradient(ellipse at 82% 18%,rgba(0,177,190,.22) 0%,transparent 32%),
    radial-gradient(ellipse at 72% 82%,rgba(112,63,205,.22) 0%,transparent 34%),
    radial-gradient(ellipse at 20% 88%,rgba(20,125,169,.16) 0%,transparent 30%),
    linear-gradient(125deg,#071020 0%,#0b1730 42%,#071323 72%,#0a1025 100%);
  background-size:140% 140%;
  animation:financeAurora 24s ease-in-out infinite alternate;
  transform:translate3d(0,0,0);
}
.stApp::after {
  content:"";
  position:fixed;
  inset:0;
  z-index:-1;
  pointer-events:none;
  opacity:.58;
  background-image:
    radial-gradient(circle at 8% 18%,rgba(104,226,255,.78) 0 1px,transparent 2px),
    radial-gradient(circle at 21% 72%,rgba(255,216,120,.65) 0 1.5px,transparent 3px),
    radial-gradient(circle at 37% 36%,rgba(110,177,255,.65) 0 1px,transparent 2.5px),
    radial-gradient(circle at 58% 82%,rgba(112,244,220,.7) 0 1.5px,transparent 3px),
    radial-gradient(circle at 76% 27%,rgba(255,218,133,.72) 0 1px,transparent 2.5px),
    radial-gradient(circle at 91% 66%,rgba(117,207,255,.7) 0 1.5px,transparent 3px),
    linear-gradient(115deg,transparent 0 49.8%,rgba(117,185,255,.035) 50%,transparent 50.2%);
  background-size:100% 100%,100% 100%,100% 100%,100% 100%,100% 100%,100% 100%,64px 64px;
  animation:financeParticles 18s ease-in-out infinite alternate,financeGrid 36s linear infinite;
}
@keyframes financeAurora {
  0% {background-position:0% 40%;filter:hue-rotate(0deg) brightness(.92)}
  50% {background-position:55% 60%;filter:hue-rotate(9deg) brightness(1.08)}
  100% {background-position:100% 30%;filter:hue-rotate(-8deg) brightness(.98)}
}
@keyframes financeParticles {
  0% {transform:translate3d(-8px,5px,0);opacity:.34}
  50% {transform:translate3d(8px,-9px,0);opacity:.68}
  100% {transform:translate3d(-4px,8px,0);opacity:.42}
}
@keyframes financeGrid {
  from {background-position:0 0}
  to {background-position:256px 256px}
}
/* Keep Streamlit content above the animated decorative layer */
[data-testid="stHeader"],[data-testid="stMain"],[data-testid="stSidebar"],
[data-testid="stToolbar"],[data-testid="stAppViewBlockContainer"] {
  position:relative;
}
[data-testid="stMain"] {background:transparent!important}
@media (prefers-reduced-motion:reduce) {
  .stApp::before,.stApp::after {animation:none!important}
}


/* FINANCELIFE HOME: EDITORIAL HIERARCHY, CONTRAST, AND SUBTLE MOTION */
:root {
 --fl-text:#F4F8FF; --fl-muted:#B8C8E2; --fl-blue:#72C9FF;
 --fl-cyan:#67E7E0; --fl-border:rgba(126,166,226,.28);
}
[data-testid="stAppViewContainer"] {color:var(--fl-text)}
[data-testid="stMarkdownContainer"] p {color:#E1EBFA}
[data-testid="stCaptionContainer"] p {color:var(--fl-muted)!important;opacity:1!important}
[data-testid="stAlert"] {
 border-radius:13px!important; border:1px solid rgba(105,165,235,.28)!important;
 box-shadow:0 7px 22px rgba(0,0,0,.12)!important;
}
[data-testid="stAlert"][kind="warning"],[data-testid="stAlert"][data-baseweb="notification"] {
 background:rgba(25,43,75,.94)!important;color:#EAF3FF!important;
}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {color:#EAF3FF!important}
[data-testid="stAlert"] svg {opacity:.85}
[data-testid="stAlert"] [data-testid="stAlertContentWarning"] {color:#EAF3FF!important}
[data-testid="stMain"] [data-testid="stButton"]>button {
 color:#F6FAFF!important;background:linear-gradient(110deg,#1B3761,#155A78)!important;
 border:1px solid #4B8CB5!important;border-radius:12px!important;
 min-height:43px;font-weight:700!important;letter-spacing:.1px;
 box-shadow:0 5px 16px rgba(0,0,0,.16);
 transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease,filter .18s ease;
}
[data-testid="stMain"] [data-testid="stButton"]>button:hover {
 transform:translateY(-2px);border-color:#73DDEB!important;
 box-shadow:0 9px 24px rgba(36,174,211,.2);filter:brightness(1.12)
}
[data-testid="stMain"] [data-testid="stButton"]>button p {color:#F6FAFF!important}
.fl-home-hero {
 position:relative;overflow:hidden;isolation:isolate;padding:30px 32px 27px;
 border:1px solid rgba(105,168,231,.42);border-radius:22px;margin:3px 0 24px;
 background:linear-gradient(112deg,rgba(19,37,78,.97),rgba(23,72,116,.94) 58%,rgba(7,112,124,.92));
 box-shadow:0 17px 45px rgba(0,0,0,.2),inset 0 1px rgba(255,255,255,.06);
}
.fl-home-hero:before {
 content:"";position:absolute;inset:-60%;z-index:-1;pointer-events:none;
 background:repeating-linear-gradient(118deg,transparent 0 44px,rgba(164,220,255,.055) 45px 46px);
 animation:flHeroDrift 32s linear infinite;
}
.fl-home-hero:after {
 content:"";position:absolute;right:-75px;top:-160px;width:340px;height:340px;border-radius:50%;
 border:1px solid rgba(124,233,241,.2);box-shadow:0 0 0 28px rgba(124,233,241,.035),0 0 0 58px rgba(124,233,241,.025);
 animation:flOrb 8s ease-in-out infinite;
}
.fl-home-kicker {font-size:10px;letter-spacing:2.2px;font-weight:800;color:#A9ECFF;margin-bottom:11px}
.fl-home-title {font-size:clamp(28px,3.4vw,42px);line-height:1.13;font-weight:850;letter-spacing:-1.1px;color:#FFFFFF;margin:0 0 9px;text-shadow:0 3px 18px rgba(0,0,0,.2)}
.fl-home-lead {max-width:760px;font-size:14px;line-height:1.75;color:#E5F1FF}
.fl-home-tags {display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.fl-home-tag {font-size:11px;font-weight:700;color:#F2FAFF;padding:7px 11px;border-radius:999px;background:rgba(5,20,46,.3);border:1px solid rgba(197,228,255,.24)}
.fl-home-chart {position:absolute;right:30px;bottom:18px;width:205px;height:76px;opacity:.92}
.fl-home-chart svg{width:100%;height:100%}
.fl-home-chart path{fill:none;stroke:#77F0D9;stroke-width:3;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:420;stroke-dashoffset:420;animation:flLineDraw 3s ease forwards,flLineGlow 3s ease-in-out 3s infinite alternate}
@keyframes flHeroDrift{to{transform:translate3d(12%,0,0)}}
@keyframes flOrb{0%,100%{transform:scale(.96);opacity:.45}50%{transform:scale(1.04);opacity:.9}}
@keyframes flLineDraw{to{stroke-dashoffset:0}}
@keyframes flLineGlow{to{filter:drop-shadow(0 0 8px #77F0D9)}}
.fl-section-heading {display:flex;align-items:center;gap:10px;margin:25px 0 7px;color:#F5F8FF;font-size:21px;font-weight:800;letter-spacing:-.3px}
.fl-section-heading .fl-index {display:grid;place-items:center;width:28px;height:28px;border-radius:9px;color:#9DEEFF;background:rgba(67,157,210,.16);border:1px solid rgba(117,198,237,.28);font-size:11px}
.fl-section-sub {color:#B8C8E2;font-size:12px;line-height:1.65;margin:0 0 15px}
.fl-step-card {height:100%;min-height:142px;padding:18px 18px 16px;border-radius:16px;border:1px solid rgba(112,158,219,.32);background:linear-gradient(145deg,rgba(23,43,82,.94),rgba(13,27,54,.96));box-shadow:0 9px 24px rgba(0,0,0,.14);transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;animation:flCardEnter .65s both}
.fl-step-card:hover {transform:translateY(-4px);border-color:rgba(103,221,233,.65);box-shadow:0 15px 30px rgba(0,0,0,.22),0 0 18px rgba(65,190,220,.09)}
.fl-step-no {font-size:10px;letter-spacing:1.5px;color:#83E5F3;font-weight:850}
.fl-step-title {font-size:16px;font-weight:800;color:#FFFFFF;margin:9px 0 7px}
.fl-step-desc {font-size:12px;line-height:1.65;color:#D5E3F6}
.fl-kpi-wrap [data-testid="stMetric"] {height:100%;background:linear-gradient(145deg,rgba(24,44,82,.98),rgba(13,28,55,.98))!important;border:1px solid rgba(112,158,219,.34)!important;border-radius:16px!important;box-shadow:0 8px 24px rgba(0,0,0,.16)!important}
.fl-kpi-wrap [data-testid="stMetricLabel"] p {color:#C8D9EF!important;font-weight:650!important}
.fl-kpi-wrap [data-testid="stMetricValue"] {color:#FFFFFF!important;font-weight:850!important}
.fl-kpi-wrap [data-testid="stMetricDelta"] {color:#8DE7D5!important}
.fl-panel {height:100%;padding:17px 18px;border-radius:15px;border:1px solid rgba(111,157,216,.3);background:rgba(17,34,66,.78)}
.fl-panel-title {font-size:14px;font-weight:800;color:#F4F8FF;margin-bottom:7px}
.fl-panel-copy {font-size:12px;line-height:1.7;color:#C7D8EF}
.fl-callout {border-radius:13px;padding:13px 16px;background:rgba(31,75,116,.32);border:1px solid rgba(105,183,228,.3);border-left:3px solid #62C9E8;color:#E5F3FF;font-size:13px;line-height:1.65;margin:10px 0}
.fl-callout strong {color:#FFFFFF}
@keyframes flCardEnter{from{opacity:0;transform:translateY(9px)}to{opacity:1;transform:translateY(0)}}
@media(max-width:800px){.fl-home-hero{padding:24px 21px}.fl-home-chart{width:125px;right:12px;opacity:.45}.fl-home-title{font-size:29px}.fl-step-card{min-height:unset}}
@media(prefers-reduced-motion:reduce){.fl-home-hero:before,.fl-home-hero:after,.fl-home-chart path,.fl-step-card{animation:none!important;transition:none!important}}


.st-key-financelife_home_dashboard [data-testid="stMarkdownContainer"] p{color:#E1EBFA}
.st-key-financelife_home_dashboard [data-testid="stCaptionContainer"] p{color:#B8C8E2!important}
.st-key-financelife_home_dashboard [data-testid="stMetric"]{background:linear-gradient(145deg,#172b50,#101f3d)!important;border:1px solid #385985!important;border-radius:15px!important}
.st-key-financelife_home_dashboard [data-testid="stMetricLabel"] p{color:#D2E1F5!important}
.st-key-financelife_home_dashboard [data-testid="stMetricValue"]{color:#FFFFFF!important}


/* Neutral, accessible status surfaces instead of large yellow/white alert blocks */
[data-testid="stAlert"] {
  background:linear-gradient(135deg,rgba(22,42,75,.97),rgba(14,30,57,.97))!important;
  color:#EAF3FF!important;border:1px solid rgba(104,161,215,.34)!important;
  border-left:3px solid #62C9E8!important;
}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
[data-testid="stAlert"] p {color:#EAF3FF!important}
[data-testid="stAlert"] svg {color:#83DCEB!important;fill:currentColor}
section.main [data-testid="stButton"]>button {
  background:linear-gradient(110deg,#1B3761,#155A78)!important;
  color:#F6FAFF!important;border:1px solid #4B8CB5!important;
  border-radius:12px!important;min-height:43px;font-weight:750!important;
  box-shadow:0 5px 16px rgba(0,0,0,.16);
  transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease;
}
section.main [data-testid="stButton"]>button p {color:#F6FAFF!important}
section.main [data-testid="stButton"]>button:hover {
  transform:translateY(-2px);border-color:#73DDEB!important;
  box-shadow:0 9px 24px rgba(36,174,211,.2)
}


/* SIDEBAR CONTRAST FIX – readable expander headings and consistent navigation */
[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#0B1730 0%,#0A1428 100%)!important;
}
[data-testid="stSidebar"] [data-testid="stExpander"] {
  background:rgba(17,34,65,.88)!important;
  border:1px solid #35517F!important;
  border-radius:13px!important;
  overflow:hidden;
  margin:10px 0!important;
}
[data-testid="stSidebar"] [data-testid="stExpander"] summary,
[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover,
[data-testid="stSidebar"] [data-testid="stExpander"] summary:focus {
  background:rgba(17,34,65,.98)!important;
  color:#F4F8FF!important;
  border-radius:12px!important;
}
[data-testid="stSidebar"] [data-testid="stExpander"] summary *,
[data-testid="stSidebar"] [data-testid="stExpander"] summary p,
[data-testid="stSidebar"] [data-testid="stExpander"] summary span,
[data-testid="stSidebar"] [data-testid="stExpander"] summary svg {
  color:#F4F8FF!important;
  fill:#F4F8FF!important;
  opacity:1!important;
  font-weight:750!important;
}
[data-testid="stSidebar"] [data-testid="stExpander"] summary p {
  font-size:12px!important;
  letter-spacing:.35px!important;
}
[data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
  background:rgba(12,25,49,.96)!important;
  border-top:1px solid rgba(104,145,201,.18)!important;
  padding:10px 9px 11px!important;
}
[data-testid="stSidebar"] [data-testid="stButton"]>button,
[data-testid="stSidebar"] [data-testid="stButton"]>button[kind="secondary"],
[data-testid="stSidebar"] [data-testid="stButton"]>button[data-testid="baseButton-secondary"] {
  background:linear-gradient(110deg,#172B4E,#142744)!important;
  color:#F4F8FF!important;
  border:1px solid #355482!important;
  border-radius:11px!important;
  font-weight:650!important;
  box-shadow:none!important;
}
[data-testid="stSidebar"] [data-testid="stButton"]>button p,
[data-testid="stSidebar"] [data-testid="stButton"]>button span {
  color:#F4F8FF!important;
  opacity:1!important;
}
[data-testid="stSidebar"] [data-testid="stButton"]>button:hover {
  background:linear-gradient(110deg,#20436D,#15536A)!important;
  border-color:#63CDE2!important;
  color:#FFFFFF!important;
}
[data-testid="stSidebar"] [data-testid="stButton"]>button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stButton"]>button[data-testid="baseButton-primary"] {
  background:linear-gradient(110deg,#24517A,#11677A)!important;
  color:#FFFFFF!important;
  border:1px solid #67D5E7!important;
}
[data-testid="stSidebar"] [data-testid="stButton"]>button[kind="primary"] p,
[data-testid="stSidebar"] [data-testid="stButton"]>button[data-testid="baseButton-primary"] p {
  color:#FFFFFF!important;
}
[data-testid="stSidebar"] hr {border-color:rgba(133,166,210,.25)!important}


/* =========================================================
   FINANCELIFE GLOBAL DESIGN SYSTEM – DARK FINTECH CONSISTENCY
   Applies across every page, form, widget, table and sidebar.
   ========================================================= */
:root{
  --fl-bg:#071225;
  --fl-surface:#101F3B;
  --fl-surface-2:#142747;
  --fl-surface-3:#1A3155;
  --fl-border:#355681;
  --fl-border-soft:rgba(112,158,211,.28);
  --fl-text:#F4F8FF;
  --fl-body:#DCE8F8;
  --fl-muted:#AFC2DE;
  --fl-cyan:#69D9E8;
  --fl-blue:#4389F5;
  --fl-purple:#8057F4;
  --fl-warning:#F2C66D;
}
html,body,[data-testid="stAppViewContainer"],.stApp{
  background:radial-gradient(ellipse at 12% 8%,rgba(38,75,142,.28),transparent 34%),
             radial-gradient(ellipse at 88% 18%,rgba(0,135,155,.13),transparent 30%),
             linear-gradient(135deg,#071225 0%,#0A1730 52%,#071020 100%)!important;
  color:var(--fl-text)!important;
}
[data-testid="stMain"],[data-testid="stMainBlockContainer"],[data-testid="stAppViewBlockContainer"]{
  background:transparent!important;color:var(--fl-text)!important;
}
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,[data-testid="stMarkdownContainer"] span{
  color:var(--fl-body);
}
[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] h5,[data-testid="stMarkdownContainer"] h6{
  color:var(--fl-text)!important;font-weight:800!important;
}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{
  color:var(--fl-muted)!important;opacity:1!important;
}
[data-testid="stWidgetLabel"],[data-testid="stWidgetLabel"] p,
[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,
[data-testid="stSelectbox"] label,[data-testid="stMultiSelect"] label,
[data-testid="stDateInput"] label,[data-testid="stTimeInput"] label,
[data-testid="stTextArea"] label,[data-testid="stFileUploader"] label,
[data-testid="stRadio"] label,[data-testid="stCheckbox"] label,
[data-testid="stSlider"] label,[data-testid="stToggle"] label{
  color:#DCE9FA!important;opacity:1!important;font-weight:600!important;
}
[data-testid="stForm"],div[data-testid="stForm"],
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stContainer"] [data-testid="stVerticalBlockBorderWrapper"]{
  background:linear-gradient(145deg,rgba(18,35,67,.97),rgba(12,27,53,.98))!important;
  border:1px solid var(--fl-border-soft)!important;
  border-radius:16px!important;
  color:var(--fl-body)!important;
  box-shadow:0 10px 28px rgba(0,0,0,.15)!important;
}
[data-testid="stForm"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stForm"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stForm"] [data-testid="stMarkdownContainer"] h3,
[data-testid="stForm"] [data-testid="stMarkdownContainer"] h4{
  color:#F5F8FF!important;
}
input,textarea,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-baseweb="select"]>div,
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stTimeInput"] [data-baseweb="input"]{
  background:#0D1B35!important;color:#F5F8FF!important;
  border:1px solid #49658D!important;border-radius:10px!important;
  -webkit-text-fill-color:#F5F8FF!important;
}
input::placeholder,textarea::placeholder{
  color:#9EB3D2!important;opacity:1!important;-webkit-text-fill-color:#9EB3D2!important;
}
[data-baseweb="select"] div,[data-baseweb="select"] span{
  color:#F5F8FF!important;
}
[data-baseweb="select"] svg{fill:#DDEBFA!important}
[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"]{
  background:#122342!important;border:1px solid #45638D!important;
}
[role="option"]{background:#122342!important;color:#F4F8FF!important}
[role="option"]:hover,[aria-selected="true"]{background:#21466D!important;color:#FFFFFF!important}
[data-testid="stNumberInput"] button{
  background:#1A3154!important;color:#EAF4FF!important;border-color:#49658D!important;
}
[data-testid="stNumberInput"] button:hover{background:#245078!important}
[data-testid="stRadio"] [role="radiogroup"],
[data-testid="stCheckbox"] label,
[data-testid="stToggle"] label{color:#E7F0FC!important}
[data-testid="stRadio"] input,[data-testid="stCheckbox"] input{accent-color:#55CFE2}
[data-testid="stFileUploader"] section{
  background:#122342!important;border:1px dashed #52739F!important;
  border-radius:12px!important;color:#E7F0FC!important;
}
[data-testid="stFileUploader"] section *{color:#DCE9FA!important}
[data-testid="stFileUploader"] button{
  background:#1C3D66!important;color:#FFFFFF!important;border:1px solid #5C8CB8!important;
}
[data-testid="stButton"]>button,[data-testid="stFormSubmitButton"]>button,
[data-testid="stDownloadButton"]>button{
  background:linear-gradient(110deg,#21456D,#155B70)!important;
  color:#FFFFFF!important;border:1px solid #4E91B6!important;
  border-radius:11px!important;font-weight:700!important;
  transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease!important;
}
[data-testid="stButton"]>button p,[data-testid="stFormSubmitButton"]>button p,
[data-testid="stDownloadButton"]>button p{color:#FFFFFF!important}
[data-testid="stButton"]>button:hover,[data-testid="stFormSubmitButton"]>button:hover,
[data-testid="stDownloadButton"]>button:hover{
  transform:translateY(-1px);border-color:#75E2ED!important;
  box-shadow:0 7px 20px rgba(40,175,207,.16)!important;
}
[data-testid="stButton"]>button[kind="primary"],
[data-testid="stFormSubmitButton"]>button[kind="primary"],
[data-testid="stButton"]>button[data-testid="baseButton-primary"]{
  background:linear-gradient(110deg,#7654E8,#287EEB)!important;
  border-color:#9B8AFF!important;color:#FFFFFF!important;
}
[data-testid="stButton"]>button[kind="primary"] p,
[data-testid="stButton"]>button[data-testid="baseButton-primary"] p{color:#FFFFFF!important}
[data-testid="stExpander"]{
  background:rgba(17,34,65,.92)!important;border:1px solid #3C5A86!important;
  border-radius:13px!important;overflow:hidden;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg{
  background:transparent!important;color:#F1F6FF!important;fill:#F1F6FF!important;
  opacity:1!important;font-weight:700!important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"]{
  background:rgba(12,26,51,.72)!important;color:var(--fl-body)!important;
}
[data-testid="stMetric"]{
  background:linear-gradient(145deg,#172D50,#10213E)!important;
  border:1px solid #3C5D8C!important;border-radius:15px!important;
  box-shadow:0 8px 22px rgba(0,0,0,.16)!important;
}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p{color:#C4D5EB!important}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] div{color:#FFFFFF!important}
[data-testid="stMetricDelta"]{color:#8CE4D4!important}
[data-testid="stAlert"]{
  background:linear-gradient(135deg,#172D4C,#112541)!important;
  color:#EAF3FF!important;border:1px solid #3D628D!important;
  border-left:3px solid #69D9E8!important;border-radius:13px!important;
}
[data-testid="stAlert"] p,[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p{
  color:#EAF3FF!important;
}
[data-testid="stAlert"] svg{color:#83DCEB!important;fill:#83DCEB!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{
  background:#10213D!important;border:1px solid #38577F!important;border-radius:13px!important;
}
[data-testid="stDataFrame"] *{color:#EAF3FF}
[data-testid="stTabs"] [role="tab"]{color:#BFD0E7!important}
[data-testid="stTabs"] [role="tab"][aria-selected="true"]{
  color:#FFFFFF!important;border-bottom-color:#67D9E7!important;
}
hr{border-color:rgba(132,164,205,.28)!important}
a{color:#83DFFF!important}
.page-guide,.profile-code{
  background:linear-gradient(135deg,#172E50,#112541)!important;
  border:1px solid #42658D!important;border-left:4px solid #69D9E8!important;
  color:#EAF3FF!important;
}
.page-guide strong,.profile-code strong{color:#FFFFFF!important}
.page-guide .guide-label{color:#B9D3F0!important}
.neon-card,.fl-panel,.fl-step-card{
  color:#EAF3FF!important;
}
[data-testid="stSidebar"]{
  background:linear-gradient(180deg,#0D1A33,#081326)!important;
}
[data-testid="stSidebar"] *{color:#EAF3FF}
[data-testid="stSidebar"] [data-testid="stButton"]>button{
  background:linear-gradient(110deg,#172B4E,#142744)!important;
  color:#F4F8FF!important;border:1px solid #355482!important;
}
[data-testid="stSidebar"] [data-testid="stButton"]>button p{color:#F4F8FF!important}
[data-testid="stSidebar"] [data-testid="stButton"]>button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stButton"]>button[data-testid="baseButton-primary"]{
  background:linear-gradient(110deg,#24517A,#11677A)!important;
  color:#FFFFFF!important;border:1px solid #67D5E7!important;
}
[data-testid="stSidebar"] [data-testid="stButton"]>button[kind="primary"] p,
[data-testid="stSidebar"] [data-testid="stButton"]>button[data-testid="baseButton-primary"] p{color:#FFFFFF!important}
[data-testid="stSidebar"] [data-testid="stExpander"] summary,
[data-testid="stSidebar"] [data-testid="stExpander"] summary p,
[data-testid="stSidebar"] [data-testid="stExpander"] summary span,
[data-testid="stSidebar"] [data-testid="stExpander"] summary svg{color:#FFFFFF!important;fill:#FFFFFF!important;opacity:1!important}
@media(prefers-reduced-motion:reduce){
  [data-testid="stButton"]>button{transition:none!important}
}


/* =========================================================
   FINANCELIFE 3.2 – GLOBAL READABILITY / CONTRAST OVERRIDE
   Last-in-cascade rules for all Streamlit pages and widgets
   ========================================================= */
:root {
  color-scheme: dark;
  --fl-bg:#071225;
  --fl-panel:#111F3B;
  --fl-panel-2:#17294B;
  --fl-text:#F4F8FF;
  --fl-body:#DCE8F8;
  --fl-muted:#AFC2DE;
  --fl-cyan:#69D9E8;
  --fl-border:#344F7D;
}
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stAppViewBlockContainer"] {
  background-color:var(--fl-bg)!important;
  color:var(--fl-body)!important;
  color-scheme:dark!important;
}
.stApp {
  background-image:
    radial-gradient(ellipse at 10% 0%,rgba(34,65,125,.30),transparent 42%),
    radial-gradient(ellipse at 90% 12%,rgba(0,142,164,.12),transparent 34%),
    linear-gradient(135deg,#071225,#0A1429 58%,#071225)!important;
}
/* General text: cover markdown, headings, captions, labels and inline elements */
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] em,
[data-testid="stMarkdownContainer"] blockquote,
[data-testid="stMarkdownContainer"] label,
[data-testid="stText"],
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stLabel"],
[data-testid="stLabel"] p,
[data-testid="stCheckbox"] label,
[data-testid="stRadio"] label,
[data-testid="stMarkdownContainer"] a {
  color:var(--fl-body)!important;
  opacity:1!important;
}
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] h5,
[data-testid="stMarkdownContainer"] h6,
h1,h2,h3,h4,h5,h6,
.section-head,.page-guide strong {
  color:var(--fl-text)!important;
  opacity:1!important;
}
[data-testid="stCaptionContainer"] p,
.stCaption, small, .section-desc, .help, [data-testid="stHelp"] {
  color:var(--fl-muted)!important;
  opacity:1!important;
}
/* Markdown tables – the most visible failure in the supplied screenshots */
[data-testid="stMarkdownContainer"] table,
[data-testid="stMarkdownContainer"] table thead,
[data-testid="stMarkdownContainer"] table tbody,
[data-testid="stMarkdownContainer"] table tr,
[data-testid="stMarkdownContainer"] table th,
[data-testid="stMarkdownContainer"] table td {
  color:var(--fl-body)!important;
  background-color:transparent!important;
  border-color:var(--fl-border)!important;
  opacity:1!important;
}
[data-testid="stMarkdownContainer"] table {
  width:100%!important;
  border-collapse:collapse!important;
  border:1px solid var(--fl-border)!important;
  border-radius:10px!important;
  overflow:hidden!important;
}
[data-testid="stMarkdownContainer"] table thead tr,
[data-testid="stMarkdownContainer"] table th {
  background:#1A3158!important;
  color:#FFFFFF!important;
  font-weight:750!important;
}
[data-testid="stMarkdownContainer"] table tbody tr:nth-child(odd) {
  background:rgba(21,40,73,.72)!important;
}
[data-testid="stMarkdownContainer"] table tbody tr:nth-child(even) {
  background:rgba(13,29,55,.72)!important;
}
[data-testid="stMarkdownContainer"] table td,
[data-testid="stMarkdownContainer"] table th {
  padding:9px 11px!important;
  border:1px solid rgba(93,125,174,.45)!important;
}
/* Inputs, text areas, number/date inputs */
input, textarea,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-testid="stDateInput"] input,
[data-testid="stNumberInput"] input {
  background:#101E3A!important;
  color:#F4F8FF!important;
  -webkit-text-fill-color:#F4F8FF!important;
  border-color:#405D8D!important;
  caret-color:#69D9E8!important;
}
input::placeholder, textarea::placeholder {
  color:#9FB3D1!important;
  -webkit-text-fill-color:#9FB3D1!important;
  opacity:1!important;
}
[data-baseweb="input"]>div,
[data-baseweb="textarea"]>div,
[data-testid="stNumberInput"] [data-baseweb="input"]>div,
[data-testid="stDateInput"] [data-baseweb="input"]>div {
  background:#101E3A!important;
  border-color:#405D8D!important;
}
[data-baseweb="select"]>div {
  background:#101E3A!important;
  color:#F4F8FF!important;
  border-color:#405D8D!important;
}
[data-baseweb="select"] *,
[data-baseweb="select"] input,
[data-baseweb="select"] span,
[data-baseweb="select"] div {
  color:#F4F8FF!important;
  -webkit-text-fill-color:#F4F8FF!important;
}
[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],
[role="option"],[data-baseweb="calendar"] {
  background:#142747!important;
  color:#F4F8FF!important;
}
[role="option"] *,[data-baseweb="calendar"] * {
  color:#F4F8FF!important;
}
[aria-selected="true"] {
  background:#24517A!important;
  color:#FFFFFF!important;
}
/* Buttons: no pale/white buttons with pale text */
[data-testid="stButton"]>button,
[data-testid="stDownloadButton"]>button,
[data-testid="stFormSubmitButton"]>button,
[data-testid="stLinkButton"]>a {
  background:linear-gradient(110deg,#1B3761,#155A78)!important;
  color:#FFFFFF!important;
  border:1px solid #4B83AA!important;
  border-radius:11px!important;
  font-weight:700!important;
  opacity:1!important;
}
[data-testid="stButton"]>button *,
[data-testid="stDownloadButton"]>button *,
[data-testid="stFormSubmitButton"]>button *,
[data-testid="stLinkButton"]>a * {
  color:#FFFFFF!important;
  -webkit-text-fill-color:#FFFFFF!important;
  opacity:1!important;
}
[data-testid="stButton"]>button:hover,
[data-testid="stDownloadButton"]>button:hover,
[data-testid="stFormSubmitButton"]>button:hover {
  background:linear-gradient(110deg,#24517A,#12677A)!important;
  border-color:#69D9E8!important;
}
[data-testid="stButton"]>button:disabled,
[data-testid="stFormSubmitButton"]>button:disabled {
  background:#263650!important;
  color:#B5C4D9!important;
  opacity:.82!important;
}
/* Forms, expanders, tabs, cards and containers */
[data-testid="stForm"],
[data-testid="stExpander"],
[data-testid="stExpander"] details,
[data-testid="stTabs"],
[data-testid="stTabContent"],
[data-testid="stVerticalBlockBorderWrapper"]>div {
  background-color:rgba(17,31,59,.88)!important;
  border-color:var(--fl-border)!important;
  color:var(--fl-body)!important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] summary p {
  color:var(--fl-text)!important;
  opacity:1!important;
}
[data-testid="stTabs"] button,
[data-testid="stTabs"] button p {
  color:var(--fl-muted)!important;
  opacity:1!important;
}
[data-testid="stTabs"] button[aria-selected="true"],
[data-testid="stTabs"] button[aria-selected="true"] p {
  color:#FFFFFF!important;
}
/* Alerts: semantic but quiet; warning yellow only as a small accent */
[data-testid="stAlert"] {
  background:#142747!important;
  color:#EAF3FF!important;
  border:1px solid #405D8D!important;
  border-left:3px solid #69D9E8!important;
}
[data-testid="stAlert"] *,
[data-testid="stAlert"] p {
  color:#EAF3FF!important;
  opacity:1!important;
}
[data-testid="stAlert"][kind="warning"] {
  border-left-color:#D6B66F!important;
}
/* Dataframe / table */
[data-testid="stDataFrame"],
[data-testid="stDataEditor"] {
  border:1px solid var(--fl-border)!important;
  border-radius:12px!important;
  overflow:hidden!important;
}
/* Metrics */
[data-testid="stMetric"] {
  background:linear-gradient(145deg,#172B50,#101F3D)!important;
  border:1px solid #385985!important;
  border-radius:15px!important;
}
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
  color:#F4F8FF!important;
  opacity:1!important;
}
/* Chat input and chat messages */
[data-testid="stChatMessage"] {
  background:rgba(19,37,68,.82)!important;
  border:1px solid rgba(74,111,163,.38)!important;
  border-radius:14px!important;
}
[data-testid="stChatMessage"] *,
[data-testid="stChatMessage"] p {
  color:#EAF3FF!important;
  opacity:1!important;
}
[data-testid="stChatInput"] textarea {
  background:#101E3A!important;
  color:#FFFFFF!important;
  -webkit-text-fill-color:#FFFFFF!important;
}
[data-testid="stChatInput"] [data-baseweb="textarea"] {
  background:#101E3A!important;
}
/* File uploader, sliders, checkboxes, radio controls */
[data-testid="stFileUploader"],
[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span {
  background:#142747!important;
  color:#EAF3FF!important;
}
[data-testid="stFileUploader"] button {
  background:#1B3761!important;
  color:#FFFFFF!important;
}
[data-testid="stSlider"] *,[data-testid="stCheckbox"] *,[data-testid="stRadio"] * {
  color:#EAF3FF!important;
}
hr {border-color:rgba(111,146,190,.32)!important}
/* Custom HTML tables/cards sometimes use inline colors; ensure readable defaults */
.stApp [style*="color: #333"],.stApp [style*="color:#333"],
.stApp [style*="color: #444"],.stApp [style*="color:#444"],
.stApp [style*="color: #555"],.stApp [style*="color:#555"],
.stApp [style*="color: rgb(51, 51, 51)"] {
  color:#EAF3FF!important;
}
@media(prefers-reduced-motion:reduce) {
  *,*::before,*::after {scroll-behavior:auto!important;animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}
}


/* FINANCELIFE DIAGNOSTIC MODE: remove all animated background layers */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
  background:#081326!important;
  background-image:linear-gradient(135deg,#081326 0%,#0D1B33 52%,#101A32 100%)!important;
}
.stApp::before,
.stApp::after {
  content:none!important;
  display:none!important;
  animation:none!important;
  background:none!important;
  opacity:0!important;
}
.profile-access-hero::before,
.profile-access-hero::after,
.profile-access-hero .coin,
.profile-access-hero .sparkline path,
.fl-home-hero::before,
.fl-home-hero::after {
  animation:none!important;
}
*,*::before,*::after {
  animation:none!important;
  transition:none!important;
  scroll-behavior:auto!important;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# TURSO CLOUD DATABASE + LOCAL SQLITE FALLBACK + CLOUDINARY
# =========================================================
import bcrypt
import cloudinary
import cloudinary.uploader
from cloudinary.utils import cloudinary_url

ALLOWED_TABLES = {
    "users", "profiles", "transactions", "budgets", "goals",
    "freelancer_clients", "freelancer_projects",
    "calendar_events", "saving_challenges", "tool_records",
    "debt_accounts", "financial_habits", "habit_logs"
}


def _read_secret(name, default=None):
    """Read a credential from environment variables or Streamlit Secrets."""
    value = os.getenv(name)
    if value:
        return value.strip()
    try:
        value = st.secrets.get(name, default)
        return str(value).strip() if value else default
    except Exception:
        return default


TURSO_DATABASE_URL = _read_secret("TURSO_DATABASE_URL")
TURSO_AUTH_TOKEN = _read_secret("TURSO_AUTH_TOKEN")
CLOUDINARY_CLOUD_NAME = _read_secret("CLOUDINARY_CLOUD_NAME")
CLOUDINARY_API_KEY = _read_secret("CLOUDINARY_API_KEY")
CLOUDINARY_API_SECRET = _read_secret("CLOUDINARY_API_SECRET")

TURSO_CONFIG_INCOMPLETE = bool(TURSO_DATABASE_URL) != bool(TURSO_AUTH_TOKEN)
USE_TURSO = bool(TURSO_DATABASE_URL and TURSO_AUTH_TOKEN)
LOCAL_DB_PATH = os.path.abspath(
    os.getenv(
        "FINANCELIFE_DB_PATH",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "financelife_local.db")
    )
)


def db_connection():
    """Open a short-lived Turso HTTP connection, or local SQLite for development."""
    if TURSO_CONFIG_INCOMPLETE:
        raise RuntimeError(
            "Thiếu cấu hình Turso: cần khai báo đồng thời TURSO_DATABASE_URL và "
            "TURSO_AUTH_TOKEN trong Streamlit Secrets."
        )
    if USE_TURSO:
        try:
            import turso_serverless
        except ImportError as exc:
            raise RuntimeError(
                "Chưa cài turso-serverless. Hãy triển khai lại để cài requirements.txt."
            ) from exc
        return turso_serverless.connect(TURSO_DATABASE_URL, auth_token=TURSO_AUTH_TOKEN)

    db_dir = os.path.dirname(LOCAL_DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(LOCAL_DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def _normalise_sql(query):
    """Normalize placeholders and timestamps retained from the earlier SQL layer."""
    query = str(query)
    query = query.replace("%s", "?")
    query = re.sub(r"\bNOW\(\)", "CURRENT_TIMESTAMP", query, flags=re.IGNORECASE)
    return query


def _decode_row(row, description=None):
    """Convert SQLite/libSQL/Turso DB-API rows into dictionaries."""
    if row is None:
        return None
    if isinstance(row, dict):
        item = dict(row)
    elif hasattr(row, "keys"):
        item = {key: row[key] for key in row.keys()}
    else:
        columns = []
        if description:
            columns = [col[0] if isinstance(col, (tuple, list)) else getattr(col, "name", str(col))
                       for col in description]
        item = dict(zip(columns, row)) if columns else {}
    if isinstance(item.get("payload"), str):
        try:
            item["payload"] = json.loads(item["payload"])
        except (TypeError, ValueError):
            pass
    return item


def db_execute(query, params=None, fetch="none"):
    conn = db_connection()
    try:
        values = []
        for value in (params or []):
            if isinstance(value, (dict, list)):
                values.append(json.dumps(value, ensure_ascii=False))
            else:
                values.append(value)
        cur = conn.execute(_normalise_sql(query), values)
        if fetch == "one":
            result = _decode_row(cur.fetchone(), getattr(cur, "description", None))
        elif fetch == "all":
            result = [
                _decode_row(row, getattr(cur, "description", None))
                for row in cur.fetchall()
            ]
        else:
            result = getattr(cur, "rowcount", 0)
        conn.commit()
        return result
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


def db_select(table, columns="*", filters=None, order=None, limit=500):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    if columns == "*":
        select_sql = "*"
    else:
        col_names = [x.strip() for x in columns.split(",")]
        if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", x) for x in col_names):
            raise ValueError("Tên cột không hợp lệ.")
        select_sql = ", ".join(f'"{x}"' for x in col_names)
    query = f'SELECT {select_sql} FROM "{table}"'
    clauses, values = [], []
    current_uid = st.session_state.get("user_id")
    # Every personal record is filtered by the currently authenticated account.
    personal_tables = {
        "profiles", "transactions", "budgets", "goals", "freelancer_clients",
        "freelancer_projects", "calendar_events", "saving_challenges", "tool_records",
        "debt_accounts", "financial_habits", "habit_logs"
    }
    if current_uid and table in personal_tables:
        clauses.append("user_id = ?")
        values.append(current_uid)
    for method, args in (filters or []):
        if method != "eq" or len(args) != 2:
            raise ValueError("Bộ lọc chỉ hỗ trợ phép so sánh bằng.")
        col, value = args
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", col):
            raise ValueError("Tên cột lọc không hợp lệ.")
        clauses.append(f'"{col}" = ?')
        values.append(value)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    if order:
        col, desc = order
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", col):
            raise ValueError("Tên cột sắp xếp không hợp lệ.")
        query += f' ORDER BY "{col}" {"DESC" if desc else "ASC"}'
    query += " LIMIT ?"
    values.append(max(1, min(int(limit), 2000)))
    return db_execute(query, values, "all")


def db_insert(table, payload):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    if not payload:
        raise ValueError("Dữ liệu thêm đang trống.")
    cols = list(payload.keys())
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", c) for c in cols):
        raise ValueError("Tên cột không hợp lệ.")
    current_uid = st.session_state.get("user_id")
    if table != "users" and "user_id" in payload and current_uid and str(payload["user_id"]) != str(current_uid):
        raise PermissionError("Không thể tạo dữ liệu cho tài khoản khác.")
    quoted_cols = ", ".join(f'"{c}"' for c in cols)
    placeholders = ", ".join("?" for _ in cols)
    query = f'INSERT INTO "{table}" ({quoted_cols}) VALUES ({placeholders}) RETURNING *'
    values = [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in payload.values()]
    row = db_execute(query, values, "one")
    return [row] if row else []


def db_update(table, row_id, payload):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    cols = list(payload.keys())
    if not cols or any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", c) for c in cols):
        raise ValueError("Dữ liệu cập nhật không hợp lệ.")
    sets = ", ".join(f'"{c}" = ?' for c in cols)
    if table == "users":
        where_sql = "id = ?"
        where_vals = [row_id]
    else:
        where_sql = "id = ? AND user_id = ?"
        where_vals = [row_id, st.session_state.user_id]
    query = f'UPDATE "{table}" SET {sets} WHERE {where_sql} RETURNING *'
    vals = [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in payload.values()]
    row = db_execute(query, vals + where_vals, "one")
    return [row] if row else []


def db_delete(table, row_id):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    if table == "users":
        where = "id = ?"
        params = [row_id]
    else:
        where = "id = ? AND user_id = ?"
        params = [row_id, st.session_state.user_id]
    return db_execute(f'DELETE FROM "{table}" WHERE {where}', params)

def money(v):
    try:
        return f"{float(v):,.0f} đ".replace(",", ".")
    except Exception:
        return "0 đ"

def heading(title, desc=""):
    st.markdown(f'<div class="section-head">{title}</div>', unsafe_allow_html=True)
    if desc:
        st.markdown(f'<div class="section-desc">{desc}</div>', unsafe_allow_html=True)

def metrics(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)

def safe_float(value, default=0):
    try:
        return float(value or 0)
    except (ValueError, TypeError):
        return float(default)

def notify_error(prefix, exc):
    st.error(f"{prefix}: {str(exc)}")
    st.caption("Kiểm tra kết nối Turso hoặc SQLite cục bộ và cấu hình Cloudinary (nếu có tải ảnh).")

def configure_cloudinary():
    if CLOUDINARY_CLOUD_NAME and CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET:
        cloudinary.config(
            cloud_name=CLOUDINARY_CLOUD_NAME,
            api_key=CLOUDINARY_API_KEY,
            api_secret=CLOUDINARY_API_SECRET,
            secure=True
        )
        return True
    return False

def upload_private_image(uploaded, folder="images"):
    if uploaded is None:
        return None
    if uploaded.size > 5 * 1024 * 1024:
        st.error("Ảnh vượt quá giới hạn 5 MB.")
        return None
    if uploaded.type not in {"image/png", "image/jpeg", "image/webp"}:
        st.error("Chỉ chấp nhận PNG, JPG hoặc WEBP.")
        return None
    if not configure_cloudinary():
        st.error("Chưa cấu hình Cloudinary. Ảnh không được tải lên.")
        return None
    result = cloudinary.uploader.upload(
        uploaded.getvalue(),
        folder=f"financelife/{st.session_state.user_id}/{folder}",
        resource_type="image",
        type="authenticated",
        overwrite=False,
        unique_filename=True
    )
    return result.get("public_id")

def signed_image_url(public_id):
    if not public_id or not configure_cloudinary():
        return None
    try:
        url, _ = cloudinary_url(
            public_id, secure=True, type="authenticated",
            sign_url=True, resource_type="image"
        )
        return url
    except Exception:
        return None

def image_preview(public_id, width=220):
    url = signed_image_url(public_id)
    if url:
        st.image(url, width=width)

def insert_owned(table, fields):
    """Save a personal record under the currently signed-in account only."""
    payload = dict(fields)
    payload["user_id"] = st.session_state.user_id
    return db_insert(table, payload)


def load_active_profile(user_id=None):
    """Return the current profile's saved baseline inputs, or an empty mapping."""
    target_uid = str(user_id or st.session_state.get("user_id") or "")
    if not target_uid:
        return {}
    rows = db_select("profiles", filters=[("eq", ("user_id", target_uid))], limit=1)
    return rows[0] if rows else {}


def suggest_category_budgets(profile):
    """Create editable category estimates from the user's own profile amounts."""
    income = safe_float(profile.get("monthly_income"))
    fixed_pool = safe_float(profile.get("fixed_expenses"))
    flexible_pool = safe_float(profile.get("variable_budget"))
    if income > 0:
        if fixed_pool <= 0:
            fixed_pool = income * 0.50
        if flexible_pool <= 0:
            flexible_pool = income * 0.30
    essential_weights = {
        "Ăn uống": 0.30, "Nhà ở": 0.35, "Di chuyển": 0.10,
        "Sức khỏe": 0.05, "Giáo dục": 0.05, "Hóa đơn": 0.15,
    }
    flexible_weights = {
        "Mua sắm": 0.35, "Giải trí": 0.30, "Du lịch": 0.20, "Khác": 0.15,
    }
    result = {cat: fixed_pool * weight for cat, weight in essential_weights.items()}
    result.update({cat: flexible_pool * weight for cat, weight in flexible_weights.items()})
    family_support = safe_float(profile.get("family_support_monthly"))
    if family_support > 0:
        result["Hỗ trợ gia đình"] = family_support
    return result, fixed_pool, flexible_pool, max(0.0, income - fixed_pool - flexible_pool - family_support)


def save_tool_record(tool_key, title, payload):
    return insert_owned("tool_records", {
        "tool_key": tool_key, "title": title, "payload": payload
    })

def plot_pie(df, names, values, title):
    if df.empty:
        st.info("Chưa có dữ liệu để hiển thị.")
        return
    d = df.copy()
    d[values] = pd.to_numeric(d[values], errors="coerce").fillna(0)
    d = d[d[values] > 0]
    if d.empty:
        st.info("Chưa có dữ liệu lớn hơn 0 để vẽ biểu đồ.")
        return
    fig = px.pie(d, names=names, values=values, hole=.5, title=title)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Be Vietnam Pro"),
                      margin=dict(l=8,r=8,t=50,b=8), legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)

def plot_line(df, x, y, title):
    fig = px.line(df, x=x, y=y, markers=True, title=title)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Be Vietnam Pro"), margin=dict(l=8,r=8,t=50,b=8))
    st.plotly_chart(fig, use_container_width=True)

def load_ai_chat_history(limit=40):
    """Load chat messages only for the active personal profile."""
    rows = db_select(
        "tool_records", filters=[("eq", ("tool_key", "ai_chat_message"))],
        order=("created_at", True), limit=limit
    )
    messages = []
    for row in reversed(rows):
        payload = row.get("payload") or {}
        role = payload.get("role")
        content = payload.get("content")
        if role in {"user", "assistant"} and isinstance(content, str) and content.strip():
            messages.append({"role": role, "content": content})
    return messages

def save_ai_chat_message(role, content):
    """Persist a chat message in tool_records; insert_owned applies the active user_id."""
    return insert_owned("tool_records", {
        "tool_key": "ai_chat_message",
        "title": f"Chat {role} {datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')}",
        "payload": {"role": role, "content": str(content)},
        "created_at": datetime.now().isoformat(timespec="microseconds"),
    })

def clear_ai_chat_history():
    rows = db_select("tool_records", filters=[("eq", ("tool_key", "ai_chat_message"))], limit=500)
    for row in rows:
        db_delete("tool_records", row["id"])


def normalize_chat_text(value):
    """Normalize Vietnamese text so the local intent matcher is accent-insensitive."""
    value = unicodedata.normalize("NFD", str(value or "").lower())
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    return value.replace("đ", "d")


def generate_local_financial_reply(question, profile, transactions, budgets, goals):
    """Generate a transparent, rule-based reply from the active profile's own data.

    This is not a generative AI model and does not call any external API.
    """
    today = date.today()
    month_key = today.strftime("%Y-%m")
    month_rows = [
        row for row in (transactions or [])
        if str(row.get("transaction_date") or "").startswith(month_key)
    ]
    month_income = sum(
        safe_float(row.get("amount")) for row in month_rows
        if str(row.get("kind") or "").lower() == "income"
    )
    month_expense = sum(
        safe_float(row.get("amount")) for row in month_rows
        if str(row.get("kind") or "").lower() == "expense"
    )
    expense_by_category = {}
    income_by_category = {}
    for row in month_rows:
        kind = str(row.get("kind") or "").lower()
        category = str(row.get("category") or "Khác")
        amount = safe_float(row.get("amount"))
        if kind == "expense":
            expense_by_category[category] = expense_by_category.get(category, 0.0) + amount
        elif kind == "income":
            income_by_category[category] = income_by_category.get(category, 0.0) + amount

    declared_income = safe_float(profile.get("monthly_income"))
    fixed_expenses = safe_float(profile.get("fixed_expenses"))
    variable_budget = safe_float(profile.get("variable_budget"))
    family_support = safe_float(profile.get("family_support_monthly"))
    debt_payment = safe_float(profile.get("monthly_debt_payment"))
    debt_balance = safe_float(profile.get("debt_balance"))
    savings_balance = safe_float(profile.get("savings_balance"))
    emergency_fund = safe_float(profile.get("emergency_fund"))
    dependents = int(safe_float(profile.get("dependents")))
    children = int(safe_float(profile.get("children_count")))
    family_status = str(profile.get("family_status") or "Chưa khai báo")
    obligations = fixed_expenses + family_support + debt_payment

    # Profile values are shown as estimates, never silently counted as real transactions.
    actual_balance = month_income - month_expense
    category_lines = sorted(expense_by_category.items(), key=lambda item: item[1], reverse=True)
    budget_lines = []
    for row in budgets or []:
        category = str(row.get("category") or "Khác")
        planned = safe_float(row.get("planned_amount"))
        spent = expense_by_category.get(category, 0.0)
        remaining = planned - spent
        budget_lines.append((category, planned, spent, remaining))
    budget_total = sum(line[1] for line in budget_lines)

    goal_lines = []
    for goal in goals or []:
        target = safe_float(goal.get("target_amount"))
        saved = safe_float(goal.get("saved_amount"))
        remaining = max(target - saved, 0)
        progress = (saved / target * 100) if target > 0 else 0
        goal_lines.append((str(goal.get("name") or "Mục tiêu"), target, saved, remaining, progress))

    question_norm = normalize_chat_text(question)

    def common_summary():
        lines = [f"**Tình hình tài chính tháng {today.strftime('%m/%Y')} của hồ sơ hiện tại**"]
        lines.append(f"- Thu nhập đã ghi nhận: **{money(month_income)}**.")
        lines.append(f"- Chi tiêu đã ghi nhận: **{money(month_expense)}**.")
        lines.append(f"- Dòng tiền thực tế tạm tính: **{money(actual_balance)}**.")
        if not month_rows:
            lines.append("- Bạn chưa ghi nhận giao dịch trong tháng này; các số thực tế hiện bằng 0, không có nghĩa là bạn không có thu nhập hoặc chi phí.")
        if declared_income > 0:
            lines.append(f"- Thu nhập bình quân khai báo trong hồ sơ: **{money(declared_income)}/tháng** (mức tham khảo, không cộng vào giao dịch thực tế).")
        lines.append(f"- Nghĩa vụ định kỳ đã khai báo (chi phí cố định + hỗ trợ gia đình + trả nợ): **{money(obligations)}/tháng**.")
        if savings_balance or emergency_fund:
            lines.append(f"- Tiết kiệm hiện có: **{money(savings_balance)}**; quỹ dự phòng: **{money(emergency_fund)}**.")
        return "\n".join(lines)

    if any(term in question_norm for term in ["xin chao", "chao ban", "hello", "ban oi"]) or question_norm.strip() in {"hi", "hey"} or question_norm.strip().startswith("hi "):
        return (
            "Chào bạn! Mình là **Trợ lý tài chính FINANCELIFE**. Mình phân tích dữ liệu bằng công thức và quy tắc có sẵn, không cần API key và không gửi dữ liệu sang dịch vụ AI bên ngoài.\n\n"
            "Bạn có thể hỏi về tổng quan tài chính, thu nhập, chi tiêu, ngân sách, tiết kiệm, nợ hoặc nghĩa vụ gia đình. Ví dụ: **‘Tháng này tôi chi nhiều nhất vào khoản nào?’**"
        )

    if any(term in question_norm for term in ["ngan sach", "vuot muc", "han muc", "con lai bao nhieu", "budget"]):
        if budget_lines:
            lines = ["**Tình hình ngân sách tháng hiện tại**"]
            for category, planned, spent, remaining in budget_lines:
                if remaining < 0:
                    status = f"đã vượt {money(abs(remaining))}"
                else:
                    status = f"còn {money(remaining)}"
                lines.append(f"- **{category}:** đã chi {money(spent)} / hạn mức {money(planned)}; {status}.")
            lines.append(f"\nTổng hạn mức đã lưu: **{money(budget_total)}**. Số liệu chi tiêu lấy từ các giao dịch bạn đã ghi trong tháng.")
            return "\n".join(lines)
        if declared_income > 0:
            return (
                "Bạn chưa lưu ngân sách cho tháng này. Dựa trên thu nhập bình quân đã khai báo "
                f"({money(declared_income)}/tháng), quy tắc tham khảo 50/30/20 tương ứng là: "
                f"50% nhu cầu thiết yếu **{money(declared_income * .5)}**, "
                f"30% mong muốn cá nhân **{money(declared_income * .3)}**, "
                f"20% tiết kiệm/trả nợ **{money(declared_income * .2)}**.\n\n"
                "Đây chỉ là mốc tham khảo. Hãy ưu tiên điều chỉnh theo chi phí cố định, khoản trả nợ và hỗ trợ gia đình trong hồ sơ."
            )
        return "Mình chưa thấy ngân sách đã lưu hoặc thu nhập khai báo. Bạn hãy cập nhật Hồ sơ cá nhân, sau đó mở mục Ngân sách cá nhân để tạo hạn mức."

    if any(term in question_norm for term in ["chi tieu", "khoan chi", "chi nhieu", "tieu nhieu", "danh muc chi", "tieu tien"]):
        if not category_lines:
            return f"{common_summary()}\n\nBạn chưa ghi nhận khoản chi nào trong tháng {today.strftime('%m/%Y')}. Hãy nhập chi tiêu ở mục **Chi tiêu của tôi** để mình xác định danh mục chi lớn nhất."
        top_category, top_amount = category_lines[0]
        lines = [f"**Phân tích chi tiêu tháng {today.strftime('%m/%Y')}**", f"- Tổng chi đã ghi nhận: **{money(month_expense)}**.", f"- Danh mục chi nhiều nhất: **{top_category} – {money(top_amount)}**.", "- Chi tiết theo danh mục:"]
        for category, amount in category_lines[:8]:
            share = amount / month_expense * 100 if month_expense else 0
            lines.append(f"  - {category}: {money(amount)} ({share:.1f}% tổng chi).")
        lines.append("\nGợi ý: kiểm tra các khoản chi lặp lại trong danh mục lớn nhất trước khi cắt giảm các nhu cầu thiết yếu.")
        return "\n".join(lines)

    if any(term in question_norm for term in ["tiet kiem", "muc tieu", "de danh", "tich luy"]):
        if not goal_lines:
            target_based_income = declared_income or month_income
            suggestion = f"Nếu dùng 20% thu nhập làm mốc tham khảo, số tiền tiết kiệm là {money(target_based_income * .2)}/tháng." if target_based_income > 0 else "Bạn hãy khai báo thu nhập và tạo mục tiêu tiết kiệm để hệ thống tính số tiền cần dành ra."
            return f"Tiền tiết kiệm hiện có trong hồ sơ: **{money(savings_balance)}**.\n\nBạn chưa tạo mục tiêu tiết kiệm nào. {suggestion}"
        lines = ["**Tiến độ mục tiêu tiết kiệm**"]
        for name, target, saved, remaining, progress in goal_lines[:10]:
            lines.append(f"- **{name}:** đã có {money(saved)}/{money(target)} ({progress:.1f}%); còn thiếu {money(remaining)}.")
        if declared_income > 0:
            lines.append(f"\nThu nhập bình quân trong hồ sơ là {money(declared_income)}/tháng. Hãy chọn mức tiết kiệm phù hợp sau khi trừ chi phí thiết yếu, hỗ trợ gia đình và trả nợ.")
        return "\n".join(lines)

    if any(term in question_norm for term in ["gia dinh", "co con", "nguoi phu thuoc", "ho tro gia dinh", "con cai"]):
        family_lines = ["**Các nghĩa vụ gia đình trong hồ sơ**", f"- Tình trạng gia đình: **{family_status}**.", f"- Số con: **{children}**.", f"- Số người phụ thuộc: **{dependents}**.", f"- Khoản hỗ trợ gia đình đã khai báo: **{money(family_support)}/tháng**.", f"- Chi phí cố định: **{money(fixed_expenses)}/tháng**.", f"- Trả nợ định kỳ: **{money(debt_payment)}/tháng**.", f"- Tổng nghĩa vụ định kỳ đã khai báo: **{money(obligations)}/tháng**."]
        if declared_income > 0:
            ratio = obligations / declared_income * 100
            family_lines.append(f"- Các nghĩa vụ này tương đương **{ratio:.1f}% thu nhập bình quân**.")
            if ratio >= 70:
                family_lines.append("\nTỷ lệ nghĩa vụ đang ở mức cao so với thu nhập khai báo. Bạn nên rà soát các khoản không thiết yếu và giữ lại quỹ dự phòng trước khi đặt mục tiêu chi tiêu mới.")
            elif ratio >= 45:
                family_lines.append("\nNghĩa vụ chiếm phần đáng kể thu nhập. Nên ưu tiên lập ngân sách cho các khoản bắt buộc trước, rồi mới phân bổ phần còn lại.")
            else:
                family_lines.append("\nTheo dữ liệu khai báo, nghĩa vụ định kỳ chưa chiếm phần lớn thu nhập. Hãy tiếp tục đối chiếu với chi tiêu thực tế hàng tháng.")
        return "\n".join(family_lines)

    if any(term in question_norm for term in ["no", "vay", "tra no", "du no"]):
        lines = ["**Tình hình nợ cá nhân**", f"- Tổng dư nợ khai báo: **{money(debt_balance)}**.", f"- Khoản trả nợ mỗi tháng: **{money(debt_payment)}**."]
        if declared_income > 0:
            debt_ratio = debt_payment / declared_income * 100
            lines.append(f"- Khoản trả nợ tương đương **{debt_ratio:.1f}% thu nhập bình quân**.")
            if debt_ratio > 35:
                lines.append("\nKhoản trả nợ đang chiếm tỷ trọng tương đối cao. Hãy ưu tiên đảm bảo khoản trả tối thiểu đúng hạn và hạn chế phát sinh nợ mới.")
            else:
                lines.append("\nHãy tiếp tục theo dõi tỷ lệ trả nợ so với thu nhập và tránh vay thêm khi dòng tiền chưa ổn định.")
        else:
            lines.append("\nBạn hãy khai báo thu nhập bình quân để FINANCELIFE tính tỷ lệ trả nợ trên thu nhập.")
        return "\n".join(lines)

    if any(term in question_norm for term in ["quy du phong", "khan cap", "du phong"]):
        monthly_need = fixed_expenses + family_support + debt_payment
        target_low = monthly_need * 3
        target_high = monthly_need * 6
        return (
            "**Đánh giá quỹ dự phòng**\n"
            f"- Quỹ dự phòng hiện có: **{money(emergency_fund)}**.\n"
            f"- Nghĩa vụ thiết yếu ước tính mỗi tháng (chi phí cố định + hỗ trợ gia đình + trả nợ): **{money(monthly_need)}**.\n"
            f"- Mốc tham khảo 3–6 tháng: **{money(target_low)} – {money(target_high)}**.\n\n"
            "Đây là mức tham khảo để lập kế hoạch, không phải yêu cầu bắt buộc. Nếu thu nhập không ổn định hoặc có người phụ thuộc, bạn có thể ưu tiên mục tiêu dự phòng cao hơn."
        )

    if any(term in question_norm for term in ["50/30/20", "phan bo", "chia thu nhap", "phan chia thu nhap"]):
        income_base = declared_income or month_income
        if income_base <= 0:
            return "Mình chưa có thu nhập bình quân trong hồ sơ hoặc giao dịch thu trong tháng. Hãy khai báo thu nhập để tính phân bổ 50/30/20."
        essential = income_base * .5
        wants = income_base * .3
        saving_debt = income_base * .2
        return (
            f"**Phân bổ tham khảo trên thu nhập {money(income_base)}/tháng**\n"
            f"- 50% nhu cầu thiết yếu: **{money(essential)}**.\n"
            f"- 30% mong muốn cá nhân: **{money(wants)}**.\n"
            f"- 20% tiết kiệm/trả nợ: **{money(saving_debt)}**.\n\n"
            f"Hồ sơ hiện khai báo chi phí cố định {money(fixed_expenses)}, hỗ trợ gia đình {money(family_support)} và trả nợ {money(debt_payment)} mỗi tháng. "
            "Nếu tổng các khoản bắt buộc vượt mốc 50%, hãy điều chỉnh tỷ lệ theo hoàn cảnh thực tế thay vì cố áp dụng máy móc."
        )

    if any(term in question_norm for term in ["thu nhap", "nguon thu", "kiem duoc bao nhieu"]):
        source = str(profile.get("income_source") or "Chưa khai báo")
        stability = str(profile.get("income_stability") or "Chưa khai báo")
        lines = ["**Thông tin thu nhập của hồ sơ**", f"- Thu nhập bình quân khai báo: **{money(declared_income)}/tháng**.", f"- Nguồn thu: **{source}**.", f"- Mức độ ổn định: **{stability}**.", f"- Tổng thu thực tế đã ghi nhận trong tháng: **{money(month_income)}**."]
        if not any(row.get("kind") == "income" for row in month_rows):
            lines.append("\nBạn chưa ghi nhận giao dịch thu nhập trong tháng. Số bình quân trong hồ sơ chỉ là thông tin nền.")
        return "\n".join(lines)

    # Default response: useful overview plus suggested questions within the implemented scope.
    suggestions = [
        "Tháng này tôi chi nhiều nhất vào khoản nào?",
        "Ngân sách tháng này còn bao nhiêu?",
        "Tôi nên phân bổ thu nhập theo 50/30/20 thế nào?",
        "Quỹ dự phòng của tôi nên ở mức bao nhiêu?",
        "Các khoản hỗ trợ gia đình chiếm bao nhiêu thu nhập?",
        "Tiến độ mục tiêu tiết kiệm của tôi ra sao?",
    ]
    return (
        f"{common_summary()}\n\n"
        "Mình hiện trả lời theo các nhóm nội dung đã lập trình sẵn, không tự tạo kiến thức ngoài dữ liệu. "
        "Bạn thử hỏi một trong các câu sau nhé:\n" + "\n".join(f"- {item}" for item in suggestions)
    )

PROFILE_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # 32 chars; 16 chars = 80 bits


def generate_profile_code():
    """Create a one-time personal-profile access code (80 bits of randomness)."""
    raw = "".join(secrets.choice(PROFILE_CODE_ALPHABET) for _ in range(16))
    return "FL-" + "-".join(raw[i:i + 4] for i in range(0, 16, 4))


def profile_code_lookup_key(code):
    """Validate a profile code and convert it to a one-way database lookup key."""
    compact = re.sub(r"[^A-Z0-9]", "", str(code or "").upper())
    if compact.startswith("FL"):
        compact = compact[2:]
    if len(compact) != 16 or any(ch not in PROFILE_CODE_ALPHABET for ch in compact):
        raise ValueError(
            "Mã hồ sơ không hợp lệ. Mã thật được FINANCELIFE tạo tự động và có dạng "
            "FL-ABCD-EFGH-JKLM-NPQR. Chuỗi FL-XXXX-... chỉ là ví dụ, không phải mã sử dụng được."
        )
    digest = hashlib.sha256(("FINANCELIFE-PROFILE-V1:" + compact).encode("utf-8")).hexdigest()
    # Reuse the existing users.email unique column without storing the real access code.
    return f"profile-{digest}@financelife.local"


def create_user(email, password, display_name):
    normalized = str(email or "").strip().lower()
    name = str(display_name or "").strip()
    if not normalized or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", normalized):
        raise ValueError("Vui lòng nhập địa chỉ email hợp lệ.")
    if len(password or "") < 10:
        raise ValueError("Mật khẩu cần có tối thiểu 10 ký tự.")
    if len(name) < 2:
        raise ValueError("Tên hiển thị cần có ít nhất 2 ký tự.")
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    return db_insert("users", {
        "email": normalized,
        "password_hash": password_hash,
        "display_name": name,
    })


def authenticate_user(email, password):
    normalized = str(email or "").strip().lower()
    user = db_execute(
        "SELECT id,email,password_hash,display_name FROM users WHERE email=%s",
        [normalized], "one"
    )
    if not user or not user.get("password_hash"):
        return None
    stored_hash = str(user["password_hash"])
    # Profile-code-only records are not email/password accounts.
    if stored_hash.startswith("PROFILE_ONLY$"):
        return None
    try:
        valid = bcrypt.checkpw(str(password or "").encode("utf-8"), stored_hash.encode("utf-8"))
    except Exception:
        valid = False
    return user if valid else None


def activate_email_user(user):
    st.session_state.user_id = str(user["id"])
    st.session_state.user_email = str(user.get("email") or "")
    st.session_state.display_name = str(user.get("display_name") or "Người dùng FINANCELIFE")
    st.session_state.authenticated = True
    st.session_state.current_page = "🏠 Dashboard"
    st.session_state.pop("profile_code_reveal", None)
    st.rerun()


def auth_screen():
    st.markdown("""
    <section class="fl-home-hero">
      <div class="fl-home-kicker">FINANCELIFE 3.2 · SMART PERSONAL FINANCE</div>
      <div class="fl-home-title">Chào mừng bạn đến với FINANCELIFE</div>
      <div class="fl-home-lead">Đăng nhập để tiếp tục quản lý thu nhập, chi tiêu, ngân sách và kế hoạch tài chính cá nhân trong không gian riêng của bạn.</div>
      <div class="fl-home-tags">
        <span class="fl-home-tag">🔐 Dữ liệu riêng theo tài khoản</span>
        <span class="fl-home-tag">📊 Theo dõi dòng tiền</span>
        <span class="fl-home-tag">🎯 Lập kế hoạch cá nhân</span>
      </div>
    </section>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.0, 1.0], gap="large")
    with left:
        st.markdown("### Quản lý tài chính cá nhân dễ dàng hơn")
        st.markdown("""
        - **Theo dõi thu nhập và chi tiêu:** ghi nhận các khoản phát sinh.
        - **Kiểm soát ngân sách:** biết danh mục nào đang tiến gần hạn mức.
        - **Lập mục tiêu:** theo dõi tiết kiệm và tiến độ thực hiện.
        - **Phân tích tài chính:** xem báo cáo và dự báo dựa trên dữ liệu đã lưu.
        """)
        st.markdown(
            '<div class="fl-callout"><strong>Riêng tư theo tài khoản</strong><br>'
            'Mỗi tài khoản chỉ truy cập dữ liệu gắn với tài khoản đó. Mật khẩu được băm trước khi lưu.</div>',
            unsafe_allow_html=True,
        )

    with right:
        st.markdown("### Tài khoản của bạn")
        mode = st.radio(
            "Chọn thao tác",
            ["Đăng nhập", "Tạo tài khoản"],
            horizontal=True,
            key="email_auth_mode",
        )
        with st.form("email_password_auth_form", clear_on_submit=False):
            email = st.text_input("Email", key="email_auth_email", placeholder="name@example.com")
            password = st.text_input("Mật khẩu", type="password", key="email_auth_password")
            if mode == "Tạo tài khoản":
                display_name = st.text_input("Tên hiển thị", key="email_auth_display_name")
                submitted = st.form_submit_button("Tạo tài khoản", type="primary", use_container_width=True)
            else:
                display_name = ""
                submitted = st.form_submit_button("Đăng nhập", type="primary", use_container_width=True)

        if submitted:
            try:
                if mode == "Tạo tài khoản":
                    create_user(email, password, display_name)
                    st.success("Tạo tài khoản thành công. Hãy chuyển sang mục Đăng nhập để tiếp tục.")
                else:
                    user = authenticate_user(email, password)
                    if not user:
                        st.error("Email hoặc mật khẩu không chính xác. Nếu đây là hồ sơ dùng mã truy cập, hãy mở mục bên dưới.")
                    else:
                        activate_email_user(user)
            except Exception as exc:
                message = str(exc).lower()
                if "unique" in message or "already exists" in message or "constraint" in message:
                    st.error("Email này đã được đăng ký. Hãy đăng nhập bằng email đó.")
                else:
                    st.error(f"Không thể thực hiện thao tác: {exc}")

        st.caption("Mật khẩu tối thiểu 10 ký tự. Không chia sẻ mật khẩu với người khác.")
        with st.expander("Tôi đã có mã hồ sơ FINANCELIFE"):
            st.caption("Dành cho hồ sơ đã tạo bằng mã truy cập ở phiên bản trước.")
            with st.form("existing_profile_code_login"):
                profile_code = st.text_input("Mã hồ sơ", placeholder="FL-XXXX-XXXX-XXXX-XXXX")
                open_code = st.form_submit_button("Mở hồ sơ bằng mã", use_container_width=True)
            if open_code:
                try:
                    user = open_personal_profile(profile_code)
                    if user:
                        activate_email_user(user)
                    else:
                        st.error("Không tìm thấy hồ sơ. Vui lòng kiểm tra lại mã.")
                except Exception as exc:
                    st.error(f"Không thể mở hồ sơ: {exc}")


def _activate_profile(user, code=None):
    st.session_state.user_id = str(user["id"])
    st.session_state.display_name = (user.get("display_name") or "Người dùng FINANCELIFE").strip()
    st.session_state.authenticated = True
    st.session_state.current_page = "🏠 Dashboard"
    if code:
        st.session_state.profile_code_reveal = code
    else:
        # Never carry a newly issued code into a different existing profile.
        st.session_state.pop("profile_code_reveal", None)
    st.rerun()


def create_personal_profile(display_name):
    display_name = str(display_name or "").strip()
    if len(display_name) < 2:
        raise ValueError("Vui lòng nhập tên hồ sơ từ 2 ký tự trở lên.")
    code = generate_profile_code()
    lookup_key = profile_code_lookup_key(code)
    # password_hash remains populated only for compatibility with databases created
    # by earlier email/password versions. The new flow never authenticates with it.
    internal_hash = "PROFILE_ONLY$" + secrets.token_urlsafe(48)
    rows = db_insert("users", {
        "email": lookup_key,
        "password_hash": internal_hash,
        "display_name": display_name,
    })
    if not rows:
        raise RuntimeError("Không tạo được hồ sơ. Vui lòng thử lại.")
    return rows[0], code


def open_personal_profile(code):
    lookup_key = profile_code_lookup_key(code)
    user = db_execute(
        "SELECT id,display_name FROM users WHERE email=%s",
        [lookup_key], "one"
    )
    return user


def issue_new_profile_code(user_id):
    """Rotate the active profile code. The previous code stops working immediately."""
    code = generate_profile_code()
    lookup_key = profile_code_lookup_key(code)
    db_execute("UPDATE users SET email=%s WHERE id=%s", [lookup_key, str(user_id)])
    return code


def authenticate_legacy_user(email, password):
    """Only used once to move an old email/password account to a profile code."""
    normalized = str(email or "").strip().lower()
    user = db_execute(
        "SELECT id,email,password_hash,display_name FROM users WHERE email=%s",
        [normalized], "one"
    )
    if (not user or not user.get("password_hash")
            or str(user["password_hash"]).startswith("PROFILE_ONLY$")):
        return None
    try:
        valid = bcrypt.checkpw(str(password).encode("utf-8"), user["password_hash"].encode("utf-8"))
    except Exception:
        valid = False
    return user if valid else None


def migrate_legacy_account_to_profile(email, password):
    user = authenticate_legacy_user(email, password)
    if not user:
        raise ValueError("Email hoặc mật khẩu cũ không chính xác.")
    code = generate_profile_code()
    lookup_key = profile_code_lookup_key(code)
    internal_hash = "PROFILE_ONLY$" + secrets.token_urlsafe(48)
    db_execute(
        "UPDATE users SET email=%s,password_hash=%s WHERE id=%s",
        [lookup_key, internal_hash, user["id"]]
    )
    updated = db_execute(
        "SELECT id,display_name FROM users WHERE id=%s",
        [user["id"]], "one"
    )
    return updated, code

# =========================================================
# AUTOMATIC SQLITE DATABASE INITIALIZATION
# Tables are created/updated by app.py so the GitHub project needs only 3 files.
# =========================================================
SQLITE_SCHEMA_SQL = r"""

CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    display_name TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS profiles (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    display_name TEXT NOT NULL DEFAULT '',
    avatar_path TEXT,
    age_range TEXT,
    occupation TEXT,
    income_source TEXT,
    income_stability TEXT,
    dependents INTEGER NOT NULL DEFAULT 0,
    family_status TEXT NOT NULL DEFAULT 'Chưa khai báo',
    children_count INTEGER NOT NULL DEFAULT 0,
    family_support_monthly REAL NOT NULL DEFAULT 0,
    monthly_income REAL NOT NULL DEFAULT 0,
    fixed_expenses REAL NOT NULL DEFAULT 0,
    variable_budget REAL NOT NULL DEFAULT 0,
    monthly_debt_payment REAL NOT NULL DEFAULT 0,
    debt_balance REAL NOT NULL DEFAULT 0,
    savings_balance REAL NOT NULL DEFAULT 0,
    emergency_fund REAL NOT NULL DEFAULT 0,
    financial_priority TEXT,
    goal_horizon TEXT,
    risk_profile TEXT,
    profile_note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transactions (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('income','expense')),
    amount REAL NOT NULL DEFAULT 0 CHECK (amount >= 0),
    category TEXT NOT NULL DEFAULT 'Khác',
    transaction_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    note TEXT NOT NULL DEFAULT '',
    receipt_path TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS budgets (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    budget_month TEXT NOT NULL,
    category TEXT NOT NULL,
    planned_amount REAL NOT NULL DEFAULT 0 CHECK (planned_amount >= 0),
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, budget_month, category)
);

CREATE TABLE IF NOT EXISTS goals (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    goal_type TEXT NOT NULL DEFAULT 'Khác',
    target_amount REAL NOT NULL DEFAULT 0 CHECK (target_amount >= 0),
    saved_amount REAL NOT NULL DEFAULT 0 CHECK (saved_amount >= 0),
    due_date TEXT,
    image_path TEXT,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS freelancer_clients (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    contact TEXT NOT NULL DEFAULT '',
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS freelancer_projects (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    client_id TEXT REFERENCES freelancer_clients(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    project_value REAL NOT NULL DEFAULT 0 CHECK (project_value >= 0),
    paid_amount REAL NOT NULL DEFAULT 0 CHECK (paid_amount >= 0),
    deadline TEXT,
    status TEXT NOT NULL DEFAULT 'Mới',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS calendar_events (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    event_date TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Khác',
    amount REAL NOT NULL DEFAULT 0,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS saving_challenges (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    target_amount REAL NOT NULL DEFAULT 0 CHECK (target_amount >= 0),
    saved_amount REAL NOT NULL DEFAULT 0 CHECK (saved_amount >= 0),
    start_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    end_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Đang tham gia',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tool_records (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tool_key TEXT NOT NULL,
    title TEXT NOT NULL,
    payload TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS debt_accounts (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    lender TEXT NOT NULL DEFAULT '',
    original_amount REAL NOT NULL DEFAULT 0 CHECK (original_amount >= 0),
    current_balance REAL NOT NULL DEFAULT 0 CHECK (current_balance >= 0),
    annual_interest_rate REAL NOT NULL DEFAULT 0 CHECK (annual_interest_rate >= 0),
    monthly_payment REAL NOT NULL DEFAULT 0 CHECK (monthly_payment >= 0),
    due_day INTEGER NOT NULL DEFAULT 1,
    start_date TEXT,
    note TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Đang trả',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS financial_habits (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Quản lý tiền',
    target_per_week INTEGER NOT NULL DEFAULT 5,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS habit_logs (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    habit_id TEXT NOT NULL REFERENCES financial_habits(id) ON DELETE CASCADE,
    log_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    completed INTEGER NOT NULL DEFAULT 1,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, habit_id, log_date)
);

CREATE INDEX IF NOT EXISTS idx_debts_user ON debt_accounts(user_id);
CREATE INDEX IF NOT EXISTS idx_habits_user ON financial_habits(user_id);
CREATE INDEX IF NOT EXISTS idx_habit_logs_user_date ON habit_logs(user_id, log_date DESC);

CREATE INDEX IF NOT EXISTS idx_transactions_user_date ON transactions(user_id, transaction_date DESC);
CREATE INDEX IF NOT EXISTS idx_budgets_user_month ON budgets(user_id, budget_month);
CREATE INDEX IF NOT EXISTS idx_goals_user ON goals(user_id);
CREATE INDEX IF NOT EXISTS idx_clients_user ON freelancer_clients(user_id);
CREATE INDEX IF NOT EXISTS idx_projects_user ON freelancer_projects(user_id);
CREATE INDEX IF NOT EXISTS idx_calendar_user_date ON calendar_events(user_id, event_date);
CREATE INDEX IF NOT EXISTS idx_challenges_user ON saving_challenges(user_id);
CREATE INDEX IF NOT EXISTS idx_tool_records_user_created ON tool_records(user_id, created_at DESC);


"""


def initialize_database_schema():
    """Create all FINANCELIFE tables and indexes in Turso or local SQLite."""
    conn = db_connection()
    try:
        if not USE_TURSO:
            conn.execute("PRAGMA journal_mode = WAL")
        # The Turso HTTP driver exposes DB-API execute(), not sqlite3.executescript().
        # The schema contains ordinary CREATE TABLE/INDEX statements separated by semicolons.
        for statement in SQLITE_SCHEMA_SQL.split(";"):
            statement = statement.strip()
            if statement:
                conn.execute(statement)
        conn.commit()
        return True
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


def ensure_profile_family_columns():
    """Add family-context fields to older profile databases without losing existing data."""
    required_columns = {
        "family_status": "TEXT NOT NULL DEFAULT 'Chưa khai báo'",
        "children_count": "INTEGER NOT NULL DEFAULT 0",
        "family_support_monthly": "REAL NOT NULL DEFAULT 0",
    }
    try:
        rows = db_execute("PRAGMA table_info(profiles)", fetch="all")
        existing = {str(row.get("name")) for row in rows}
    except Exception:
        existing = set()
    for column, definition in required_columns.items():
        if column in existing:
            continue
        try:
            db_execute(f'ALTER TABLE profiles ADD COLUMN "{column}" {definition}')
        except Exception as exc:
            # Another app worker may have applied the migration concurrently.
            if "duplicate column" not in str(exc).lower() and "already exists" not in str(exc).lower():
                raise

def ensure_budgets_table():
    """Repair older databases where the budgets table was not created."""
    db_execute("""CREATE TABLE IF NOT EXISTS budgets (
        id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        budget_month TEXT NOT NULL,
        category TEXT NOT NULL,
        planned_amount REAL NOT NULL DEFAULT 0 CHECK (planned_amount >= 0),
        note TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE (user_id, budget_month, category)
    )""")
    db_execute("CREATE INDEX IF NOT EXISTS idx_budgets_user_month ON budgets(user_id, budget_month)")
    # A lightweight read verifies that the table exists before the app renders any page.
    db_execute("SELECT id, user_id, budget_month, category, planned_amount FROM budgets LIMIT 0", fetch="all")


@st.cache_resource(show_spinner=False)
def ensure_database_schema_once():
    """Create and verify database tables once per running Streamlit server."""
    initialize_database_schema()
    ensure_budgets_table()
    ensure_profile_family_columns()
    return True

# =========================================================
# PERSONAL PROFILE ACCESS (NO REGULAR EMAIL/PASSWORD LOGIN)
# =========================================================
def profile_access_screen():
    with st.container(key="profile_access_layout"):
        st.markdown("""
        <div class="profile-access-hero">
          <div class="eyebrow">SMART PERSONAL FINANCE • YOUR MONEY, YOUR PLAN</div>
          <h1>FINANCELIFE 3.2</h1>
          <p class="lead">Quản lý dòng tiền, xây dựng mục tiêu và đưa ra quyết định tài chính tốt hơn — tất cả trong một không gian cá nhân.</p>
          <div class="hero-bottom"><span class="hero-pill">✦ Theo dõi thu – chi</span><span class="hero-pill">↗ Phân tích dòng tiền</span><span class="hero-pill">◎ Lập kế hoạch cá nhân</span></div>
          <div class="coin one">₫</div><div class="coin two">↗</div><div class="coin three">+</div>
          <div class="sparkline"><svg viewBox="0 0 220 74" aria-hidden="true"><path d="M4 61 L29 52 L48 56 L72 35 L91 42 L116 23 L137 31 L162 13 L183 20 L214 3"/></svg></div>
        </div>
        """, unsafe_allow_html=True)
        left,right=st.columns([1.04,.96],gap="large")
        with left:
            st.markdown("""
            <div class="profile-intro-card"><h3>✨ Tài chính cá nhân, rõ ràng hơn mỗi ngày</h3>
            <div class="intro-item"><span class="intro-icon">💰</span><span><b>Ghi nhận thu nhập và chi tiêu</b><br>Biết tiền đến từ đâu và đang được sử dụng như thế nào.</span></div>
            <div class="intro-item"><span class="intro-icon">📊</span><span><b>Kiểm soát ngân sách</b><br>Theo dõi hạn mức và nhận biết danh mục có nguy cơ vượt chi.</span></div>
            <div class="intro-item"><span class="intro-icon">🎯</span><span><b>Tiến gần mục tiêu</b><br>Lập kế hoạch tiết kiệm, theo dõi tiến độ và ưu tiên mục tiêu.</span></div>
            <div class="intro-item"><span class="intro-icon">📈</span><span><b>Hiểu sức khỏe tài chính</b><br>Xem báo cáo, dự báo dòng tiền và nhận gợi ý điều chỉnh.</span></div></div>
            <div class="profile-info-note">🔐 <b>Riêng tư theo từng hồ sơ:</b> Không cần email hoặc mật khẩu. Mỗi hồ sơ có một mã truy cập riêng; hãy giữ mã này an toàn và không chia sẻ.</div>
            <div class="profile-small-note">Bắt đầu bằng cách tạo hồ sơ mới. FINANCELIFE sẽ cấp mã truy cập để bạn lưu lại và dùng cho những lần sau.</div>
            """,unsafe_allow_html=True)
        with right:
            st.markdown("### Bắt đầu sử dụng")
            st.caption("Chọn một thao tác bên dưới để tiếp tục.")
            mode=st.radio("Bạn muốn làm gì?",["Tạo hồ sơ mới","Mở hồ sơ đã có"],horizontal=True,key="profile_access_mode")
            if mode=="Tạo hồ sơ mới":
                with st.form("create_personal_profile_form"):
                    st.markdown("**Tạo không gian tài chính cá nhân**")
                    name=st.text_input("Tên hồ sơ",placeholder="Ví dụ: Nguyễn Minh Anh")
                    st.caption("Bạn có thể dùng tên thật hoặc tên gọi riêng.")
                    submitted=st.form_submit_button("✦  Tạo hồ sơ cá nhân",type="primary",use_container_width=True)
                if submitted:
                    try:
                        user,code=create_personal_profile(name)
                        _activate_profile(user,code)
                    except Exception as exc:
                        notify_error("Không tạo được hồ sơ",exc)
            else:
                with st.form("open_personal_profile_form"):
                    st.markdown("**Chào mừng bạn quay trở lại**")
                    code=st.text_input("Mã hồ sơ cá nhân",placeholder="Ví dụ: FL-ABCD-EFGH-JKLM-NPQR",help="Nhập mã thật được cấp khi tạo hồ sơ. Không nhập mã minh họa.")
                    submitted=st.form_submit_button("↗  Mở hồ sơ của tôi",type="primary",use_container_width=True)
                if submitted:
                    try:
                        user=open_personal_profile(code)
                        if user:_activate_profile(user)
                        else:st.error("Không tìm thấy hồ sơ. Hãy kiểm tra lại mã bạn đã nhập.")
                    except Exception as exc:st.error(str(exc))
            with st.expander("Tôi đã dùng FINANCELIFE phiên bản email/mật khẩu trước đây"):
                st.caption("Chuyển tài khoản cũ sang mã hồ sơ. Thực hiện một lần; dữ liệu cũ sẽ được giữ theo quy trình chuyển đổi.")
                with st.form("legacy_account_migration_form"):
                    old_email=st.text_input("Email tài khoản cũ",key="legacy_email")
                    old_password=st.text_input("Mật khẩu cũ",type="password",key="legacy_password")
                    migrate=st.form_submit_button("Chuyển tài khoản cũ sang mã hồ sơ",use_container_width=True)
                if migrate:
                    try:
                        user,code=migrate_legacy_account_to_profile(old_email,old_password)
                        _activate_profile(user,code)
                    except Exception as exc:st.error(str(exc))
            st.markdown('<div class="profile-small-note">💡 <b>Mẹo:</b> Sau khi tạo hồ sơ, hãy sao chép mã được cấp và lưu ở nơi an toàn. Nếu đang ở trong hồ sơ nhưng mất mã, bạn có thể cấp lại mã trong thanh bên.</div>',unsafe_allow_html=True)


# Initialize the database without hiding the authentication screen on failure.
# The login/register UI is always rendered for unauthenticated visitors.
DB_INIT_ERROR = None
try:
    ensure_database_schema_once()
    db_execute("SELECT 1 AS ok", fetch="one")
except Exception as e:
    DB_INIT_ERROR = e

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# LOGIN ENTRY POINT: this is the only entry to private pages for signed-out users.
if not st.session_state.authenticated:
    if DB_INIT_ERROR is not None:
        st.markdown(
            """
            <div class="fl-callout" style="border-left:4px solid #E4A36C;background:rgba(74,43,36,.72)">
              <strong>FINANCELIFE chưa kết nối được cơ sở dữ liệu</strong><br>
              Màn hình đăng nhập vẫn hoạt động, nhưng đăng nhập/đăng ký cần Turso kết nối thành công.
              Hãy kiểm tra Secrets của ứng dụng trước khi thử lại.
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("Chi tiết lỗi kết nối database", expanded=False):
            if USE_TURSO:
                st.markdown(
                    "- Kiểm tra `TURSO_DATABASE_URL` và `TURSO_AUTH_TOKEN` trong Streamlit Cloud → Settings → Secrets.\n"
                    "- URL cần bắt đầu bằng `libsql://`; kiểm tra token còn hiệu lực và database đang hoạt động."
                )
            elif TURSO_CONFIG_INCOMPLETE:
                st.markdown("Cần khai báo đồng thời `TURSO_DATABASE_URL` và `TURSO_AUTH_TOKEN`.")
            else:
                st.markdown(
                    "Ứng dụng hiện dùng SQLite cục bộ. Trên Streamlit Community Cloud, "
                    "SQLite cục bộ không bảo đảm dữ liệu bền vững sau khi khởi động lại."
                )
            st.code(f"{type(DB_INIT_ERROR).__name__}: {DB_INIT_ERROR}")
        if st.button("Thử kết nối database lại", key="retry_db_before_login", use_container_width=True):
            st.rerun()

    auth_screen()
    st.stop()

# A signed-in session must have a live database connection before private data is loaded.
if DB_INIT_ERROR is not None:
    st.error("Không thể truy cập dữ liệu tài khoản vì database đang mất kết nối.")
    st.code(f"{type(DB_INIT_ERROR).__name__}: {DB_INIT_ERROR}")
    if st.button("Thử lại kết nối", key="retry_db_signed_in"):
        st.rerun()
    st.stop()

# Confirm that the profile still exists before loading private data.
try:
    current_user = db_execute(
        "SELECT id,display_name FROM users WHERE id=%s",
        [st.session_state.user_id], "one"
    )
    if not current_user:
        st.session_state.authenticated = False
        st.rerun()
    st.session_state.display_name = current_user.get("display_name") or st.session_state.get("display_name") or "Người dùng FINANCELIFE"
except Exception as exc:
    st.session_state.authenticated = False
    st.warning("Không mở được hồ sơ hiện tại. Vui lòng nhập lại mã hồ sơ.")
    st.caption(f"Chi tiết kỹ thuật: {type(exc).__name__}: {exc}")
    if st.button("Quay lại màn hình hồ sơ"):
        st.rerun()
    st.stop()

# =========================================================
# PERSONAL NAVIGATION – vertical button menu like the reference image
# =========================================================
NAV_GROUPS = [
    ("QUẢN LÝ THU CHI", [
        ("⚡  Nhập giao dịch nhanh", "⚡ Smart Transaction Input"),
        ("＋  Ghi nhận thu nhập", "💰 Ghi nhận thu nhập"),
        ("－  Ghi nhận chi tiêu", "🧾 Ghi nhận chi tiêu"),
        ("▤  Lịch sử thu – chi", "📚 Lịch sử thu – chi"),
        ("↻  Thu chi định kỳ", "🔁 Thu chi định kỳ"),
    ]),
    ("KẾ HOẠCH TÀI CHÍNH", [
        ("✦  Kế hoạch tổng hợp", "🧭 Kế hoạch tài chính tổng hợp"),
        ("▦  Ngân sách cá nhân", "📊 Ngân sách cá nhân"),
        ("◎  Mục tiêu tiết kiệm", "🌈 Dream Goals"),
        ("🎯  Ưu tiên mục tiêu", "🎯 Goal Priority Planner"),
        ("▣  Quản lý khoản nợ", "💳 Debt Manager"),
        ("◉  Quỹ dự phòng & tài sản ròng", "🛟 Quỹ dự phòng & tài sản ròng"),
        ("▣  Lịch tài chính", "📅 Financial Calendar"),
        ("♧  Thử thách tiết kiệm", "🏆 Saving Challenge"),
        ("✓  Thói quen tài chính", "🔥 Financial Habits"),
    ]),
    ("PHÂN TÍCH & BÁO CÁO", [
        ("🔔  Trung tâm cảnh báo", "🔔 Financial Alert Center"),
        ("🗓️  Đánh giá tháng", "🗓️ Monthly Auto Review"),
        ("◈  Sức khỏe tài chính", "💠 Financial Health Score"),
        ("⌁  Dự báo dòng tiền", "🔮 Cashflow Forecast"),
        ("▤  Báo cáo hàng tháng", "📑 Monthly Report"),
        ("⌁  Phân tích tài chính", "🤖 Phân tích tình hình tài chính"),
        ("◉  Mô phỏng What-if", "🧪 What-if Simulator"),
    ]),
    ("CÔNG CỤ CHUYÊN BIỆT", [
        ("▣  Công việc Freelancer", "💼 Freelancer Workspace"),
        ("∑  Tổng quan 7 công cụ", "— 7 CÔNG CỤ TÀI CHÍNH —"),
        ("◷  Tính giá dịch vụ", "⏱️ Rate Calculator"),
        ("▤  Ước tính thuế cá nhân", "🧾 Thuế TNCN Freelancer"),
        ("⇄  Phân bổ thu nhập", "🫙 Chia dòng tiền"),
        ("▧  Báo giá & Invoice", "📄 Báo giá & Invoice"),
        ("％  Quy tắc 50/30/20", "⚖️ Personal Budget Split"),
        ("▱  Dự trù chi phí", "🎯 Personal Expense Plan"),
        ("↗  Tính tiền tiết kiệm", "🌱 Goal Savings Calculator"),
    ]),
    ("CÁ NHÂN & HỖ TRỢ", [
        ("◉  Hồ sơ tài chính cá nhân", "👤 Hồ sơ tài chính cá nhân"),
        ("✧  Trợ lý tài chính", "💬 Trợ lý tài chính"),
        ("？  Hướng dẫn sử dụng", "📘 Giới thiệu & Hướng dẫn"),
    ]),
]

with st.sidebar:
    st.markdown("## 💸 FINANCELIFE 3.2")
    st.markdown('<div class="nav-kicker">QUẢN LÝ TÀI CHÍNH CÁ NHÂN</div>', unsafe_allow_html=True)
    st.caption(f"Xin chào, {st.session_state.get('display_name') or 'bạn'}")
    selected_page = st.session_state.get("current_page", "🏠 Dashboard")
    page = selected_page

    # Keep the two most frequent destinations visible; put less frequent pages in compact groups.
    if st.button("⌂  Trang chủ", key="nav_home", type="primary" if page == "🏠 Dashboard" else "secondary", use_container_width=True):
        st.session_state.current_page = "🏠 Dashboard"
        st.rerun()
    # Giao dịch nhanh chỉ xuất hiện một lần trong nhóm QUẢN LÝ THU CHI bên dưới.

    group_for_page = {target: title for title, items in NAV_GROUPS for _, target in items}
    active_group = group_for_page.get(page)
    for group_title, items in NAV_GROUPS:
        with st.expander(group_title, expanded=(active_group == group_title)):
            for label, target in items:
                if st.button(
                    label,
                    key="nav_" + re.sub(r"[^a-zA-Z0-9]+", "_", target),
                    type="primary" if page == target else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.current_page = target
                    st.rerun()

    st.divider()
    with st.expander("Tài khoản & bảo mật", expanded=False):
        st.caption("Mỗi mã hồ sơ chỉ mở dữ liệu tài chính riêng của hồ sơ đó. Hãy giữ mã ở nơi an toàn.")
        if st.button("⇄  Đổi hồ sơ", key="switch_profile", use_container_width=True):
            for key in ["authenticated", "user_id", "display_name", "current_page", "profile_code_reveal"]:
                st.session_state.pop(key, None)
            st.rerun()
        st.caption("Mã hồ sơ là chìa khóa truy cập. Nếu cần, bạn có thể cấp lại mã; mã cũ sẽ ngừng hoạt động.")
        if st.button("Cấp lại mã hồ sơ", key="rotate_profile_code", use_container_width=True):
            try:
                st.session_state.profile_code_reveal = issue_new_profile_code(st.session_state.user_id)
                st.rerun()
            except Exception as exc:
                st.error(f"Không cấp lại được mã: {exc}")

uid = st.session_state.user_id
try:
    active_profile = load_active_profile(uid)
except Exception as exc:
    active_profile = {}
    st.warning(f"Chưa tải được thông tin hồ sơ: {type(exc).__name__}: {exc}")
profile_income = safe_float(active_profile.get("monthly_income"))
profile_fixed_expenses = safe_float(active_profile.get("fixed_expenses"))
profile_variable_budget = safe_float(active_profile.get("variable_budget"))
profile_savings = safe_float(active_profile.get("savings_balance"))
profile_updated_key = str(active_profile.get("updated_at") or "not-updated").replace(" ", "_").replace(":", "-")

# Display the generated code prominently. The code is created when a profile is created,
# not by the user typing a code of their own.
if st.session_state.get("profile_code_reveal"):
    with st.container(border=True):
        st.success("Hồ sơ đã được tạo/cấp lại mã thành công. Đây là mã bạn dùng để mở hồ sơ trong những lần tiếp theo:")
        st.code(st.session_state.profile_code_reveal, language=None)
        st.warning("Hãy sao chép và lưu mã này ở nơi an toàn. Nếu mất mã, bạn có thể cấp mã mới ở thanh bên; mã cũ sẽ ngừng hoạt động.")
        if st.button("Tôi đã lưu mã hồ sơ", type="primary", key="confirm_profile_code_saved"):
            st.session_state.pop("profile_code_reveal", None)
            st.rerun()

# Compact global context: keep the page focused and make details available on demand.
st.caption(f"FINANCELIFE 3.2  ·  Xin chào {st.session_state.get('display_name') or 'bạn'}")
if active_profile:
    with st.expander("Thông tin hồ sơ đang sử dụng · Xem khi cần", expanded=False):
        st.caption(f"Hồ sơ: {active_profile.get('display_name') or st.session_state.get('display_name')}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Thu nhập bình quân", money(profile_income))
        c2.metric("Chi phí cố định", money(profile_fixed_expenses))
        c3.metric("Ngân sách linh hoạt", money(profile_variable_budget))
        st.caption("Đây là số liệu ước tính trong hồ sơ. Báo cáo thực tế chỉ tính các giao dịch bạn đã lưu, tránh cộng trùng.")
else:
    st.warning("Bạn chưa khai báo hồ sơ nền. Hãy hoàn thành Hồ sơ tài chính cá nhân để các công cụ có thể tự điền dữ liệu phù hợp.")

PAGE_GUIDES = {
    "🏠 Dashboard": ("Hệ thống tự lấy giao dịch, ngân sách và mục tiêu đã lưu; không cần nhập lại ở trang này.", "Hiển thị riêng số liệu thực tế từ giao dịch và số liệu ước tính từ hồ sơ để tránh nhầm lẫn."),
    "⚡ Smart Transaction Input": ("Chọn mẫu giao dịch, nhập số tiền và ngày phát sinh; có thể sửa danh mục trước khi lưu.", "Tự gợi ý tên và danh mục để ghi nhận thu chi nhanh hơn; dữ liệu chỉ được lưu khi bạn xác nhận."),
    "🔔 Financial Alert Center": ("Không cần nhập lại dữ liệu; hệ thống đọc ngân sách, khoản nợ và hồ sơ hiện tại.", "Tập trung cảnh báo vượt ngân sách, khoản nợ sắp đến hạn và quỹ dự phòng còn thiếu."),
    "🎯 Goal Priority Planner": ("Các mục tiêu đã lưu, thời hạn, số tiền cần đạt và khả năng dòng tiền.", "Xếp thứ tự mục tiêu theo độ cấp thiết, tiến độ và khả năng thực hiện; bạn vẫn có quyền quyết định."),
    "🗓️ Monthly Auto Review": ("Giao dịch và ngân sách của tháng hiện tại và tháng trước.", "Tự tổng kết thu chi, so sánh biến động và đưa ra một số hành động thực tế cho tháng tới."),
    "🧭 Kế hoạch tài chính tổng hợp": ("Dùng hồ sơ, giao dịch, ngân sách, khoản nợ và mục tiêu đã lưu.", "Một kế hoạch tháng gồm dòng tiền dự kiến, ngân sách gợi ý, quỹ dự phòng, mục tiêu tiết kiệm và việc cần ưu tiên."),
    "🛟 Quỹ dự phòng & tài sản ròng": ("Khai báo tài sản, tiền mặt/tiền gửi, khoản đầu tư và nghĩa vụ nợ.", "Tổng tài sản, tổng nợ, tài sản ròng và số tháng quỹ dự phòng có thể trang trải chi phí thiết yếu."),
    "🔁 Thu chi định kỳ": ("Khai báo khoản lương, tiền thuê, hóa đơn, học phí hoặc khoản trả nợ lặp lại.", "Lịch thu chi dự kiến; bạn xác nhận từng khoản để tạo giao dịch thực tế, tránh ghi trùng."),
    "👤 Hồ sơ tài chính cá nhân": ("Khai báo một lần các mức bình quân, tình trạng gia đình, số con, người phụ thuộc và khoản hỗ trợ gia đình nếu có.", "Tự điền dữ liệu nền cho các công cụ và phân tích nghĩa vụ tài chính cá nhân phù hợp với hoàn cảnh gia đình."),
    "💰 Ghi nhận thu nhập": ("Tên khoản thu, số tiền, nguồn thu và ngày nhận.", "Tổng thu theo tháng, theo nguồn thu và dòng tiền cá nhân."),
    "🧾 Ghi nhận chi tiêu": ("Tên khoản chi, số tiền, danh mục và ngày chi.", "Tổng chi theo tháng, theo danh mục và mức sử dụng ngân sách."),
    "📚 Lịch sử thu – chi": ("Khoảng thời gian, loại giao dịch hoặc danh mục muốn xem.", "Danh sách giao dịch và tổng thu – chi theo bộ lọc."),
    "📊 Ngân sách cá nhân": ("Không cần nhập lại thu nhập. Hệ thống lấy dữ liệu hồ sơ để gợi ý hạn mức cho các danh mục.", "So sánh chi tiêu thực tế với ngân sách bạn xác nhận hoặc chỉnh sửa."),
    "🌈 Dream Goals": ("Tên mục tiêu, số tiền cần đạt, số tiền đã có và ngày dự kiến.", "Tỷ lệ hoàn thành, số tiền còn thiếu và mức tiết kiệm cần đạt."),
    "📅 Financial Calendar": ("Ngày đến hạn, loại sự kiện, số tiền và ghi chú.", "Danh sách việc tài chính sắp tới để bạn chủ động chuẩn bị."),
    "🏆 Saving Challenge": ("Tên thử thách, số tiền mục tiêu và thời gian thực hiện.", "Tiến độ thực hiện thử thách tiết kiệm."),
    "💼 Freelancer Workspace": ("Khách hàng, dự án, giá trị công việc và khoản đã nhận.", "Tổng giá trị dự án, doanh thu đã nhận và khoản còn phải thu."),
    "💠 Financial Health Score": ("Hồ sơ, thu nhập, giao dịch, khoản nợ và quỹ dự phòng.", "Điểm sức khỏe tài chính 0–100 cùng các thành phần và lý do ảnh hưởng."),
    "🔮 Cashflow Forecast": ("Thu nhập, chi tiêu, khoản nợ và dữ liệu giao dịch gần đây.", "Dự báo dòng tiền 6 tháng theo xu hướng hoặc dữ liệu nền, có ghi rõ giả định."),
    "💳 Debt Manager": ("Tên khoản nợ, dư nợ hiện tại, lãi suất, khoản trả và ngày đến hạn.", "Tổng dư nợ, nghĩa vụ trả hàng tháng và ước tính thời gian trả nợ."),
    "📑 Monthly Report": ("Tháng báo cáo và các giao dịch đã ghi nhận.", "Bản tổng kết thu, chi, số dư, danh mục chi tiêu và tiến độ ngân sách."),
    "🧪 What-if Simulator": ("Các giả định thay đổi thu nhập, chi tiêu và khoản trả nợ.", "Mô phỏng dòng tiền còn lại theo các kịch bản, không thay đổi dữ liệu thật."),
    "🔥 Financial Habits": ("Thói quen tài chính và ngày bạn hoàn thành.", "Chuỗi ngày, tỷ lệ hoàn thành tuần và tiến độ xây dựng thói quen."),
    "🤖 Phân tích tình hình tài chính": ("Hồ sơ, thu nhập, chi tiêu, ngân sách, nợ, tiết kiệm và thông tin gia đình.", "Tỷ lệ chi tiêu, thặng dư ước tính, quỹ dự phòng và gợi ý hành động theo quy tắc."),
    "💬 Trợ lý tài chính": ("Câu hỏi của bạn về thu nhập, chi tiêu, ngân sách, tiết kiệm, nợ hoặc nghĩa vụ gia đình.", "Phân tích theo quy tắc có sẵn từ dữ liệu của hồ sơ đang mở; không cần API key và không gửi dữ liệu ra dịch vụ AI bên ngoài."),
    "⏱️ Rate Calculator": ("Thu nhập mong muốn, số giờ làm việc, chi phí và ngày làm việc.", "Giá dịch vụ gợi ý theo giờ, ngày và dự án."),
    "🧾 Thuế TNCN Freelancer": ("Doanh thu, khoản giảm trừ và các giả định cần thiết.", "Số thuế ước tính và thu nhập còn lại theo dữ liệu nhập."),
    "🫙 Chia dòng tiền": ("Số tiền nhận được và tỷ lệ hoặc số tiền muốn phân bổ.", "Số tiền dành cho từng quỹ cá nhân."),
    "📄 Báo giá & Invoice": ("Tên dịch vụ, số lượng, đơn giá và thuế (nếu có).", "Thành tiền và tổng giá trị báo giá."),
    "⚖️ Personal Budget Split": ("Tổng thu nhập cá nhân trong kỳ.", "Số tiền tham khảo theo nhóm nhu cầu, mong muốn và tiết kiệm/trả nợ."),
    "🎯 Personal Expense Plan": ("Danh sách khoản chi dự kiến và mức dự phòng.", "Tổng chi phí ước tính cho kế hoạch."),
    "🌱 Goal Savings Calculator": ("Số tiền mục tiêu, số tiền hiện có và thời gian còn lại.", "Số tiền cần tiết kiệm mỗi tháng để đạt mục tiêu."),
    "— 7 CÔNG CỤ TÀI CHÍNH —": ("Chọn công cụ phù hợp và nhập các thông tin được yêu cầu.", "Kết quả tính toán theo công thức của từng công cụ."),
    "📘 Giới thiệu & Hướng dẫn": ("Không cần nhập dữ liệu.", "Xem cách sử dụng, quy trình tính toán và ý nghĩa từng mục."),
}
if page in PAGE_GUIDES and page != "📘 Giới thiệu & Hướng dẫn":
    guide_input, guide_result = PAGE_GUIDES[page]
    st.markdown(
        f'<div class="page-guide"><div class="guide-label">Bạn khai báo</div><div>{guide_input}</div>'
        f'<div class="guide-label" style="margin-top:9px">FINANCELIFE tính toán</div><div><strong>{guide_result}</strong></div></div>',
        unsafe_allow_html=True,
    )

# =========================================================
# GIỚI THIỆU VÀ HƯỚNG DẪN SỬ DỤNG
# =========================================================
if page == "📘 Giới thiệu & Hướng dẫn":
    heading("FINANCELIFE là gì?", "Ứng dụng giúp mỗi người tự ghi chép và hiểu rõ tình hình tài chính của chính mình.")
    st.markdown("### 1. Mục tiêu của ứng dụng")
    st.write("FINANCELIFE là sổ quản lý tài chính cá nhân. Mỗi người tạo một hồ sơ cá nhân bằng mã hồ sơ riêng, tự nhập các khoản thu nhập, chi tiêu, ngân sách, khoản nợ và mục tiêu tiết kiệm. Hệ thống chỉ lấy dữ liệu của hồ sơ đang mở để tính toán và đưa ra kết quả tương ứng.")

    st.markdown("### 2. Bạn cần nhập những thông tin nào?")
    input_sections = [
        ["Hồ sơ cá nhân", "Nghề nghiệp, thu nhập, chi phí, nợ, tiết kiệm, tình trạng gia đình, số con, người phụ thuộc và khoản hỗ trợ gia đình nếu có."],
        ["Thu nhập", "Mỗi khoản tiền nhận được: lương, làm thêm, kinh doanh, freelance hoặc nguồn thu khác."],
        ["Chi tiêu", "Mỗi khoản tiền đã sử dụng: ăn uống, nhà ở, đi lại, học tập, mua sắm, giải trí và các khoản khác."],
        ["Ngân sách", "Số tiền tối đa bạn dự định chi trong tháng cho từng danh mục."],
        ["Mục tiêu tiết kiệm cá nhân", "Tên mục tiêu, số tiền cần có, số tiền đã dành dụm và thời hạn mong muốn."],
        ["Công việc cá nhân", "Thông tin khách hàng, dự án, giá trị công việc và số tiền đã nhận nếu bạn làm Freelancer."],
        ["Chatbox trợ lý tài chính", "Câu hỏi của bạn; app đối chiếu với dữ liệu hồ sơ bằng các quy tắc lập trình sẵn và không gửi dữ liệu ra dịch vụ AI bên ngoài."],
    ]
    st.table(pd.DataFrame(input_sections, columns=["Phân mục", "Thông tin người dùng tự nhập"]))

    st.markdown("### 3. Hệ thống đưa ra kết quả như thế nào?")
    result_sections = [
        ["Tổng quan tháng", "Tổng thu nhập, tổng chi tiêu, số tiền còn lại và tiến độ mục tiêu."],
        ["Theo dõi ngân sách", "So sánh ngân sách bạn đặt ra với số tiền đã chi thực tế ở từng danh mục."],
        ["Phân tích cá nhân", "Tính tỷ lệ chi tiêu, thặng dư ước tính, quỹ dự phòng và chỉ ra danh mục chi lớn."],
        ["Gợi ý hành động", "Đưa ra gợi ý dựa trên thu nhập, chi tiêu, khoản nợ, tình trạng gia đình, số người phụ thuộc, quỹ dự phòng và mục tiêu."],
        ["Chatbox trợ lý tài chính", "Giải thích số liệu và trả lời các câu hỏi phổ biến bằng tiếng Việt dựa trên công thức và quy tắc tích hợp trong app."],
    ]
    st.table(pd.DataFrame(result_sections, columns=["Kết quả", "Cách hệ thống sử dụng dữ liệu"]))

    st.markdown("### 4. Quy trình sử dụng đơn giản")
    steps = [
        ("Bước 1 – Tạo hồ sơ", "Tạo hồ sơ cá nhân và lưu lại mã hồ sơ được cấp."),
        ("Bước 2 – Khai báo hồ sơ", "Nhập tình hình tài chính, tình trạng gia đình, người phụ thuộc và khoản hỗ trợ gia đình nếu có."),
        ("Bước 3 – Ghi chép mỗi ngày", "Thêm khoản thu nhập và chi tiêu ngay khi phát sinh."),
        ("Bước 4 – Lập kế hoạch", "Đặt ngân sách tháng và mục tiêu tiết kiệm."),
        ("Bước 5 – Xem kết quả", "Mở Tổng quan hoặc Phân tích tài chính để xem báo cáo được tính từ dữ liệu đã nhập."),
        ("Bước 6 – Hỏi trợ lý tài chính", "Mở Chatbox trợ lý tài chính và đặt câu hỏi về số liệu đã khai báo; dữ liệu được xử lý trong ứng dụng, không cần API key."),
    ]
    for title, detail in steps:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(detail)

    st.markdown("### 5. Dữ liệu cá nhân được tách như thế nào?")
    st.info("Ví dụ: hồ sơ A chỉ nhìn thấy giao dịch, ngân sách và mục tiêu do A nhập. Hồ sơ B chỉ nhìn thấy dữ liệu do B nhập. Khi mở hồ sơ, hệ thống lấy user_id tương ứng để lọc dữ liệu trước khi hiển thị hoặc tính toán.")
    st.caption("Luồng xử lý: Người dùng nhập dữ liệu → Streamlit nhận dữ liệu → Python tính toán theo user_id → Turso lưu trữ → FINANCELIFE hiển thị kết quả riêng cho hồ sơ đó.")

    st.markdown("### 6. Công nghệ sử dụng")
    tech = [
        ["Streamlit", "Xây dựng giao diện web và biểu mẫu nhập liệu."],
        ["Python", "Kiểm tra dữ liệu và thực hiện công thức tính toán."],
        ["Pandas", "Tổng hợp thu nhập, chi tiêu và ngân sách."],
        ["Plotly", "Trực quan hóa kết quả bằng biểu đồ."],
        [
            "Turso Cloud" if USE_TURSO else "SQLite cục bộ",
            "Lưu trữ trực tuyến dữ liệu riêng của từng hồ sơ cá nhân."
            if USE_TURSO else
            "Lưu dữ liệu trong tệp SQLite của môi trường đang chạy; độ bền dữ liệu phụ thuộc nền tảng triển khai.",
        ],
        ["Bộ quy tắc Python", "Phân loại câu hỏi phổ biến và tạo phản hồi dựa trên dữ liệu tài chính của hồ sơ đang mở; không cần API key."],
        ["Mã hồ sơ", "Mã truy cập ngẫu nhiên; cơ sở dữ liệu chỉ lưu khóa tra cứu đã băm."],
    ]
    st.table(pd.DataFrame(tech, columns=["Công nghệ", "Vai trò"]))

    st.markdown("### 7. Đoạn giới thiệu để trình bày với giảng viên")
    storage_description = (
        "Dữ liệu được lưu trong Turso Cloud và phân tách theo từng hồ sơ."
        if USE_TURSO else
        "Dữ liệu hiện được lưu trong SQLite cục bộ của môi trường đang chạy; hãy cấu hình Turso Cloud nếu cần lưu bền vững trên Streamlit Community Cloud."
    )
    st.info("FINANCELIFE là ứng dụng quản lý tài chính cá nhân được xây dựng bằng Python và Streamlit. Mỗi người tạo hồ sơ riêng bằng mã truy cập và tự nhập hồ sơ, thu nhập, chi tiêu, ngân sách và mục tiêu tiết kiệm. Dựa trên dữ liệu của hồ sơ đang mở, hệ thống tự động tổng hợp thu – chi, so sánh ngân sách với chi tiêu thực tế, tính số tiền còn lại và đưa ra nhận xét tài chính. " + storage_description + " Mỗi hồ sơ chỉ xem được dữ liệu của chính mình.")
    st.caption("Cả mục Phân tích tài chính và Chatbox trợ lý tài chính đều xử lý dữ liệu bằng công thức/quy tắc Python tích hợp sẵn. Chatbox không phải mô hình AI tạo sinh, không cần API key và không gửi dữ liệu ra dịch vụ bên ngoài.")

# =========================================================
# PERSONAL FINANCIAL PLAN + EMERGENCY FUND/NET WORTH + RECURRING ITEMS
# =========================================================
if page == "🧭 Kế hoạch tài chính tổng hợp":
    heading("Kế hoạch tài chính của tôi", "Một trang tổng hợp từ hồ sơ và dữ liệu đã nhập. Đây là kế hoạch tham khảo, có thể điều chỉnh theo thực tế.")
    tx = db_select("transactions", order=("transaction_date", True), limit=2000)
    debts = db_select("debt_accounts", limit=300)
    goals = db_select("goals", limit=300)
    month = date.today().strftime("%Y-%m")
    mtx = [x for x in tx if str(x.get("transaction_date", "")).startswith(month)]
    actual_income = sum(safe_float(x.get("amount")) for x in mtx if x.get("kind") == "income")
    actual_expense = sum(safe_float(x.get("amount")) for x in mtx if x.get("kind") == "expense")
    baseline_income = profile_income
    baseline_cost = profile_fixed_expenses + profile_variable_budget + safe_float(active_profile.get("family_support_monthly"))
    debt_monthly = sum(safe_float(x.get("monthly_payment")) for x in debts) or safe_float(active_profile.get("monthly_debt_payment"))
    planned_surplus = baseline_income - baseline_cost - debt_monthly
    st.markdown("#### 1. Bức tranh tài chính từ hồ sơ")
    metrics([("Thu nhập nền/tháng", money(baseline_income), "Mức bình quân khai báo"), ("Chi phí & hỗ trợ", money(baseline_cost), "Mức dự kiến từ hồ sơ"), ("Trả nợ/tháng", money(debt_monthly), "Từ danh sách nợ hoặc hồ sơ"), ("Dư địa dự kiến", money(planned_surplus), "Thu nhập trừ chi phí và trả nợ")])
    st.markdown("#### 2. Kết quả thực tế trong tháng")
    metrics([("Thu đã ghi", money(actual_income), "Giao dịch thực tế"), ("Chi đã ghi", money(actual_expense), "Giao dịch thực tế"), ("Dòng tiền thực tế", money(actual_income-actual_expense), "Không cộng số ước tính từ hồ sơ")])
    if baseline_income <= 0:
        st.warning("Hãy hoàn thành hồ sơ và khai báo thu nhập để tạo kế hoạch cá nhân.")
    else:
        essentials = profile_fixed_expenses + safe_float(active_profile.get("family_support_monthly")) + debt_monthly
        flexible = profile_variable_budget
        reserve_target = essentials * 3
        reserve_now = safe_float(active_profile.get("emergency_fund"))
        saving_capacity = max(0, planned_surplus)
        st.markdown("#### 3. Kế hoạch đề xuất tháng này")
        plan_rows = [
            {"Hạng mục":"Chi phí thiết yếu + hỗ trợ gia đình + trả nợ", "Số tiền/tháng":essentials, "Căn cứ":"Hồ sơ và khoản nợ"},
            {"Hạng mục":"Chi linh hoạt", "Số tiền/tháng":flexible, "Căn cứ":"Ngân sách linh hoạt đã khai báo"},
            {"Hạng mục":"Tiết kiệm / mục tiêu", "Số tiền/tháng":saving_capacity, "Căn cứ":"Phần dư dự kiến, cần xác nhận theo dòng tiền thực tế"},
        ]
        st.dataframe(pd.DataFrame(plan_rows).style.format({"Số tiền/tháng":"{:,.0f} đ"}), use_container_width=True, hide_index=True)
        st.markdown("#### 4. Việc nên ưu tiên")
        actions=[]
        if planned_surplus < 0: actions.append("Rà soát chi phí và nghĩa vụ nợ vì ngân sách dự kiến đang âm.")
        if reserve_target > 0 and reserve_now < reserve_target: actions.append(f"Tăng dần quỹ dự phòng hướng tới {money(reserve_target)} (mốc tham khảo 3 tháng chi phí thiết yếu).")
        if not goals: actions.append("Tạo ít nhất một mục tiêu tiết kiệm có số tiền và thời hạn cụ thể.")
        if len(mtx) < 5: actions.append("Ghi nhận giao dịch thường xuyên để các báo cáo phản ánh sát thực tế hơn.")
        if not actions: actions.append("Duy trì ngân sách hiện tại và kiểm tra chênh lệch thực tế vào cuối tháng.")
        for i,a in enumerate(actions,1): st.write(f"{i}. {a}")
        st.caption("Kế hoạch được tạo từ dữ liệu hiện có; không tự tạo giao dịch và không tự chuyển tiền. Hãy điều chỉnh các giả định trước khi áp dụng.")
        if st.button("Lưu bản kế hoạch tháng", key="save_integrated_plan"):
            save_tool_record("integrated_monthly_plan", f"Kế hoạch {month}", {"month":month,"baseline_income":baseline_income,"baseline_cost":baseline_cost,"debt_monthly":debt_monthly,"planned_surplus":planned_surplus,"actions":actions})
            st.success("Đã lưu bản kế hoạch vào hồ sơ của bạn.")

elif page == "🛟 Quỹ dự phòng & tài sản ròng":
    heading("Quỹ dự phòng & tài sản ròng", "Theo dõi số tiền dự phòng và bức tranh tài sản trừ nợ. Các số liệu ở đây là do bạn khai báo.")
    assets = db_select("tool_records", filters=[("eq",("tool_key","net_worth_snapshot"))], order=("created_at",True), limit=1)
    latest = assets[0].get("payload",{}) if assets else {}
    c1,c2=st.columns(2)
    with c1:
        cash=st.number_input("Tiền mặt và tiền gửi (VNĐ)",min_value=0.0,value=safe_float(latest.get("cash",profile_savings)),step=500000.0)
        investments=st.number_input("Đầu tư/tài sản tài chính (VNĐ)",min_value=0.0,value=safe_float(latest.get("investments",0)),step=500000.0)
        other_assets=st.number_input("Tài sản khác (VNĐ)",min_value=0.0,value=safe_float(latest.get("other_assets",0)),step=500000.0)
    with c2:
        other_debts=st.number_input("Khoản nợ khác chưa khai báo (VNĐ)",min_value=0.0,value=safe_float(latest.get("other_debts",0)),step=500000.0)
        essential_monthly=st.number_input("Chi phí thiết yếu/tháng (VNĐ)",min_value=0.0,value=max(0.0,profile_fixed_expenses+safe_float(active_profile.get("family_support_monthly"))),step=250000.0)
        reserve=st.number_input("Quỹ dự phòng hiện có (VNĐ)",min_value=0.0,value=safe_float(active_profile.get("emergency_fund")),step=500000.0)
    debt_rows=db_select("debt_accounts",limit=300)
    debt_total=sum(safe_float(x.get("current_balance")) for x in debt_rows)+safe_float(active_profile.get("debt_balance"))+other_debts
    # Avoid double-counting profile debt if detailed debt records exist.
    if debt_rows and safe_float(active_profile.get("debt_balance"))>0: debt_total=sum(safe_float(x.get("current_balance")) for x in debt_rows)+other_debts
    total_assets=cash+investments+other_assets
    net_worth=total_assets-debt_total
    months_covered=reserve/essential_monthly if essential_monthly>0 else 0
    reserve_goal=essential_monthly*3
    metrics([("Tổng tài sản",money(total_assets),"Tiền + đầu tư + tài sản khác"),("Tổng nợ",money(debt_total),"Khoản nợ chi tiết và nợ khác"),("Tài sản ròng",money(net_worth),"Tổng tài sản trừ tổng nợ"),("Quỹ dự phòng",f"{months_covered:.1f} tháng","Theo chi phí thiết yếu khai báo")])
    st.progress(min(1.0,reserve/reserve_goal) if reserve_goal else 0.0,text=f"Mục tiêu dự phòng 3 tháng: {money(reserve_goal)} • Đạt {reserve/reserve_goal:.0%}" if reserve_goal else "Hãy nhập chi phí thiết yếu để tính mục tiêu dự phòng.")
    if st.button("Lưu cập nhật tài sản ròng",type="primary",key="save_net_worth"):
        save_tool_record("net_worth_snapshot","Cập nhật tài sản ròng",{"cash":cash,"investments":investments,"other_assets":other_assets,"other_debts":other_debts,"essential_monthly":essential_monthly,"emergency_fund":reserve,"total_assets":total_assets,"total_debt":debt_total,"net_worth":net_worth})
        st.success("Đã lưu số liệu tài sản ròng riêng cho hồ sơ hiện tại.")
    st.caption("Nếu số dư tiền mặt đã nằm trong tiết kiệm ở hồ sơ, hãy dùng cùng một con số, không cộng lặp ở mục tài sản khác.")

elif page == "🔁 Thu chi định kỳ":
    heading("Thu chi định kỳ", "Khai báo các khoản lặp lại một lần. Mỗi kỳ bạn xác nhận phát sinh để tạo giao dịch thực tế, tránh ghi trùng.")
    with st.form(f"recurring_form_{uid}"):
        c1,c2=st.columns(2)
        with c1:
            recurring_title=st.text_input("Tên khoản định kỳ",placeholder="Ví dụ: Lương, tiền thuê nhà, Internet")
            recurring_kind=st.selectbox("Loại",["income","expense"],format_func=lambda x:"Thu nhập" if x=="income" else "Chi tiêu")
            recurring_amount=st.number_input("Số tiền mỗi kỳ (VNĐ)",min_value=0.0,step=100000.0)
        with c2:
            recurring_category=st.selectbox("Danh mục",["Lương","Freelance","Nhà ở","Ăn uống","Điện nước","Internet/điện thoại","Học tập","Trả nợ","Hỗ trợ gia đình","Khác"])
            recurring_day=st.number_input("Ngày dự kiến trong tháng",1,28,1)
            recurring_note=st.text_input("Ghi chú")
        add_recurring=st.form_submit_button("Lưu khoản định kỳ",type="primary")
    if add_recurring and recurring_title.strip() and recurring_amount>0:
        save_tool_record("recurring_item",recurring_title.strip(),{"title":recurring_title.strip(),"kind":recurring_kind,"amount":recurring_amount,"category":recurring_category,"day":int(recurring_day),"note":recurring_note,"active":True})
        st.success("Đã lưu khoản định kỳ."); st.rerun()
    recurring=db_select("tool_records",filters=[("eq",("tool_key","recurring_item"))],order=("created_at",True),limit=300)
    if recurring:
        st.markdown("#### Các khoản định kỳ đã khai báo")
        for item in recurring:
            payload=item.get("payload",{})
            with st.container(border=True):
                st.write(f"**{payload.get('title',item.get('title'))}** · {('Thu' if payload.get('kind')=='income' else 'Chi')} · {money(payload.get('amount'))}/tháng · ngày {payload.get('day')}")
                period=f"{date.today():%Y-%m}-{int(payload.get('day',1)):02d}"
                exists=db_select("transactions",filters=[("eq",("title",payload.get("title"))), ("eq",("transaction_date",period))],limit=1)
                if exists:
                    st.success("Khoản này đã được ghi nhận trong kỳ hiện tại.")
                elif st.button("Xác nhận phát sinh kỳ này",key=f"confirm_rec_{item.get('id')}_{period}"):
                    db_insert("transactions",{"user_id":uid,"title":payload.get("title"),"kind":payload.get("kind"),"amount":payload.get("amount"),"category":payload.get("category"),"transaction_date":period,"note":payload.get("note","Khoản định kỳ")})
                    st.success("Đã tạo giao dịch thực tế."); st.rerun()
    else: st.info("Chưa có khoản thu/chi định kỳ nào.")

# =========================================================
# DASHBOARD
# =========================================================
if page == "🏠 Dashboard":
    with st.container(key="financelife_home_dashboard"):
            current_month = date.today().strftime("%Y-%m")
            display_name = html.escape(str(st.session_state.get("display_name") or "bạn"))
            st.markdown(
                f"""
                <section class="fl-home-hero">
                  <div class="fl-home-kicker">FINANCELIFE 3.2 · SMART PERSONAL FINANCE</div>
                  <div class="fl-home-title">Chào mừng quay trở lại, {display_name}!</div>
                  <div class="fl-home-lead">Một không gian giúp bạn theo dõi dòng tiền, kiểm soát chi tiêu và xây dựng kế hoạch tài chính cá nhân dựa trên dữ liệu của chính mình.</div>
                  <div class="fl-home-tags">
                    <span class="fl-home-tag">↗ Theo dõi thu – chi</span>
                    <span class="fl-home-tag">◫ Phân tích dòng tiền</span>
                    <span class="fl-home-tag">◎ Mục tiêu cá nhân</span>
                  </div>
                  <div class="fl-home-chart"><svg viewBox="0 0 220 76" aria-hidden="true"><path d="M4 65 L28 53 L48 58 L72 37 L94 44 L117 26 L138 33 L160 15 L183 22 L216 4"/></svg></div>
                </section>
                """,
                unsafe_allow_html=True,
            )
            st.markdown('<div class="fl-section-heading"><span class="fl-index">01</span> Bắt đầu với FINANCELIFE</div>', unsafe_allow_html=True)
            st.markdown('<div class="fl-section-sub">Chỉ cần thực hiện ba bước cơ bản. Các báo cáo và phân tích sẽ tự cập nhật từ dữ liệu bạn đã lưu.</div>', unsafe_allow_html=True)
            step_cols = st.columns(3, gap="medium")
            steps = [
                ("01 · KHAI BÁO", "Hồ sơ cá nhân", "Hoàn thiện thông tin thu nhập, chi phí, nghĩa vụ và mục tiêu.", "👤 Hồ sơ tài chính cá nhân", "Mở hồ sơ"),
                ("02 · GHI NHẬN", "Thu và chi thực tế", "Ghi lại khoản tiền phát sinh bằng biểu mẫu nhanh, không cần nhập lại hồ sơ.", "⚡ Smart Transaction Input", "Nhập giao dịch"),
                ("03 · THEO DÕI", "Hiểu tình hình tài chính", "Xem ngân sách, mục tiêu, sức khỏe tài chính và dự báo dòng tiền.", "🧭 Kế hoạch tài chính tổng hợp", "Xem kế hoạch"),
            ]
            for idx, (col, (kicker, title, desc, target, button_label)) in enumerate(zip(step_cols, steps)):
                with col:
                    st.markdown(
                        f'<div class="fl-step-card" style="animation-delay:{idx*0.12}s"><div class="fl-step-no">{kicker}</div><div class="fl-step-title">{title}</div><div class="fl-step-desc">{desc}</div></div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(button_label, key="home_step_"+re.sub(r"[^a-zA-Z0-9]+", "_", target), use_container_width=True):
                        st.session_state.current_page = target
                        st.rerun()
            st.markdown('<div class="fl-section-heading"><span class="fl-index">02</span> Bức tranh tài chính của bạn</div>', unsafe_allow_html=True)
            heading("Tổng quan tài chính tháng này", "Các chỉ số bên dưới giúp bạn hiểu tháng này mình đã thu bao nhiêu, chi bao nhiêu và còn lại bao nhiêu. Số liệu hồ sơ là dự kiến; giao dịch đã lưu là thực tế.")
            try:
                tx = db_select("transactions", order=("transaction_date", True), limit=2000)
                goals = db_select("goals", order=("created_at", True))
                budgets = db_select("budgets", filters=[("eq", ("budget_month", current_month))], limit=300)
                tdf = pd.DataFrame(tx)
                if not tdf.empty:
                    tdf["amount"] = pd.to_numeric(tdf["amount"], errors="coerce").fillna(0)
                    month_df = tdf[tdf["transaction_date"].astype(str).str.startswith(current_month)]
                    income = float(month_df.loc[month_df["kind"] == "income", "amount"].sum())
                    expenses = float(month_df.loc[month_df["kind"] == "expense", "amount"].sum())
                else:
                    month_df = pd.DataFrame(columns=["transaction_date", "title", "kind", "category", "amount"])
                    income = expenses = 0.0
                balance = income - expenses
                savings_target = sum(safe_float(g.get("target_amount")) for g in goals)
                savings_saved = sum(safe_float(g.get("saved_amount")) for g in goals)
                st.markdown("#### A. Kết quả từ giao dịch thực tế")
                metrics([
                    ("Thu nhập đã ghi nhận", money(income), "Tổng các giao dịch thu nhập bạn đã lưu trong tháng."),
                    ("Chi tiêu đã ghi nhận", money(expenses), "Tổng các giao dịch chi tiêu bạn đã lưu trong tháng."),
                    ("Dòng tiền thực tế còn lại", money(balance), "Thu nhập ghi nhận trừ chi tiêu ghi nhận."),
                    ("Mục tiêu tiết kiệm", f"{len(goals)} mục tiêu", "Số mục tiêu bạn đã tạo."),
                ])
                st.caption(f"Kỳ báo cáo: {date.today():%m/%Y}. Dữ liệu thực tế chỉ tăng khi bạn lưu từng khoản thu hoặc chi.")

                st.markdown("#### B. Thông tin nền từ hồ sơ cá nhân")
                if active_profile:
                    metrics([
                        ("Thu nhập bình quân/tháng", money(profile_income), "Bạn khai báo trong Hồ sơ cá nhân; dùng làm số mặc định cho công cụ."),
                        ("Chi phí cố định/tháng", money(profile_fixed_expenses), "Mức dự kiến trong hồ sơ, chưa phải giao dịch đã ghi nhận."),
                        ("Ngân sách linh hoạt/tháng", money(profile_variable_budget), "Mức dự kiến trong hồ sơ."),
                        ("Tiết kiệm hiện có", money(profile_savings), "Số dư tiết kiệm bạn khai báo trong hồ sơ."),
                    ])
                else:
                    st.markdown('<div class="fl-callout"><strong>Hoàn thiện hồ sơ cá nhân</strong><br>Chưa có thông tin nền. Hãy khai báo một lần để FINANCELIFE có thể gợi ý dữ liệu phù hợp cho các công cụ.</div>', unsafe_allow_html=True)

                if profile_income > 0 and income == 0 and expenses == 0:
                    st.markdown('<div class="fl-callout"><strong>Thông tin dự kiến và thực tế được tách riêng</strong><br>Bạn đã khai báo thu nhập trong hồ sơ nhưng chưa ghi nhận giao dịch tháng này. FINANCELIFE không tự cộng số dự kiến vào giao dịch để tránh tính trùng.</div>', unsafe_allow_html=True)

                left, right = st.columns([1.15, .85])
                with left:
                    if not month_df.empty:
                        by_kind = month_df.groupby("kind", as_index=False)["amount"].sum()
                        by_kind["kind"] = by_kind["kind"].map({"income": "Thu nhập", "expense": "Chi tiêu"}).fillna(by_kind["kind"])
                        plot_pie(by_kind, "kind", "amount", "Tỷ trọng thu nhập và chi tiêu tháng này")
                    else:
                        st.markdown('<div class="fl-callout"><strong>Chưa có giao dịch trong tháng</strong><br>Hãy dùng Nhập giao dịch nhanh để ghi nhận khoản thu hoặc chi đã phát sinh.</div>', unsafe_allow_html=True)
                with right:
                    st.markdown("#### Nhận xét nhanh")
                    if income > 0:
                        expense_ratio = expenses / income
                        st.metric("Tỷ lệ chi tiêu / thu nhập thực tế", f"{expense_ratio:.1%}")
                        if balance < 0:
                            st.error("Chi tiêu đã ghi nhận cao hơn thu nhập đã ghi nhận trong tháng.")
                        elif expense_ratio >= .8:
                            st.warning("Bạn đang sử dụng phần lớn thu nhập đã ghi nhận. Hãy xem lại các khoản chi linh hoạt.")
                        else:
                            st.success("Dòng tiền đã ghi nhận đang dương.")
                    elif profile_income > 0:
                        st.metric("Tỷ lệ chi tiêu so với thu nhập hồ sơ", f"{expenses / profile_income:.1%}")
                        st.caption("Chỉ số tạm tính: dùng thu nhập bình quân trong hồ sơ và chi tiêu thực tế đã ghi nhận.")
                    else:
                        st.info("Khai báo thu nhập trong Hồ sơ cá nhân hoặc ghi nhận thu nhập để hệ thống tính tỷ lệ.")
                    if savings_target > 0:
                        progress = min(savings_saved / savings_target, 1)
                        st.metric("Tiến độ mục tiêu tiết kiệm", f"{progress:.1%}")
                        st.progress(progress)
                    else:
                        st.caption("Bạn chưa tạo mục tiêu tiết kiệm.")

                st.markdown("#### C. Ngân sách tháng này")
                if budgets:
                    planned = sum(safe_float(b.get("planned_amount")) for b in budgets)
                    budget_categories = {str(b.get("category", "")) for b in budgets}
                    budgeted_actual = 0.0
                    if not month_df.empty:
                        budgeted_actual = float(month_df.loc[
                            (month_df["kind"] == "expense") & month_df["category"].astype(str).isin(budget_categories),
                            "amount"
                        ].sum())
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Ngân sách đã lập", money(planned))
                    c2.metric("Đã chi trong danh mục", money(budgeted_actual))
                    c3.metric("Còn lại", money(planned - budgeted_actual))
                    if planned > 0:
                        st.progress(min(budgeted_actual / planned, 1.0))
                else:
                    st.markdown('<div class="fl-callout"><strong>Chưa thiết lập ngân sách tháng</strong><br>Vào Ngân sách cá nhân để tạo hạn mức. FINANCELIFE có thể gợi ý mức ban đầu từ hồ sơ của bạn.</div>', unsafe_allow_html=True)

                if not month_df.empty:
                    st.markdown("#### Giao dịch gần đây")
                    show = month_df.sort_values("transaction_date", ascending=False).head(8)
                    cols = [c for c in ["transaction_date", "title", "kind", "category", "amount"] if c in show.columns]
                    st.dataframe(show[cols], use_container_width=True, hide_index=True)
                st.markdown('<div class="fl-section-heading"><span class="fl-index">03</span> Thao tác nhanh</div>', unsafe_allow_html=True)
                st.markdown('<div class="fl-section-sub">Các tác vụ bạn có thể cần thực hiện thường xuyên.</div>', unsafe_allow_html=True)
                quick_cols = st.columns(3, gap="medium")
                quick_data = [
                    ("⚡ Ghi nhận giao dịch", "Thêm khoản thu hoặc chi mới bằng mẫu có sẵn.", "Nhập giao dịch nhanh", "⚡ Smart Transaction Input"),
                    ("◉ Kiểm tra cảnh báo", "Xem ngân sách, khoản nợ và quỹ dự phòng.", "Xem cảnh báo", "🔔 Financial Alert Center"),
                    ("▦ Đánh giá tháng", "Nhìn lại kết quả và điều chỉnh kế hoạch tiếp theo.", "Đánh giá tháng", "🗓️ Monthly Auto Review"),
                ]
                for col, (title, desc, label, target) in zip(quick_cols, quick_data):
                    with col:
                        st.markdown(f'<div class="fl-panel"><div class="fl-panel-title">{title}</div><div class="fl-panel-copy">{desc}</div></div>', unsafe_allow_html=True)
                        if st.button(label, key="home_action_"+re.sub(r"[^a-zA-Z0-9]+", "_", target), use_container_width=True):
                            st.session_state.current_page = target
                            st.rerun()
                st.markdown('<div class="fl-section-heading"><span class="fl-index">04</span> FINANCELIFE đồng hành cùng bạn</div>', unsafe_allow_html=True)
                purpose_cols = st.columns(3, gap="medium")
                purpose_data = [
                    ("01", "Quản lý", "Ghi nhận thu nhập, chi tiêu và các khoản định kỳ."),
                    ("02", "Hiểu rõ", "Theo dõi ngân sách, nợ, tiết kiệm và sức khỏe tài chính."),
                    ("03", "Chủ động", "Lập kế hoạch, dự báo dòng tiền và theo dõi mục tiêu."),
                ]
                for col, (num, title, desc) in zip(purpose_cols, purpose_data):
                    col.markdown(f'<div class="fl-panel"><div class="fl-step-no">{num}</div><div class="fl-panel-title" style="margin-top:8px">{title}</div><div class="fl-panel-copy">{desc}</div></div>', unsafe_allow_html=True)
                st.caption("Lưu ý: FINANCELIFE hỗ trợ quản lý và lập kế hoạch dựa trên dữ liệu bạn nhập; các con số dự báo là ước tính, không phải cam kết về kết quả tài chính.")

                if tx:
                    with st.expander("Xem tổng hợp từ tất cả giao dịch đã ghi nhận"):
                        all_income = float(tdf.loc[tdf["kind"] == "income", "amount"].sum())
                        all_expenses = float(tdf.loc[tdf["kind"] == "expense", "amount"].sum())
                        metrics([
                            ("Tổng thu từ trước đến nay", money(all_income), "Tất cả giao dịch thu nhập đã lưu."),
                            ("Tổng chi từ trước đến nay", money(all_expenses), "Tất cả giao dịch chi tiêu đã lưu."),
                            ("Chênh lệch lũy kế", money(all_income - all_expenses), "Tổng thu trừ tổng chi từ trước đến nay."),
                        ])
            except Exception as e:
                notify_error("Không tải được Tổng quan tài chính", e)

        # =========================================================
        # SMART EXPENSE TRACKER
        # =========================================================
elif page in {"💰 Ghi nhận thu nhập", "🧾 Ghi nhận chi tiêu"}:
    is_income = page == "💰 Ghi nhận thu nhập"
    kind = "income" if is_income else "expense"
    section_title = "Ghi nhận thu nhập cá nhân" if is_income else "Ghi nhận chi tiêu cá nhân"
    heading(section_title, "Mỗi khoản bạn nhập sẽ được lưu trong hồ sơ riêng và dùng để cập nhật báo cáo tài chính của bạn.")
    categories = (
        ["Lương", "Freelance", "Kinh doanh", "Hoa hồng", "Thưởng", "Đầu tư", "Trợ cấp", "Nguồn thu khác"]
        if is_income else
        ["Ăn uống", "Nhà ở", "Di chuyển", "Mua sắm", "Giải trí", "Sức khỏe", "Giáo dục", "Hóa đơn", "Du lịch", "Khác"]
    )
    if is_income and profile_income > 0:
        st.info(f"Bạn đã khai báo thu nhập bình quân {money(profile_income)} mỗi tháng trong Hồ sơ cá nhân. Số tiền này được điền sẵn bên dưới; hãy kiểm tra và lưu khi khoản thu thực sự phát sinh.")
    elif not is_income and profile_fixed_expenses > 0:
        st.info(f"Trong Hồ sơ cá nhân, bạn khai báo chi phí cố định khoảng {money(profile_fixed_expenses)}/tháng. Đây là số ước tính tổng, không phải giao dịch chi tiết; nhập từng khoản thực tế ở đây để tránh tính trùng.")
    source_category_map = {
        "Lương cố định": "Lương", "Freelance / dự án": "Freelance",
        "Kinh doanh": "Kinh doanh", "Hoa hồng": "Hoa hồng",
    }
    default_category = source_category_map.get(active_profile.get("income_source"), categories[0]) if is_income else categories[0]
    default_title = ("Thu nhập tháng theo hồ sơ" if is_income and profile_income > 0 else "")
    default_amount = profile_income if is_income and profile_income > 0 else 0.0
    form_revision = profile_updated_key
    with st.form("transaction_form_" + kind, clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            title = st.text_input("Tên khoản thu" if is_income else "Tên khoản chi", value=default_title, placeholder="Ví dụ: Lương tháng 11" if is_income else "Ví dụ: Tiền ăn trưa", key=f"tx_title_{kind}_{form_revision}")
            amount = st.number_input("Số tiền (VNĐ)", min_value=0.0, value=float(default_amount), step=50000.0, format="%.0f", key=f"tx_amount_{kind}_{form_revision}")
        with c2:
            category = st.selectbox("Nguồn thu" if is_income else "Nhóm chi tiêu", categories, index=categories.index(default_category) if default_category in categories else 0, key=f"tx_category_{kind}_{form_revision}")
            tx_date = st.date_input("Ngày phát sinh", value=date.today())
        note = st.text_area("Ghi chú (không bắt buộc)", height=70)
        receipt = st.file_uploader("Ảnh chứng từ (không bắt buộc, PNG/JPG/WEBP)", type=["png", "jpg", "jpeg", "webp"], key="transaction_receipt_" + kind)
        submitted = st.form_submit_button("Lưu khoản thu nhập" if is_income else "Lưu khoản chi tiêu", type="primary", use_container_width=True)
    if submitted:
        if not title.strip() or amount <= 0:
            st.error("Vui lòng nhập tên khoản và số tiền lớn hơn 0.")
        else:
            try:
                receipt_path = upload_private_image(receipt, "receipts") if receipt else None
                insert_owned("transactions", {
                    "title": title.strip(), "kind": kind, "amount": amount,
                    "category": category, "transaction_date": tx_date.isoformat(),
                    "note": note, "receipt_path": receipt_path
                })
                st.success("Đã lưu khoản thu nhập của bạn." if is_income else "Đã lưu khoản chi tiêu của bạn.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được dữ liệu", e)
    st.divider()
    try:
        rows = db_select("transactions", filters=[("eq", ("kind", kind))], order=("transaction_date", True), limit=500)
        if rows:
            df = pd.DataFrame(rows)
            df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
            total = float(df["amount"].sum())
            st.metric("Tổng thu đã ghi nhận" if is_income else "Tổng chi đã ghi nhận", money(total))
            st.dataframe(df[["transaction_date", "title", "category", "amount", "note"]], use_container_width=True, hide_index=True)
            ids = {f"{r['transaction_date']} • {r['title']} • {money(r['amount'])}": r["id"] for r in rows}
            selected_tx = st.selectbox("Chọn khoản để xóa", ["—"] + list(ids.keys()), key="delete_tx_" + kind)
            if selected_tx != "—" and st.button("Xóa khoản đã chọn", key="delete_tx_btn_" + kind):
                try:
                    db_delete("transactions", ids[selected_tx])
                    st.success("Đã xóa khoản đã chọn.")
                    st.rerun()
                except Exception as e:
                    notify_error("Không xóa được", e)
        else:
            st.info("Bạn chưa ghi nhận khoản nào trong phân mục này.")
    except Exception as e:
        notify_error("Không tải được dữ liệu", e)

elif page == "📚 Lịch sử thu – chi":
    heading("Lịch sử thu – chi của tôi", "Xem tất cả các giao dịch bạn đã tự nhập. Bạn có thể lọc theo loại và theo tháng.")
    try:
        rows = db_select("transactions", order=("transaction_date", True), limit=2000)
        if rows:
            df = pd.DataFrame(rows)
            df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
            df["Loại"] = df["kind"].map({"income": "Thu nhập", "expense": "Chi tiêu"})
            month_options = sorted(df["transaction_date"].astype(str).str[:7].dropna().unique().tolist(), reverse=True)
            f1, f2 = st.columns(2)
            with f1:
                selected_kind = st.selectbox("Loại giao dịch", ["Tất cả", "Thu nhập", "Chi tiêu"])
            with f2:
                selected_month = st.selectbox("Tháng", ["Tất cả"] + month_options)
            view = df.copy()
            if selected_kind != "Tất cả":
                view = view[view["Loại"] == selected_kind]
            if selected_month != "Tất cả":
                view = view[view["transaction_date"].astype(str).str.startswith(selected_month)]
            in_total = float(view.loc[view["kind"] == "income", "amount"].sum())
            out_total = float(view.loc[view["kind"] == "expense", "amount"].sum())
            metrics([("Tổng thu trong bộ lọc", money(in_total), ""), ("Tổng chi trong bộ lọc", money(out_total), ""), ("Chênh lệch", money(in_total - out_total), "")])
            st.dataframe(view[["transaction_date", "title", "Loại", "category", "amount", "note"]], use_container_width=True, hide_index=True)
        else:
            st.info("Chưa có dữ liệu. Hãy bắt đầu bằng cách ghi nhận thu nhập hoặc chi tiêu.")
    except Exception as e:
        notify_error("Không tải được lịch sử giao dịch", e)

# =========================================================
# PERSONAL MONTHLY BUDGET
# =========================================================
elif page == "📊 Ngân sách cá nhân":
    heading("Ngân sách cá nhân theo tháng", "FINANCELIFE lấy thu nhập, chi phí cố định và ngân sách linh hoạt từ Hồ sơ cá nhân để gợi ý hạn mức ban đầu. Bạn chỉ cần kiểm tra và điều chỉnh.")
    month_date = st.date_input("Tháng áp dụng", value=date.today().replace(day=1), key="personal_budget_month")
    budget_month = month_date.strftime("%Y-%m")
    categories = ["Ăn uống", "Nhà ở", "Di chuyển", "Mua sắm", "Giải trí", "Sức khỏe", "Giáo dục", "Hóa đơn", "Du lịch", "Hỗ trợ gia đình", "Khác"]
    try:
        old_rows = db_select("budgets", filters=[("eq", ("budget_month", budget_month))], order=("category", False), limit=300)
        old_map = {r.get("category"): safe_float(r.get("planned_amount")) for r in old_rows}
        suggested_map, suggested_fixed, suggested_flexible, suggested_savings = suggest_category_budgets(active_profile)
        if old_rows:
            default_map = old_map
            st.success("Đang hiển thị ngân sách bạn đã lưu cho tháng này. Bạn có thể sửa trực tiếp.")
        elif profile_income > 0 or profile_fixed_expenses > 0 or profile_variable_budget > 0:
            default_map = suggested_map
            st.info(
                f"Đã lấy dữ liệu từ Hồ sơ cá nhân: thu nhập {money(profile_income)}, "
                f"chi phí cố định {money(profile_fixed_expenses)}, ngân sách linh hoạt {money(profile_variable_budget)}. "
                "Các tỷ lệ chia nhỏ theo danh mục chỉ là gợi ý ban đầu; bạn có thể sửa theo thực tế."
            )
        else:
            default_map = {cat: 0.0 for cat in categories}
            st.warning("Bạn chưa khai báo thu nhập/chi phí trong Hồ sơ cá nhân. Hãy hoàn thiện hồ sơ để FINANCELIFE tự gợi ý ngân sách.")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Thu nhập hồ sơ", money(profile_income))
        c2.metric("Quỹ chi thiết yếu gợi ý", money(suggested_fixed))
        c3.metric("Quỹ chi linh hoạt gợi ý", money(suggested_flexible))
        c4.metric("Phần còn lại cho tiết kiệm/trả nợ", money(suggested_savings))
        st.caption("Mặc định: chi phí cố định và ngân sách linh hoạt lấy từ hồ sơ. Nếu bạn chưa nhập hai mục này, hệ thống tạm gợi ý lần lượt 50% và 30% thu nhập; phần còn lại là mức tham khảo cho tiết kiệm/trả nợ.")
        profile_family_support = safe_float(active_profile.get("family_support_monthly"))
        if profile_income > 0 and suggested_fixed + suggested_flexible + profile_family_support > profile_income:
            st.warning("Tổng chi phí cố định và ngân sách linh hoạt trong hồ sơ đang cao hơn thu nhập bình quân. Hãy điều chỉnh hai mức này hoặc giảm ngân sách từng danh mục trước khi lưu.")

        default_budget = pd.DataFrame([
            {"Danh mục": cat, "Ngân sách dự kiến (VNĐ)": round(safe_float(default_map.get(cat)), 0)}
            for cat in categories
        ])
        st.markdown("#### 1. Kiểm tra ngân sách gợi ý")
        st.caption("Bạn không cần nhập lại thu nhập. Chỉ điều chỉnh mức chi theo từng danh mục nếu gợi ý chưa phù hợp.")
        editor_key = f"budget_editor_{budget_month}_{profile_updated_key}_{'saved' if old_rows else 'suggested'}"
        editor = st.data_editor(default_budget, num_rows="fixed", use_container_width=True, key=editor_key, column_config={
            "Danh mục": st.column_config.TextColumn("Danh mục", disabled=True),
            "Ngân sách dự kiến (VNĐ)": st.column_config.NumberColumn("Ngân sách dự kiến (VNĐ)", min_value=0, step=100000, format="%d"),
        })
        editor["Ngân sách dự kiến (VNĐ)"] = pd.to_numeric(editor["Ngân sách dự kiến (VNĐ)"], errors="coerce").fillna(0).clip(lower=0)
        total_budget_input = float(editor["Ngân sách dự kiến (VNĐ)"].sum())
        st.metric("Tổng hạn mức chi tiêu dự kiến", money(total_budget_input))
        if st.button("Lưu ngân sách cho tháng này", type="primary", use_container_width=True):
            try:
                db_execute("DELETE FROM budgets WHERE user_id=%s AND budget_month=%s", [uid, budget_month])
                for _, row in editor.iterrows():
                    amount_value = safe_float(row["Ngân sách dự kiến (VNĐ)"])
                    if amount_value > 0:
                        insert_owned("budgets", {
                            "budget_month": budget_month,
                            "category": str(row["Danh mục"]),
                            "planned_amount": amount_value,
                            "note": "Tự gợi ý từ hồ sơ và được người dùng xác nhận/chỉnh sửa" if not old_rows else "Ngân sách cá nhân đã cập nhật",
                        })
                st.success("Đã lưu ngân sách. Trang chủ sẽ tự cập nhật khi bạn quay lại.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được ngân sách", e)

        st.markdown("#### 2. So sánh với chi tiêu thực tế")
        saved_budgets = db_select("budgets", filters=[("eq", ("budget_month", budget_month))], order=("category", False), limit=300)
        all_tx = db_select("transactions", filters=[("eq", ("kind", "expense"))], order=("transaction_date", True), limit=2000)
        actual_by_category = {}
        for tx_row in all_tx:
            if str(tx_row.get("transaction_date", "")).startswith(budget_month):
                cat = tx_row.get("category") or "Khác"
                actual_by_category[cat] = actual_by_category.get(cat, 0.0) + safe_float(tx_row.get("amount"))
        if saved_budgets:
            comparison = []
            for item in saved_budgets:
                planned = safe_float(item.get("planned_amount"))
                actual = actual_by_category.get(item.get("category"), 0.0)
                comparison.append({
                    "Danh mục": item.get("category"),
                    "Ngân sách (VNĐ)": planned,
                    "Đã chi (VNĐ)": actual,
                    "Còn lại (VNĐ)": planned - actual,
                    "Mức sử dụng (%)": round((actual / planned * 100), 1) if planned else 0,
                    "Đánh giá": "Vượt ngân sách" if actual > planned else ("Đã sử dụng hết" if planned > 0 and actual == planned else "Trong ngân sách"),
                })
            comp_df = pd.DataFrame(comparison)
            total_planned = float(comp_df["Ngân sách (VNĐ)"].sum())
            total_actual = float(comp_df["Đã chi (VNĐ)"].sum())
            metrics([
                ("Tổng ngân sách", money(total_planned), f"Tháng {budget_month}"),
                ("Đã chi thực tế", money(total_actual), "Chỉ tính giao dịch chi đã nhập trong tháng và danh mục tương ứng."),
                ("Còn lại", money(total_planned - total_actual), "Âm nếu chi vượt hạn mức."),
            ])
            st.dataframe(comp_df, use_container_width=True, hide_index=True)
            chart = comp_df.melt(id_vars=["Danh mục"], value_vars=["Ngân sách (VNĐ)", "Đã chi (VNĐ)"], var_name="Loại", value_name="Số tiền")
            fig = px.bar(chart, x="Danh mục", y="Số tiền", color="Loại", barmode="group", title=f"Ngân sách và chi tiêu thực tế – {budget_month}")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Be Vietnam Pro"), margin=dict(l=8, r=8, t=50, b=8))
            st.plotly_chart(fig, use_container_width=True)
            overspent = comp_df[comp_df["Đánh giá"] == "Vượt ngân sách"]
            if not overspent.empty:
                st.warning("Một số danh mục đã vượt ngân sách. Hãy xem các khoản chi thực tế trong danh mục đó.")
            else:
                st.success("Các danh mục hiện vẫn trong hạn mức bạn đã đặt.")
        else:
            st.info("Bạn đang xem mức gợi ý. Nhấn ‘Lưu ngân sách cho tháng này’ để FINANCELIFE bắt đầu so sánh với các khoản chi thực tế.")
    except Exception as e:
        notify_error("Không xử lý được ngân sách cá nhân", e)

# =========================================================
# DREAM GOALS
# =========================================================
elif page == "🌈 Dream Goals":
    heading("Mục tiêu tiết kiệm cá nhân", "Đặt mục tiêu, nhập số tiền đang có và theo dõi số tiền còn cần tích lũy.")
    with st.form("goal_form", clear_on_submit=True):
        c1,c2 = st.columns(2)
        with c1:
            goal_name = st.text_input("Tên mục tiêu", placeholder="Mua căn hộ đầu tiên")
            goal_type = st.selectbox("Loại mục tiêu", ["Học tập","Thiết bị cá nhân","Du lịch","Nhà ở","Phương tiện","Sức khỏe","Quỹ khẩn cấp","Khác"])
            target_amount = st.number_input("Số tiền mục tiêu (VNĐ)", min_value=0.0, step=1000000.0, format="%.0f")
        with c2:
            saved_amount = st.number_input("Số tiền hiện có (VNĐ)", min_value=0.0, step=500000.0, format="%.0f")
            due_date = st.date_input("Ngày mong muốn đạt mục tiêu", value=date.today()+timedelta(days=365))
            goal_image = st.file_uploader("Ảnh truyền cảm hứng (PNG/JPG/WEBP, tối đa 5MB)", type=["png","jpg","jpeg","webp"], key="goal_image")
        goal_note = st.text_area("Ghi chú")
        save_goal = st.form_submit_button("Tạo mục tiêu", type="primary", use_container_width=True)
    if save_goal:
        if not goal_name.strip() or target_amount <= 0:
            st.error("Nhập tên mục tiêu và số tiền mục tiêu hợp lệ.")
        else:
            try:
                path = upload_private_image(goal_image, "goals") if goal_image else None
                insert_owned("goals", {
                    "name":goal_name.strip(),"goal_type":goal_type,"target_amount":target_amount,
                    "saved_amount":saved_amount,"due_date":due_date.isoformat(),
                    "image_path":path,"note":goal_note
                })
                st.success("Đã tạo mục tiêu.")
                st.rerun()
            except Exception as e:
                notify_error("Không tạo được mục tiêu",e)
    st.divider()
    try:
        goals = db_select("goals", filters=[("eq",("user_id",uid))], order=("created_at",True))
        if goals:
            cols = st.columns(2)
            for i,g in enumerate(goals):
                with cols[i%2]:
                    with st.container(border=True):
                        if g.get("image_path"):
                            image_preview(g["image_path"], 300)
                        st.markdown(f"### {g['name']}")
                        st.caption(f"{g.get('goal_type','Mục tiêu')} • Hạn: {g.get('due_date','Chưa đặt')}")
                        target = safe_float(g.get("target_amount"))
                        saved = safe_float(g.get("saved_amount"))
                        progress = min(saved/target,1) if target else 0
                        st.progress(progress)
                        st.write(f"**{money(saved)} / {money(target)}** ({progress:.1%})")
                        with st.form(f"update_goal_{g['id']}"):
                            new_saved = st.number_input("Cập nhật số tiền đã có", min_value=0.0, value=saved, step=500000.0, key=f"goal_saved_{g['id']}")
                            if st.form_submit_button("Cập nhật tiến độ"):
                                db_update("goals",g["id"],{"saved_amount":new_saved})
                                st.rerun()
                        if st.button("Xóa mục tiêu", key=f"del_goal_{g['id']}"):
                            db_delete("goals",g["id"])
                            st.rerun()
        else:
            st.info("Bạn chưa tạo mục tiêu nào.")
    except Exception as e:
        notify_error("Không tải được mục tiêu",e)

# =========================================================
# FREELANCER WORKSPACE
# =========================================================
elif page == "💼 Freelancer Workspace":
    heading("Quản lý công việc và thu nhập Freelancer", "Tự ghi thông tin khách hàng, dự án, giá trị hợp đồng và khoản tiền bạn đã nhận. Dữ liệu chỉ hiển thị trong hồ sơ của bạn.")
    tab1,tab2 = st.tabs(["Khách hàng","Dự án"])
    with tab1:
        with st.form("client_form",clear_on_submit=True):
            name = st.text_input("Tên khách hàng / doanh nghiệp")
            contact = st.text_input("Email / số điện thoại")
            note = st.text_area("Ghi chú khách hàng")
            add_client = st.form_submit_button("Lưu khách hàng",type="primary")
        if add_client:
            try:
                insert_owned("freelancer_clients",{"name":name,"contact":contact,"note":note})
                st.success("Đã lưu khách hàng.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được khách hàng",e)
        clients = db_select("freelancer_clients",filters=[("eq",("user_id",uid))],order=("created_at",True))
        if clients:
            st.dataframe(pd.DataFrame(clients)[["name","contact","note"]],use_container_width=True,hide_index=True)
    with tab2:
        client_options = {"Chưa gắn khách hàng":None}
        for c in clients:
            client_options[c["name"]] = c["id"]
        with st.form("project_form",clear_on_submit=True):
            project_name = st.text_input("Tên dự án")
            client_name = st.selectbox("Khách hàng",list(client_options.keys()))
            value = st.number_input("Giá trị dự án (VNĐ)",min_value=0.0,step=500000.0)
            paid = st.number_input("Đã nhận (VNĐ)",min_value=0.0,step=500000.0)
            deadline = st.date_input("Deadline",value=date.today()+timedelta(days=14))
            status = st.selectbox("Trạng thái",["Mới","Đang thực hiện","Chờ thanh toán","Hoàn thành","Đã hủy"])
            add_project = st.form_submit_button("Lưu dự án",type="primary")
        if add_project:
            try:
                insert_owned("freelancer_projects",{
                    "name":project_name,"client_id":client_options[client_name],
                    "project_value":value,"paid_amount":paid,
                    "deadline":deadline.isoformat(),"status":status
                })
                st.success("Đã lưu dự án.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được dự án",e)
        projects = db_select("freelancer_projects",filters=[("eq",("user_id",uid))],order=("created_at",True))
        if projects:
            d = pd.DataFrame(projects)
            d["remaining"] = d.apply(lambda r:max(0,safe_float(r.get("project_value"))-safe_float(r.get("paid_amount"))),axis=1)
            metrics([("Tổng giá trị dự án",money(d.project_value.sum()),""),("Còn phải thu",money(d.remaining.sum()),"")])
            st.dataframe(d[["name","project_value","paid_amount","remaining","deadline","status"]],use_container_width=True,hide_index=True)

# =========================================================
# FINANCIAL CALENDAR
# =========================================================
elif page == "📅 Financial Calendar":
    heading("Lịch tài chính cá nhân", "Ghi lại ngày cần thanh toán, ngày nhận tiền, ngày nộp thuế và các mốc quan trọng.")
    with st.form("calendar_form",clear_on_submit=True):
        title = st.text_input("Tên sự kiện",placeholder="Thanh toán tiền thuê nhà")
        due = st.date_input("Ngày đến hạn",value=date.today()+timedelta(days=7))
        category = st.selectbox("Loại",["Thanh toán","Nhận thu nhập","Nộp thuế","Bảo hiểm","Mục tiêu","Khác"])
        amount = st.number_input("Số tiền liên quan (VNĐ)",min_value=0.0,step=100000.0)
        note = st.text_area("Ghi chú")
        add_event = st.form_submit_button("Thêm sự kiện",type="primary")
    if add_event:
        try:
            insert_owned("calendar_events",{"title":title,"event_date":due.isoformat(),"category":category,"amount":amount,"note":note})
            st.success("Đã thêm sự kiện.")
            st.rerun()
        except Exception as e:
            notify_error("Không thêm được sự kiện",e)
    try:
        events = db_select("calendar_events",filters=[("eq",("user_id",uid))],order=("event_date",True))
        if events:
            today = date.today()
            for ev in events:
                due_date = date.fromisoformat(ev["event_date"])
                days = (due_date-today).days
                if 0 <= days <= 7:
                    st.warning(f"⏰ {ev['title']} — còn {days} ngày ({due_date:%d/%m/%Y})")
            st.dataframe(pd.DataFrame(events)[["event_date","title","category","amount","note"]],use_container_width=True,hide_index=True)
        else:
            st.info("Chưa có sự kiện nào.")
    except Exception as e:
        notify_error("Không tải được lịch",e)

# =========================================================
# SAVING CHALLENGE
# =========================================================
elif page == "🏆 Saving Challenge":
    heading("Thử thách tiết kiệm cá nhân", "Đặt một mục tiêu tiết kiệm trong khoảng thời gian cụ thể và cập nhật số tiền đã dành dụm.")
    with st.form("challenge_form",clear_on_submit=True):
        title = st.text_input("Tên thử thách",placeholder="Tiết kiệm 5 triệu trong 30 ngày")
        target = st.number_input("Mục tiêu tiết kiệm (VNĐ)",min_value=0.0,step=100000.0)
        start = st.date_input("Ngày bắt đầu",value=date.today())
        end = st.date_input("Ngày kết thúc",value=date.today()+timedelta(days=30))
        add = st.form_submit_button("Tạo thử thách",type="primary")
    if add:
        try:
            insert_owned("saving_challenges",{"name":title,"target_amount":target,"saved_amount":0,"start_date":start.isoformat(),"end_date":end.isoformat(),"status":"Đang tham gia"})
            st.success("Đã tạo thử thách.")
            st.rerun()
        except Exception as e:
            notify_error("Không tạo được thử thách",e)
    try:
        challenges = db_select("saving_challenges",filters=[("eq",("user_id",uid))],order=("created_at",True))
        for ch in challenges:
            with st.container(border=True):
                target = safe_float(ch["target_amount"])
                saved = safe_float(ch["saved_amount"])
                progress = min(saved/target,1) if target else 0
                st.markdown(f"### 🏅 {ch['name']}")
                st.progress(progress)
                st.write(f"{money(saved)} / {money(target)} — {progress:.1%}")
                with st.form(f"challenge_update_{ch['id']}"):
                    add_amount = st.number_input("Số tiền tiết kiệm thêm (VNĐ)",min_value=0.0,step=50000.0,key=f"challenge_amt_{ch['id']}")
                    if st.form_submit_button("Ghi nhận tiết kiệm"):
                        db_update("saving_challenges",ch["id"],{"saved_amount":saved+add_amount})
                        st.rerun()
    except Exception as e:
        notify_error("Không tải được thử thách",e)

# =========================================================
# FINANCIAL ANALYSIS PAGE - RULE-BASED
# =========================================================
elif page == "🤖 Phân tích tình hình tài chính":
    heading(
        "Phân tích tình hình tài chính",
        "Tổng hợp hồ sơ cá nhân và giao dịch đã ghi nhận. Các kết quả được ghi rõ nguồn dữ liệu để bạn dễ đối chiếu."
    )
    st.info(
        "FINANCELIFE chỉ phân tích những thông tin bạn đã khai báo hoặc ghi nhận. "
        "Khi dữ liệu chưa đủ, hệ thống sẽ thông báo thay vì tự kết luận hoặc đưa ra khuyến nghị thiếu căn cứ."
    )
    try:
        profile_rows = db_select("profiles", filters=[("eq", ("user_id", uid))], limit=1)
        profile = profile_rows[0] if profile_rows else {}

        rows = db_select(
            "transactions",
            filters=[("eq", ("user_id", uid))],
            order=("transaction_date", True),
            limit=2000,
        )
        d = pd.DataFrame(rows)
        today_ts = pd.Timestamp.today().normalize()
        cutoff = today_ts - pd.Timedelta(days=89)
        recent = pd.DataFrame()
        tracking_days = 0
        recent_record_count = 0
        has_90_day_history = False
        monthly_income_tx = 0.0
        monthly_expense_tx = 0.0
        category_df = pd.DataFrame(columns=["category", "amount", "monthly_avg"])

        if not d.empty:
            d["amount"] = pd.to_numeric(d.get("amount"), errors="coerce").fillna(0)
            d["transaction_date"] = pd.to_datetime(d.get("transaction_date"), errors="coerce")
            d = d.dropna(subset=["transaction_date"])
            recent = d[(d["transaction_date"] >= cutoff) & (d["transaction_date"] <= today_ts)]
            if not recent.empty:
                recent_record_count = int(len(recent))
                first_record = recent["transaction_date"].min().normalize()
                tracking_days = min(90, max(1, int((today_ts - first_record).days) + 1))
                # Cần thời gian quan sát đủ dài và có một lượng giao dịch tối thiểu.
                # Điều này tránh suy luận xu hướng từ một hoặc hai bản ghi rời rạc.
                has_90_day_history = tracking_days >= 90 and recent_record_count >= 5

        if has_90_day_history:
            monthly_income_tx = float(recent.loc[recent["kind"] == "income", "amount"].sum()) / 3
            monthly_expense_tx = float(recent.loc[recent["kind"] == "expense", "amount"].sum()) / 3
            category_df = recent[recent["kind"] == "expense"].groupby("category", as_index=False)["amount"].sum()
            if not category_df.empty:
                category_df["monthly_avg"] = category_df["amount"] / 3
                category_df = category_df.sort_values("monthly_avg", ascending=False)

        # Dữ liệu nền trong hồ sơ được dùng khi chưa có lịch sử giao dịch đủ 90 ngày.
        declared_income = safe_float(profile.get("monthly_income"))
        fixed_cost = safe_float(profile.get("fixed_expenses"))
        family_support = safe_float(profile.get("family_support_monthly"))
        debt_payment = safe_float(profile.get("monthly_debt_payment"))
        debt_balance = safe_float(profile.get("debt_balance"))
        savings = safe_float(profile.get("savings_balance"))
        emergency = safe_float(profile.get("emergency_fund"))
        dependents = int(safe_float(profile.get("dependents")))
        children_count = int(safe_float(profile.get("children_count")))
        family_status = profile.get("family_status") or "Chưa khai báo"

        monthly_income = monthly_income_tx if has_90_day_history and monthly_income_tx > 0 else declared_income
        if has_90_day_history and monthly_expense_tx > 0:
            recorded_family_support = 0.0
            family_rows = category_df[category_df["category"].astype(str) == "Hỗ trợ gia đình"] if not category_df.empty else pd.DataFrame()
            if not family_rows.empty:
                recorded_family_support = safe_float(family_rows["amount"].sum()) / 3
            monthly_expense = monthly_expense_tx + max(0.0, family_support - recorded_family_support)
            expense_source = "giao dịch trong 90 ngày"
        else:
            monthly_expense = fixed_cost + family_support
            expense_source = "hồ sơ cá nhân (ước tính)"

        income_source = "giao dịch trong 90 ngày" if has_90_day_history and monthly_income_tx > 0 else "hồ sơ cá nhân (ước tính)"
        monthly_obligations = monthly_expense + debt_payment
        monthly_surplus = monthly_income - monthly_obligations
        expense_ratio = monthly_obligations / monthly_income if monthly_income > 0 else None
        emergency_months = emergency / monthly_obligations if emergency > 0 and monthly_obligations > 0 else None
        priority = profile.get("financial_priority") or ""
        if priority == "Chưa chọn":
            priority = ""

        st.markdown("### Tóm tắt tình hình tài chính")
        c1, c2, c3 = st.columns(3)
        c1.metric("Thu nhập bình quân/tháng", money(monthly_income))
        c2.metric("Chi phí và trả nợ/tháng", money(monthly_obligations))
        c3.metric("Chênh lệch thu – chi", money(monthly_surplus))
        c1, c2, c3 = st.columns(3)
        c1.metric("Tiền tiết kiệm đã khai báo", money(savings))
        c2.metric("Dư nợ còn lại", money(debt_balance))
        c3.metric("Quỹ dự phòng", f"{emergency_months:.1f} tháng" if emergency_months is not None else "Chưa có số liệu")
        st.caption(
            f"Nguồn thu nhập: {income_source} • Nguồn chi phí: {expense_source}. "
            "Tiền tiết kiệm chung và quỹ dự phòng riêng được hiển thị tách biệt; hệ thống không tự coi toàn bộ tiền tiết kiệm là quỹ khẩn cấp."
        )

        st.markdown("### Nhận xét dựa trên dữ liệu đã khai báo")
        findings = []
        if monthly_income <= 0:
            findings.append(("info", "Chưa có dữ liệu thu nhập", "Hãy nhập thu nhập bình quân trong Hồ sơ cá nhân hoặc ghi nhận các khoản thu thực tế."))
        elif expense_ratio is not None:
            if expense_ratio >= 0.9:
                findings.append(("warning", "Tỷ lệ chi phí và trả nợ cao", f"Các khoản chi phí và trả nợ đang tương đương {expense_ratio:.1%} thu nhập theo dữ liệu hiện có. Bạn nên rà soát các khoản chi linh hoạt."))
            elif expense_ratio >= 0.7:
                findings.append(("warning", "Cần theo dõi dòng tiền", f"Chi phí và trả nợ đang chiếm {expense_ratio:.1%} thu nhập. Nên theo dõi ngân sách thường xuyên để tránh phát sinh thiếu hụt."))
            else:
                findings.append(("success", "Dòng tiền hiện có phần chênh lệch dương", f"Chi phí và trả nợ đang chiếm {expense_ratio:.1%} thu nhập. Phần chênh lệch ước tính là {money(monthly_surplus)}/tháng, trước các khoản chưa được ghi nhận."))

        if emergency_months is None:
            findings.append(("info", "Chưa có số liệu quỹ dự phòng riêng", "Hồ sơ chưa ghi nhận số tiền dành riêng cho tình huống khẩn cấp. Nếu bạn có khoản dự phòng, hãy nhập tại Hồ sơ cá nhân. Không nên mặc định toàn bộ tiền tiết kiệm là quỹ dự phòng."))
        elif emergency_months < 1:
            findings.append(("warning", "Quỹ dự phòng hiện còn mỏng", f"Số dư quỹ dự phòng đã khai báo tương đương khoảng {emergency_months:.1f} tháng chi phí và trả nợ."))
        elif emergency_months < 3:
            findings.append(("info", "Có thể tiếp tục xây dựng quỹ dự phòng", f"Quỹ dự phòng hiện tương đương khoảng {emergency_months:.1f} tháng chi phí và trả nợ. Mốc 3–6 tháng chỉ là tham khảo, cần điều chỉnh theo hoàn cảnh."))
        else:
            findings.append(("success", "Quỹ dự phòng đã có nền tảng", f"Quỹ dự phòng hiện tương đương khoảng {emergency_months:.1f} tháng chi phí và trả nợ."))

        if monthly_income > 0 and (debt_balance > 0 or debt_payment > 0):
            debt_ratio = debt_payment / monthly_income
            findings.append((
                "warning" if debt_ratio > 0.35 else "info",
                "Khoản nợ cần theo dõi",
                f"Dư nợ đã khai báo là {money(debt_balance)}; khoản trả nợ định kỳ là {money(debt_payment)}/tháng, tương đương {debt_ratio:.1%} thu nhập."
            ))
        if dependents > 0 or children_count > 0 or family_support > 0:
            findings.append((
                "info", "Nghĩa vụ gia đình đã khai báo",
                f"Tình trạng: {family_status}; số con: {children_count}; người phụ thuộc: {dependents}; hỗ trợ gia đình: {money(family_support)}/tháng. Hãy ghi nhận các khoản phát sinh thực tế để theo dõi chính xác."
            ))
        if priority:
            findings.append(("info", "Mục tiêu ưu tiên", f"Hồ sơ đang đặt ưu tiên: {priority}. Bạn có thể dùng mục tiêu này để định hướng kế hoạch tiết kiệm."))

        for level, title, message in findings:
            if level == "success":
                st.success(f"**{title}:** {message}")
            elif level == "warning":
                st.warning(f"**{title}:** {message}")
            else:
                st.info(f"**{title}:** {message}")

        if not has_90_day_history:
            st.info(
                f"Trong 90 ngày gần nhất, dữ liệu hiện trải dài khoảng {tracking_days} ngày với {recent_record_count} giao dịch. "
                "Chưa đủ thời gian hoặc số lượng bản ghi để tính bình quân 90 ngày đáng tin cậy; các chỉ số thu – chi đang tạm dùng số liệu khai báo trong hồ sơ. "
                "Hãy tiếp tục ghi nhận giao dịch để báo cáo thực tế hơn."
            )
        elif not category_df.empty:
            st.markdown("### Danh mục chi tiêu trong 90 ngày")
            top = category_df.iloc[0]
            st.write(
                f"Trong các khoản chi đã ghi nhận, **{top['category']}** là danh mục có tổng chi cao nhất, "
                f"bình quân khoảng **{money(top['monthly_avg'])}/tháng**."
            )
            plot_pie(category_df, "category", "amount", "Cơ cấu chi tiêu đã ghi nhận trong 90 ngày")
        else:
            st.info("Đã có lịch sử giao dịch 90 ngày nhưng chưa có khoản chi tiêu được ghi nhận để phân tích danh mục.")

        st.markdown("### Việc nên làm tiếp theo")
        next_steps = []
        if not has_90_day_history:
            next_steps.append("Tiếp tục nhập các khoản thu và chi thực tế. Khi dữ liệu trải dài đủ 90 ngày, FINANCELIFE mới hiển thị xu hướng chi tiêu theo danh mục.")
        if monthly_income <= 0:
            next_steps.append("Bổ sung thu nhập bình quân trong Hồ sơ cá nhân để hệ thống có cơ sở tính tỷ lệ ngân sách.")
        elif monthly_surplus <= 0:
            next_steps.append("Rà soát chi phí cố định, khoản hỗ trợ gia đình và lịch trả nợ; kiểm tra xem các số liệu trong hồ sơ có cần cập nhật không.")
        else:
            next_steps.append(f"Chênh lệch thu – chi đang ước tính {money(monthly_surplus)}/tháng. Bạn hãy chủ động đặt số tiền muốn dành cho tiết kiệm hoặc mục tiêu, thay vì áp dụng một tỷ lệ cố định cho mọi người.")
        if emergency_months is None:
            next_steps.append("Nếu có quỹ dự phòng riêng, cập nhật số tiền đó trong Hồ sơ cá nhân để tính số tháng có thể trang trải chi phí.")
        if priority:
            next_steps.append(f"Theo dõi tiến độ mục tiêu ưu tiên: {priority} trong mục Mục tiêu tiết kiệm.")
        for idx, step in enumerate(next_steps, start=1):
            st.markdown(f"**{idx}.** {step}")

        st.caption("Muốn đặt câu hỏi cụ thể về các con số này? Hãy dùng mục **Trợ lý tài chính** ở thanh điều hướng. Phần phân tích hiện tại chỉ tính toán từ dữ liệu, không tự tạo tư vấn khi thiếu thông tin.")
        if st.button("Lưu báo cáo phân tích", type="primary"):
            try:
                save_tool_record(
                    "ai_financial_analysis",
                    f"Báo cáo tài chính {date.today().strftime('%d/%m/%Y')}",
                    {
                        "monthly_income": float(monthly_income),
                        "monthly_expense": float(monthly_expense),
                        "debt_payment": float(debt_payment),
                        "debt_balance": float(debt_balance),
                        "savings_balance": float(savings),
                        "emergency_fund": float(emergency),
                        "emergency_months": float(emergency_months) if emergency_months is not None else None,
                        "monthly_surplus": float(monthly_surplus),
                        "expense_ratio": float(expense_ratio) if expense_ratio is not None else None,
                        "dependents": int(dependents),
                        "family_status": family_status,
                        "children_count": int(children_count),
                        "family_support_monthly": float(family_support),
                        "financial_priority": priority,
                        "income_source": income_source,
                        "expense_source": expense_source,
                        "tracking_days": int(tracking_days),
                        "has_90_day_history": bool(has_90_day_history),
                        "findings": [{"level": level, "title": title, "detail": message} for level, title, message in findings],
                        "next_steps": next_steps,
                    }
                )
                st.success("Đã lưu báo cáo vào lịch sử hồ sơ của bạn.")
            except Exception as e:
                notify_error("Không lưu được báo cáo phân tích", e)

        st.markdown("### Lịch sử báo cáo đã lưu")
        saved_analyses = db_select(
            "tool_records",
            filters=[("eq", ("tool_key", "ai_financial_analysis"))],
            order=("created_at", True),
            limit=10,
        )
        if saved_analyses:
            for saved in saved_analyses:
                with st.expander(f"{saved.get('title', 'Báo cáo tài chính')} • {saved.get('created_at', '')}"):
                    payload = saved.get("payload") or {}
                    st.write(
                        f"Thu nhập: {money(payload.get('monthly_income'))} • "
                        f"Chi phí: {money(payload.get('monthly_expense'))} • "
                        f"Chênh lệch thu – chi: {money(payload.get('monthly_surplus'))}"
                    )
                    st.caption(
                        f"Nguồn thu nhập: {payload.get('income_source', 'Không rõ')} • "
                        f"Nguồn chi phí: {payload.get('expense_source', 'Không rõ')}"
                    )
                    for item in payload.get("findings", []):
                        st.write(f"**{item.get('title', '')}:** {item.get('detail', '')}")
                    for idx, step in enumerate(payload.get("next_steps", []), start=1):
                        st.write(f"{idx}. {step}")
        else:
            st.caption("Bạn chưa lưu báo cáo nào.")
        st.caption("Kết quả mang tính tham khảo, được tính từ dữ liệu bạn khai báo và giao dịch đã nhập; không thay thế tư vấn đầu tư, thuế hoặc tín dụng chuyên nghiệp.")
    except Exception as e:
        notify_error("Không phân tích được hồ sơ tài chính", e)

elif page == "💬 Trợ lý tài chính":
    heading(
        "Chatbox trợ lý tài chính",
        "Đặt câu hỏi về tài chính cá nhân. Trợ lý đối chiếu dữ liệu hồ sơ, thu – chi, ngân sách, mục tiêu và nghĩa vụ gia đình bằng các quy tắc được tích hợp sẵn."
    )
    st.info(
        "Chatbox hoạt động ngay mà không cần bất kỳ API key nào, không phát sinh phí API và không gửi dữ liệu đến dịch vụ AI bên ngoài. "
        "Đây là trợ lý theo quy tắc, không phải mô hình AI tạo sinh; trợ lý chỉ trả lời các nhóm câu hỏi đã được lập trình."
    )
    st.caption("Lịch sử trò chuyện được lưu riêng theo hồ sơ đang mở trên cơ sở dữ liệu FINANCELIFE. Bạn có thể xóa lịch sử bất cứ lúc nào.")

    try:
        chat_history = load_ai_chat_history(limit=50)
        if chat_history:
            for message in chat_history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
        else:
            with st.chat_message("assistant"):
                st.markdown(
                    "Xin chào! Mình là trợ lý tài chính của FINANCELIFE. "
                    "Bạn có thể hỏi về tổng quan tài chính, thu nhập, chi tiêu, ngân sách, tiết kiệm, nợ, quỹ dự phòng hoặc các khoản hỗ trợ gia đình.\n\n"
                    "Ví dụ: **Tháng này tôi chi nhiều nhất vào khoản nào?**"
                )

        prompt = st.chat_input("Nhập câu hỏi tài chính của bạn...")
        if prompt:
            prompt = prompt.strip()
            if not prompt:
                st.warning("Bạn hãy nhập câu hỏi trước khi gửi.")
            elif len(prompt) > 1500:
                st.warning("Câu hỏi hơi dài. Vui lòng rút gọn dưới 1.500 ký tự.")
            else:
                try:
                    profile = active_profile or {}
                    transactions = db_select("transactions", order=("transaction_date", True), limit=1000)
                    current_month = date.today().strftime("%Y-%m")
                    budgets = db_select("budgets", filters=[("eq", ("budget_month", current_month))], limit=200)
                    goals = db_select("goals", order=("created_at", True), limit=50)
                    answer = generate_local_financial_reply(
                        prompt, profile, transactions, budgets, goals
                    )
                    save_ai_chat_message("user", prompt)
                    save_ai_chat_message("assistant", answer)
                    st.rerun()
                except Exception as exc:
                    notify_error("Không tạo được câu trả lời", exc)

        st.divider()
        left_chat, right_chat = st.columns([1, 3])
        with left_chat:
            if st.button("Xóa lịch sử chat", key=f"clear_ai_chat_{uid}", use_container_width=True):
                try:
                    clear_ai_chat_history()
                    st.success("Đã xóa lịch sử trò chuyện của hồ sơ hiện tại.")
                    st.rerun()
                except Exception as exc:
                    notify_error("Không xóa được lịch sử chat", exc)
        with right_chat:
            st.caption("Gợi ý câu hỏi: tổng quan tài chính • danh mục chi tiêu • ngân sách • tiết kiệm • nợ • quỹ dự phòng • hỗ trợ gia đình.")
    except Exception as exc:
        notify_error("Không tải được chatbox trợ lý tài chính", exc)

# =========================================================
# NEO FUTURE FINANCIAL FEATURES
# =========================================================
elif page == "💠 Financial Health Score":
    heading("Financial Health Score", "Điểm sức khỏe tài chính 0–100 được tính minh bạch từ dữ liệu của hồ sơ hiện tại.")
    try:
        tx_rows = db_select("transactions", order=("transaction_date", True), limit=2000)
        debts = db_select("debt_accounts", order=("created_at", False), limit=300)
        budgets_now = db_select("budgets", filters=[("eq", ("budget_month", date.today().strftime("%Y-%m")))], limit=300)
        df = pd.DataFrame(tx_rows)
        if not df.empty:
            df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
            df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
            month_df = df[df["transaction_date"].dt.strftime("%Y-%m") == date.today().strftime("%Y-%m")]
            inc = float(month_df.loc[month_df.kind == "income", "amount"].sum())
            exp = float(month_df.loc[month_df.kind == "expense", "amount"].sum())
        else:
            month_df = pd.DataFrame(); inc = exp = 0.0
        income_base = inc if inc > 0 else profile_income
        expense_base = exp if len(month_df) else (profile_fixed_expenses + profile_variable_budget + safe_float(active_profile.get("family_support_monthly")))
        debt_balance_total = sum(safe_float(d.get("current_balance")) for d in debts)
        debt_payment = sum(safe_float(d.get("monthly_payment")) for d in debts)
        if not debts:
            debt_balance_total = safe_float(active_profile.get("debt_balance"))
            debt_payment = safe_float(active_profile.get("monthly_debt_payment"))
        emergency = safe_float(active_profile.get("emergency_fund"))
        # Transparent weighted score: cashflow 30, reserve 25, debt burden 20, budget discipline 15, data completeness 10.
        cash_score = 15 if income_base <= 0 else max(0, min(30, 30 * (1 - max(0, expense_base) / max(income_base, 1))))
        monthly_essential = max(1, safe_float(active_profile.get("fixed_expenses")) + safe_float(active_profile.get("family_support_monthly")))
        reserve_months = emergency / monthly_essential
        reserve_score = min(25, reserve_months / 6 * 25)
        debt_ratio = debt_payment / max(income_base, 1)
        debt_score = 20 if debt_payment <= 0 else max(0, 20 * (1 - min(debt_ratio / .5, 1)))
        planned = sum(safe_float(b.get("planned_amount")) for b in budgets_now)
        actual_budget_exp = exp
        budget_score = 12 if planned <= 0 else max(0, 15 * (1 - max(0, actual_budget_exp - planned) / max(planned, 1)))
        completeness = sum([bool(active_profile), income_base > 0, len(tx_rows) >= 5, bool(debts) or safe_float(active_profile.get("debt_balance")) > 0, emergency > 0])
        data_score = completeness / 5 * 10
        score = round(cash_score + reserve_score + debt_score + budget_score + data_score)
        score = max(0, min(100, score))
        a,b = st.columns([1,2])
        with a:
            st.markdown(f'<div class="neon-card" style="text-align:center"><div class="neon-kicker">FINANCIAL HEALTH SCORE</div><div class="neon-value neon-glow" style="font-size:64px">{score}<span style="font-size:22px">/100</span></div><div style="color:#80ddff">{"Rất tốt" if score>=80 else "Khá ổn" if score>=65 else "Cần cải thiện" if score>=45 else "Cần chú ý"}</div></div>', unsafe_allow_html=True)
            st.progress(score/100)
        with b:
            st.markdown("#### Các thành phần điểm")
            parts = pd.DataFrame([{"Tiêu chí":"Dòng tiền", "Điểm":round(cash_score,1),"Tối đa":30},{"Tiêu chí":"Quỹ dự phòng", "Điểm":round(reserve_score,1),"Tối đa":25},{"Tiêu chí":"Nghĩa vụ nợ", "Điểm":round(debt_score,1),"Tối đa":20},{"Tiêu chí":"Ngân sách", "Điểm":round(budget_score,1),"Tối đa":15},{"Tiêu chí":"Độ đầy đủ dữ liệu", "Điểm":round(data_score,1),"Tối đa":10}])
            st.dataframe(parts, use_container_width=True, hide_index=True)
        st.caption("Phương pháp: điểm tổng hợp theo trọng số dòng tiền 30%, quỹ dự phòng 25%, nghĩa vụ nợ 20%, ngân sách 15%, độ đầy đủ dữ liệu 10%. Đây là chỉ số tham khảo nội bộ, không phải xếp hạng tín dụng.")
        if reserve_months < 1: st.warning("Quỹ dự phòng đang dưới 1 tháng chi phí thiết yếu. Hãy bổ sung số dư quỹ nếu bạn có nhưng chưa khai báo.")
        if debt_ratio > .35: st.warning("Khoản trả nợ hàng tháng đang chiếm tỷ trọng cao so với thu nhập được dùng để tính.")
        if len(tx_rows) < 5: st.info("Điểm hiện tại có độ tin cậy hạn chế vì bạn chưa có ít nhất 5 giao dịch. Hãy tiếp tục ghi chép để kết quả sát thực tế hơn.")
    except Exception as exc: notify_error("Không tính được Financial Health Score", exc)

elif page == "🔮 Cashflow Forecast":
    heading("Dự báo dòng tiền 6 tháng", "Dự báo tham khảo từ trung bình giao dịch gần đây hoặc thông tin nền trong hồ sơ.")
    try:
        tx_rows=db_select("transactions",order=("transaction_date",True),limit=2000)
        df=pd.DataFrame(tx_rows)
        if not df.empty:
            df["amount"]=pd.to_numeric(df["amount"],errors="coerce").fillna(0)
            df["transaction_date"]=pd.to_datetime(df["transaction_date"],errors="coerce")
            df=df.dropna(subset=["transaction_date"])
            df["month"]=df.transaction_date.dt.to_period("M").astype(str)
            recent=df[df.transaction_date >= (pd.Timestamp.today().normalize()-pd.Timedelta(days=90))]
        else: recent=pd.DataFrame()
        if not recent.empty:
            monthly=recent.pivot_table(index="month",columns="kind",values="amount",aggfunc="sum",fill_value=0)
            avg_income=float(monthly["income"].mean()) if "income" in monthly else 0
            avg_expense=float(monthly["expense"].mean()) if "expense" in monthly else 0
            source="Trung bình các tháng có giao dịch trong 90 ngày gần đây"
        else:
            avg_income=profile_income
            avg_expense=profile_fixed_expenses+profile_variable_budget+safe_float(active_profile.get("family_support_monthly"))
            source="Ước tính từ hồ sơ cá nhân; chưa có đủ giao dịch thực tế"
        debts=db_select("debt_accounts",limit=300)
        debt_pay=sum(safe_float(x.get("monthly_payment")) for x in debts) if debts else safe_float(active_profile.get("monthly_debt_payment"))
        avg_expense=max(0,avg_expense)
        st.info(f"Nguồn dữ liệu: {source}. Dự báo giả định thu nhập và chi phí bình quân giữ nguyên, chưa tính sự kiện bất thường hoặc lạm phát.")
        metrics([("Thu nhập bình quân dùng dự báo",money(avg_income),""),("Chi phí bình quân dùng dự báo",money(avg_expense),""),("Khoản trả nợ/tháng",money(debt_pay),"Được trừ riêng nếu chưa bao gồm trong chi phí hồ sơ.")])
        start_balance=safe_float(active_profile.get("savings_balance"))
        months=[]; running=start_balance
        for i in range(1,7):
            m=(pd.Timestamp.today().to_period("M")+i).strftime("%Y-%m")
            net=avg_income-avg_expense-debt_pay
            running += net
            months.append({"Tháng":m,"Thu nhập dự báo":avg_income,"Chi phí dự báo":avg_expense,"Trả nợ":debt_pay,"Dòng tiền ròng":net,"Số dư lũy kế ước tính":running})
        fdf=pd.DataFrame(months)
        st.plotly_chart(px.line(fdf,x="Tháng",y="Số dư lũy kế ước tính",markers=True,title="Số dư lũy kế dự báo"),use_container_width=True)
        st.dataframe(fdf.style.format({c:"{:,.0f} đ" for c in fdf.columns if c!="Tháng"}),use_container_width=True,hide_index=True)
        st.download_button("Tải dự báo CSV",fdf.to_csv(index=False).encode("utf-8-sig"),"financelife_cashflow_forecast.csv","text/csv")
    except Exception as exc: notify_error("Không dự báo được dòng tiền",exc)

elif page == "💳 Debt Manager":
    heading("Quản lý khoản nợ", "Theo dõi từng khoản vay, dư nợ, lãi suất, lịch trả và nghĩa vụ hàng tháng.")
    with st.form(f"debt_add_{uid}"):
        c1,c2=st.columns(2)
        with c1:
            debt_name=st.text_input("Tên khoản nợ",placeholder="Ví dụ: Vay mua laptop")
            lender=st.text_input("Ngân hàng / người cho vay",placeholder="Không bắt buộc")
            original=st.number_input("Số tiền vay ban đầu (VNĐ)",min_value=0.0,step=1000000.0)
            balance=st.number_input("Dư nợ hiện tại (VNĐ)",min_value=0.0,step=500000.0)
        with c2:
            rate=st.number_input("Lãi suất năm (%)",min_value=0.0,max_value=100.0,step=.5)
            payment=st.number_input("Khoản trả hàng tháng (VNĐ)",min_value=0.0,step=250000.0)
            due=st.number_input("Ngày đến hạn hàng tháng",1,31,10)
            start=st.date_input("Ngày bắt đầu",value=date.today())
        note=st.text_input("Ghi chú")
        submitted=st.form_submit_button("＋ Thêm khoản nợ",type="primary",use_container_width=True)
    if submitted:
        if not debt_name.strip(): st.error("Hãy nhập tên khoản nợ.")
        else:
            try:
                insert_owned("debt_accounts",{"name":debt_name.strip(),"lender":lender.strip(),"original_amount":original,"current_balance":balance,"annual_interest_rate":rate,"monthly_payment":payment,"due_day":int(due),"start_date":start.isoformat(),"note":note,"status":"Đang trả"})
                st.success("Đã thêm khoản nợ."); st.rerun()
            except Exception as exc: notify_error("Không lưu được khoản nợ",exc)
    try:
        debts=db_select("debt_accounts",order=("created_at",True),limit=300)
        total=sum(safe_float(d.get("current_balance")) for d in debts); monthly=sum(safe_float(d.get("monthly_payment")) for d in debts)
        metrics([("Tổng dư nợ",money(total),""),("Nghĩa vụ trả hàng tháng",money(monthly),""),("Số khoản nợ",str(len(debts)),"")])
        for debt in debts:
            with st.expander(f"{debt.get('name')} • Dư nợ {money(debt.get('current_balance'))}"):
                c1,c2=st.columns(2)
                with c1:
                    new_balance=st.number_input("Cập nhật dư nợ (VNĐ)",min_value=0.0,value=safe_float(debt.get("current_balance")),step=250000.0,key=f"debt_bal_{debt['id']}")
                    new_payment=st.number_input("Khoản trả/tháng",min_value=0.0,value=safe_float(debt.get("monthly_payment")),step=100000.0,key=f"debt_pay_{debt['id']}")
                with c2:
                    annual_rate=safe_float(debt.get("annual_interest_rate"))
                    st.write(f"Lãi suất: {annual_rate:.2f}%/năm")
                    st.write(f"Ngày đến hạn: ngày {debt.get('due_day',1)} hàng tháng")
                    monthly_rate=annual_rate/1200
                    if new_payment <= new_balance*monthly_rate and new_balance > 0 and monthly_rate > 0:
                        st.warning("Khoản trả hiện tại chưa đủ bù lãi ước tính mỗi tháng.")
                    elif new_payment > 0 and new_balance > 0:
                        if monthly_rate == 0:
                            payoff_months=new_balance/new_payment
                        else:
                            ratio=1-monthly_rate*new_balance/new_payment
                            payoff_months=(-__import__("math").log(ratio)/__import__("math").log(1+monthly_rate)) if ratio>0 else None
                        if payoff_months:
                            st.caption(f"Thời gian trả hết ước tính: khoảng {int(__import__('math').ceil(payoff_months))} tháng, giả định lãi suất và khoản trả không đổi.")
                if st.button("Lưu cập nhật",key=f"save_debt_{debt['id']}"):
                    db_update("debt_accounts",debt["id"],{"current_balance":new_balance,"monthly_payment":new_payment}); st.success("Đã cập nhật."); st.rerun()
                if st.button("Xóa khoản nợ",key=f"del_debt_{debt['id']}"):
                    db_delete("debt_accounts",debt["id"]); st.rerun()
        if not debts: st.info("Chưa có khoản nợ nào. Nếu không có nợ, bạn không cần thêm dữ liệu.")
    except Exception as exc: notify_error("Không tải được khoản nợ",exc)

elif page == "📑 Monthly Report":
    heading("Báo cáo tài chính hàng tháng", "Tổng hợp giao dịch thực tế, ngân sách và tiến độ mục tiêu trong tháng bạn chọn.")
    report_month=st.date_input("Chọn tháng báo cáo",value=date.today().replace(day=1),key="monthly_report_month").strftime("%Y-%m")
    try:
        rows=db_select("transactions",order=("transaction_date",True),limit=2000)
        df=pd.DataFrame(rows)
        if not df.empty:
            df["amount"]=pd.to_numeric(df["amount"],errors="coerce").fillna(0)
            mdf=df[df.transaction_date.astype(str).str.startswith(report_month)]
            inc=float(mdf.loc[mdf.kind=="income","amount"].sum()); exp=float(mdf.loc[mdf.kind=="expense","amount"].sum())
        else: mdf=pd.DataFrame(); inc=exp=0.0
        budgets=db_select("budgets",filters=[("eq",("budget_month",report_month))],limit=300)
        planned=sum(safe_float(x.get("planned_amount")) for x in budgets)
        goals=db_select("goals",limit=300)
        metrics([("Tổng thu",money(inc),"Giao dịch thực tế"),("Tổng chi",money(exp),"Giao dịch thực tế"),("Dòng tiền ròng",money(inc-exp),"Thu trừ chi"),("Ngân sách đã lập",money(planned),"")])
        if not mdf.empty:
            expenses_df=mdf[mdf.kind=="expense"]
            if not expenses_df.empty:
                by_cat=expenses_df.groupby("category",as_index=False).amount.sum().sort_values("amount",ascending=False)
                st.plotly_chart(px.bar(by_cat,x="category",y="amount",title="Chi tiêu theo danh mục"),use_container_width=True)
                st.dataframe(by_cat.style.format({"amount":"{:,.0f} đ"}),use_container_width=True,hide_index=True)
            st.markdown("#### Giao dịch trong kỳ")
            st.dataframe(mdf[[c for c in ["transaction_date","title","kind","category","amount","note"] if c in mdf.columns]],use_container_width=True,hide_index=True)
        else: st.info("Chưa có giao dịch thực tế trong tháng này. Báo cáo chưa thể kết luận xu hướng chi tiêu.")
        st.markdown("#### Mục tiêu tiết kiệm đang theo dõi")
        if goals:
            gdf=pd.DataFrame(goals); gdf["Tiến độ"]=(pd.to_numeric(gdf.saved_amount,errors="coerce").fillna(0)/pd.to_numeric(gdf.target_amount,errors="coerce").replace(0,1)).clip(0,1)
            st.dataframe(gdf[["name","target_amount","saved_amount","Tiến độ"]].style.format({"target_amount":"{:,.0f} đ","saved_amount":"{:,.0f} đ","Tiến độ":"{:.1%}"}),use_container_width=True,hide_index=True)
        report_payload=mdf.to_csv(index=False).encode("utf-8-sig") if not mdf.empty else b""
        st.download_button("Tải giao dịch báo cáo CSV",report_payload,f"financelife_report_{report_month}.csv","text/csv",disabled=mdf.empty)
    except Exception as exc: notify_error("Không tạo được báo cáo tháng",exc)

elif page == "🧪 What-if Simulator":
    heading("What-if Simulator", "Thử thay đổi các giả định để xem dòng tiền có thể biến động ra sao. Mô phỏng không sửa dữ liệu đã lưu.")
    baseline_income=profile_income
    baseline_expense=profile_fixed_expenses+profile_variable_budget+safe_float(active_profile.get("family_support_monthly"))
    debt_pay= safe_float(active_profile.get("monthly_debt_payment"))
    debts=db_select("debt_accounts",limit=300)
    if debts: debt_pay=sum(safe_float(d.get("monthly_payment")) for d in debts)
    if baseline_income<=0:
        st.warning("Hãy khai báo thu nhập bình quân trong hồ sơ trước khi mô phỏng.")
    else:
        st.caption(f"Kịch bản cơ sở lấy từ hồ sơ: thu nhập {money(baseline_income)}, chi phí {money(baseline_expense)}, trả nợ {money(debt_pay)} mỗi tháng.")
        c1,c2=st.columns(2)
        with c1:
            income_change=st.slider("Thay đổi thu nhập (%)",-50,100,0,5)
            expense_change=st.slider("Thay đổi chi phí (%)",-50,100,0,5)
        with c2:
            extra_payment=st.number_input("Trả nợ thêm mỗi tháng (VNĐ)",min_value=0.0,value=0.0,step=250000.0)
            months=st.slider("Thời gian mô phỏng (tháng)",1,24,6)
        new_income=baseline_income*(1+income_change/100)
        new_expense=baseline_expense*(1+expense_change/100)
        net=new_income-new_expense-debt_pay-extra_payment
        metrics([("Thu nhập giả định",money(new_income),""),("Chi phí giả định",money(new_expense),""),("Dòng tiền ròng/tháng",money(net),"Sau khoản trả nợ"),("Tích lũy thay đổi trong kỳ",money(net*months),f"{months} tháng, chưa tính lãi suất")])
        if net<0: st.error("Kịch bản này tạo dòng tiền âm. Hãy thử giảm chi phí hoặc điều chỉnh mức trả nợ thêm.")
        else: st.success("Kịch bản này có dòng tiền dương theo các giả định bạn chọn.")
        scen=pd.DataFrame([{"Kịch bản":"Hiện tại","Thu nhập":baseline_income,"Chi phí":baseline_expense,"Trả nợ":debt_pay,"Dòng tiền":baseline_income-baseline_expense-debt_pay},{"Kịch bản":"Giả định","Thu nhập":new_income,"Chi phí":new_expense,"Trả nợ":debt_pay+extra_payment,"Dòng tiền":net}])
        st.plotly_chart(px.bar(scen,x="Kịch bản",y="Dòng tiền",color="Kịch bản",title="So sánh dòng tiền hiện tại và giả định"),use_container_width=True)

elif page == "🔥 Financial Habits":
    heading("Financial Habit Tracker", "Xây dựng thói quen tài chính nhỏ, đều đặn và có thể đo lường.")
    with st.form(f"habit_add_{uid}"):
        c1,c2=st.columns([2,1])
        with c1: habit_name=st.text_input("Tên thói quen",placeholder="Ví dụ: Ghi lại chi tiêu mỗi ngày")
        with c2:
            habit_category=st.selectbox("Nhóm",["Ghi chép","Tiết kiệm","Kiểm soát chi tiêu","Học tập tài chính"])
            target_week=st.number_input("Mục tiêu lần/tuần",1,7,5)
        add_habit=st.form_submit_button("＋ Tạo thói quen",type="primary",use_container_width=True)
    if add_habit:
        if habit_name.strip():
            insert_owned("financial_habits",{"name":habit_name.strip(),"category":habit_category,"target_per_week":int(target_week)})
            st.success("Đã tạo thói quen."); st.rerun()
        else: st.error("Hãy nhập tên thói quen.")
    try:
        habits=db_select("financial_habits",order=("created_at",False),limit=200)
        logs=db_select("habit_logs",order=("log_date",True),limit=1000)
        week_start=(date.today()-timedelta(days=date.today().weekday())).isoformat()
        week_logs=[x for x in logs if str(x.get("log_date",""))>=week_start and safe_float(x.get("completed"))==1]
        weekly_target=sum(int(safe_float(h.get("target_per_week"))) for h in habits)
        completion_rate=min(1.0,len(week_logs)/weekly_target) if weekly_target else 0.0
        metrics([("Thói quen đang theo dõi",str(len(habits)),""),("Lần hoàn thành tuần này",str(len(week_logs)),""),("Tiến độ mục tiêu tuần",f"{completion_rate:.0%}","")])
        if weekly_target:
            st.progress(completion_rate, text="Tiến độ hoàn thành mục tiêu thói quen tuần này")
        for h in habits:
            with st.container(border=True):
                st.markdown(f"**{h.get('name')}** · {h.get('category')} · mục tiêu {h.get('target_per_week')} lần/tuần")
                done_today=any(x.get("habit_id")==h.get("id") and x.get("log_date")==date.today().isoformat() and safe_float(x.get("completed"))==1 for x in logs)
                if done_today: st.success("Bạn đã hoàn thành hôm nay.")
                elif st.button("✓ Đánh dấu hoàn thành hôm nay",key=f"habit_done_{h['id']}"):
                    try:
                        db_insert("habit_logs",{"user_id":uid,"habit_id":h["id"],"log_date":date.today().isoformat(),"completed":1,"note":""})
                        st.rerun()
                    except Exception as exc:
                        if "unique" in str(exc).lower(): st.info("Thói quen đã được đánh dấu hôm nay.")
                        else: notify_error("Không lưu được nhật ký thói quen",exc)
                recent=[x for x in logs if x.get("habit_id")==h.get("id") and safe_float(x.get("completed"))==1]
                st.caption(f"Đã hoàn thành {len(recent)} lần tổng cộng.")
        if not habits: st.info("Chưa có thói quen. Hãy tạo thói quen đầu tiên ở phía trên.")
    except Exception as exc: notify_error("Không tải được thói quen tài chính",exc)

# =========================================================
# ORIGINAL 7 FINANCIAL TOOLS
# =========================================================
elif page == "— 7 CÔNG CỤ TÀI CHÍNH —":
    heading("7 công cụ tính toán tài chính", "Nhập các thông tin cần thiết để nhận kết quả tham khảo. Bạn có thể lưu kết quả vào lịch sử hồ sơ cá nhân.")
    st.info("Chọn nhóm **Phân tích và tính toán** ở menu bên trái, sau đó chọn một trong bảy công cụ. Mỗi công cụ có phần giải thích đầu trang để bạn biết cần nhập gì và đọc kết quả như thế nào.")

elif page == "⏱️ Rate Calculator":
    heading("Tính giá dịch vụ Freelancer", "Ước tính mức giá theo giờ và báo giá dự án dựa trên thu nhập mong muốn, chi phí và thời gian làm việc.")
    st.info("Cách hiểu: hệ thống ước tính doanh thu cần có để đạt thu nhập mong muốn sau chi phí và thuế, sau đó chia cho số giờ có thể tính phí.")
    c1,c2 = st.columns(2)
    with c1:
        target = st.number_input("Thu nhập mong muốn/tháng (VNĐ)", min_value=0.0, value=profile_income if profile_income > 0 else 25000000.0, step=500000.0, key=f"rate_target_{uid}_{profile_updated_key}")
        fixed = st.number_input("Chi phí cố định/tháng (VNĐ)", min_value=0.0, value=profile_fixed_expenses, step=100000.0, key=f"rate_fixed_{uid}_{profile_updated_key}")
        tax = st.slider("Tỷ lệ thuế dự kiến (%)",0,40,10)/100
    with c2:
        off = st.number_input("Ngày nghỉ/năm (gồm cuối tuần)",0,300,104)
        hours = st.number_input("Giờ làm/ngày",1.0,16.0,6.0)
        billable = st.slider("Tỷ lệ giờ tính phí (%)",10,100,65)/100
    available = max(1,((365-off)/12)*hours*billable)
    monthly_revenue = (target+fixed)/max(1-tax,.01)
    hourly = monthly_revenue/available
    metrics([("Doanh thu cần đạt",money(monthly_revenue),""),("Giá tối thiểu/giờ",money(hourly),""),("Giá tối thiểu/ngày",money(hourly*hours),"")])
    proj_hours = st.number_input("Số giờ dự án",1,5000,20)
    extra = st.slider("Dự phòng phát sinh (%)",0,100,15)
    suggested_quote = hourly*proj_hours*(1+extra/100)
    st.metric("Báo giá đề xuất",money(suggested_quote))
    if st.button("Lưu kết quả tính giá", key="save_rate_tool"):
        try:
            save_tool_record("rate_calculator","Tính giá Freelancer",{
                "target_income":target,"fixed_cost":fixed,"tax_rate":tax,
                "days_off":off,"hours_per_day":hours,"billable_ratio":billable,
                "hourly_rate":hourly,"daily_rate":hourly*hours,
                "project_hours":proj_hours,"suggested_quote":suggested_quote
            })
            st.success("Đã lưu kết quả.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "🧾 Thuế TNCN Freelancer":
    heading("Ước tính thuế thu nhập cá nhân", "Nhập doanh thu và các giả định của bạn để ước tính số thuế. Kết quả chỉ dùng để tham khảo.")
    st.info("Cách hiểu: nhập doanh thu, khoản giảm trừ, bảo hiểm và thuế suất giả định. Công cụ tính thu nhập tính thuế rồi ước tính số thuế tương ứng; cần đối chiếu quy định hiện hành cho trường hợp thực tế.")
    st.warning("Giả định khấu trừ tại nguồn theo ngưỡng và tỷ lệ do bạn nhập; không thay thế quyết toán thuế.")
    tax_default = profile_income if profile_income > 0 else 0.0
    st.caption("Doanh thu được gợi ý từ thu nhập bình quân trong hồ sơ nếu bạn đã khai báo; hãy thay bằng doanh thu freelance chịu thuế thực tế.")
    contracts = st.data_editor(pd.DataFrame([
        {"Hợp đồng":"Thu nhập freelance (điều chỉnh theo thực tế)","Doanh thu":tax_default,"Ngưỡng khấu trừ":2000000,"Tỷ lệ (%)":10}
    ]),num_rows="dynamic",use_container_width=True,key=f"tax_contracts_tool_{uid}_{profile_updated_key}")
    gross=0; withheld=0
    for _,r in contracts.iterrows():
        amount=safe_float(r.get("Doanh thu")); threshold=safe_float(r.get("Ngưỡng khấu trừ")); rate=safe_float(r.get("Tỷ lệ (%)"))/100
        gross+=amount
        if amount>=threshold and amount>0: withheld+=amount*rate
    a,b=st.columns(2)
    with a:
        deps=st.number_input("Số người phụ thuộc",0,20,0)
        self_d=st.number_input("Giảm trừ bản thân/tháng",min_value=0.0,value=11000000.0,step=500000.0)
        dep_d=st.number_input("Giảm trừ/người phụ thuộc/tháng",min_value=0.0,value=4400000.0,step=100000.0)
    with b:
        months=st.number_input("Số tháng có thu nhập",1,12,12)
        insurance=st.number_input("Bảo hiểm tự đóng/năm",min_value=0.0,value=0.0,step=100000.0)
        rate=st.slider("Thuế suất hiệu dụng (%)",0,35,10)/100
    taxable=max(0,gross-self_d*months-dep_d*deps*months-insurance)
    tax_due=taxable*rate
    metrics([("Doanh thu",money(gross),""),("Đã khấu trừ",money(withheld),""),("Thuế ước tính",money(tax_due),"")])
    diff=tax_due-withheld
    if diff>0: st.error(f"Ước tính cần nộp thêm: {money(diff)}")
    elif diff<0: st.success(f"Ước tính có thể được hoàn/đối trừ: {money(-diff)}")
    else: st.info("Thuế ước tính bằng số đã khấu trừ.")
    if st.button("Lưu kết quả ước tính thuế",key="save_tax_tool"):
        try:
            save_tool_record("pit_estimator",f"Ước tính thuế {date.today().year}",{
                "gross_income":gross,"withheld_tax":withheld,"taxable_income":taxable,
                "estimated_tax":tax_due,"additional_or_refund":diff
            })
            st.success("Đã lưu kết quả thuế.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "🫙 Chia dòng tiền":
    heading("Phân bổ khoản thu nhập", "Chia số tiền vừa nhận thành các quỹ như sinh hoạt, thuế, tiết kiệm và tái đầu tư.")
    st.info("Cách dùng: nhập số tiền vừa nhận, chọn chia theo tỷ lệ phần trăm hoặc số tiền cụ thể. Tổng phần đã phân bổ không nên vượt quá khoản tiền nhận được.")
    income=st.number_input("Khoản tiền vừa nhận (VNĐ)", min_value=0.0, value=profile_income if profile_income > 0 else 0.0, step=500000.0, key=f"income_split_amount_{uid}_{profile_updated_key}")
    if profile_income > 0:
        st.caption(f"Đã tự điền mức thu nhập bình quân trong hồ sơ: {money(profile_income)}. Hãy sửa thành khoản tiền thực tế vừa nhận nếu khác.")
    labels=["Quỹ thuế","Quỹ tháng thấp","Sinh hoạt","Tái đầu tư","Tiết kiệm"]
    mode=st.radio("Phân bổ theo",["Tỷ lệ (%)","Số tiền"],horizontal=True)
    if mode=="Tỷ lệ (%)":
        defaults=[10,25,40,15,10]; cols=st.columns(5); vals=[]
        for i,(col,label,default) in enumerate(zip(cols,labels,defaults)):
            with col: vals.append(st.number_input(label+" (%)",0.0,100.0,float(default),1.0,key=f"income_split_{i}"))
        amounts=[income*x/100 for x in vals]
        if sum(vals)>100: st.error("Tổng tỷ lệ vượt 100%.")
    else:
        cols=st.columns(5); amounts=[]
        for i,(col,label) in enumerate(zip(cols,labels)):
            with col:
                amounts.append(st.number_input(label+" (VNĐ)",min_value=0.0,value=0.0,step=100000.0,key=f"income_amt_{i}"))
    df=pd.DataFrame({"Quỹ":labels,"Số tiền":amounts})
    metrics([("Tổng nhận",money(income),""),("Đã phân bổ",money(sum(amounts)),""),("Còn lại",money(income-sum(amounts)),"")])
    st.dataframe(df,use_container_width=True,hide_index=True)
    plot_pie(df,"Quỹ","Số tiền","Cơ cấu phân bổ")
    if st.button("Lưu phương án phân bổ",key="save_split_tool"):
        try:
            save_tool_record("income_split","Phân bổ dòng tiền",{
                "received_amount":income,
                "allocations":dict(zip(labels,[float(x) for x in amounts]))
            })
            st.success("Đã lưu phương án phân bổ.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "📄 Báo giá & Invoice":
    heading("Lập báo giá cho khách hàng", "Nhập hạng mục, số lượng và đơn giá để tính tổng tiền cần báo cho khách hàng.")
    st.info("Cách dùng: điền thông tin người bán và khách hàng, cập nhật từng hạng mục. Hệ thống tính thành tiền, VAT và tổng thanh toán.")
    a,b=st.columns(2)
    with a:
        provider=st.text_input("Tên cá nhân / đơn vị cung cấp dịch vụ","Tên studio của bạn")
        customer=st.text_input("Khách hàng")
        contact=st.text_input("Thông tin liên hệ")
    with b:
        code=st.text_input("Mã báo giá",f"QT-{date.today():%Y%m%d}")
        bank=st.text_input("Thông tin chuyển khoản")
        vat=st.number_input("VAT (%)",0.0,30.0,0.0,.5)
    items=st.data_editor(pd.DataFrame([
        {"Hạng mục":"Thiết kế bộ nhận diện","Số lượng":1,"Đơn giá":5000000},
        {"Hạng mục":"Thiết kế ấn phẩm","Số lượng":3,"Đơn giá":800000}
    ]),num_rows="dynamic",use_container_width=True,key="quote_items_tool")
    items["Số lượng"]=pd.to_numeric(items["Số lượng"],errors="coerce").fillna(0)
    items["Đơn giá"]=pd.to_numeric(items["Đơn giá"],errors="coerce").fillna(0)
    items["Thành tiền"]=items["Số lượng"]*items["Đơn giá"]
    subtotal=items["Thành tiền"].sum(); vat_amt=subtotal*vat/100
    st.markdown(f"**{provider}**  \nKhách hàng: {customer}  \nLiên hệ: {contact}  \nMã: {code}  \nChuyển khoản: {bank}")
    st.dataframe(items,use_container_width=True,hide_index=True)
    metrics([("Tạm tính",money(subtotal),""),("VAT",money(vat_amt),""),("Tổng thanh toán",money(subtotal+vat_amt),"")])
    if st.button("Lưu báo giá vào lịch sử",key="save_quote_tool"):
        try:
            save_tool_record("quote",code,{
                "provider":provider,"customer":customer,"contact":contact,"bank":bank,
                "items":items.to_dict(orient="records"),"vat_percent":vat,
                "subtotal":float(subtotal),"vat_amount":float(vat_amt),
                "total":float(subtotal+vat_amt)
            })
            st.success("Đã lưu báo giá.")
        except Exception as e: notify_error("Không lưu được báo giá",e)

elif page == "⚖️ Personal Budget Split":
    heading("Phân bổ ngân sách cá nhân 50/30/20", "Tính cách chia thu nhập hàng tháng thành ba nhóm: nhu cầu thiết yếu, mong muốn cá nhân và tiết kiệm/trả nợ.")
    st.info("Quy tắc tham khảo: 50% cho nhu cầu thiết yếu, 30% cho mong muốn cá nhân và 20% cho tiết kiệm hoặc trả nợ. Bạn có thể thay đổi tỷ lệ để phù hợp với tình hình thực tế.")
    monthly_income = st.number_input(
        "Thu nhập thực nhận mỗi tháng (VNĐ)", min_value=0.0,
        value=profile_income if profile_income > 0 else 0.0,
        step=500000.0, format="%.0f", key=f"split_503020_income_{uid}_{profile_updated_key}"
    )
    if profile_income > 0:
        st.caption(f"Tự lấy thu nhập bình quân từ Hồ sơ cá nhân: {money(profile_income)}. Bạn có thể thay đổi nếu thu nhập tháng này khác mức bình quân.")
    else:
        st.warning("Bạn chưa khai báo thu nhập trong Hồ sơ cá nhân; nhập số tiền bên dưới hoặc cập nhật hồ sơ để tự điền ở lần sau.")
    c1, c2, c3 = st.columns(3)
    with c1:
        essential_pct = st.number_input("Nhu cầu thiết yếu (%)", min_value=0.0, max_value=100.0, value=50.0, step=1.0)
    with c2:
        personal_pct = st.number_input("Mong muốn cá nhân (%)", min_value=0.0, max_value=100.0, value=30.0, step=1.0)
    with c3:
        saving_pct = st.number_input("Tiết kiệm / trả nợ (%)", min_value=0.0, max_value=100.0, value=20.0, step=1.0)
    total_pct = essential_pct + personal_pct + saving_pct
    if abs(total_pct - 100) > 0.001:
        st.warning(f"Tổng tỷ lệ hiện tại là {total_pct:.1f}%. Hãy điều chỉnh để tổng bằng 100%.")
    else:
        budget = pd.DataFrame([
            {"Nhóm ngân sách": "Nhu cầu thiết yếu", "Tỷ lệ": essential_pct, "Ngân sách đề xuất": monthly_income * essential_pct / 100},
            {"Nhóm ngân sách": "Mong muốn cá nhân", "Tỷ lệ": personal_pct, "Ngân sách đề xuất": monthly_income * personal_pct / 100},
            {"Nhóm ngân sách": "Tiết kiệm / trả nợ", "Tỷ lệ": saving_pct, "Ngân sách đề xuất": monthly_income * saving_pct / 100},
        ])
        metrics([
            ("Thiết yếu", money(monthly_income * essential_pct / 100), f"{essential_pct:.0f}% thu nhập"),
            ("Mong muốn", money(monthly_income * personal_pct / 100), f"{personal_pct:.0f}% thu nhập"),
            ("Tiết kiệm / trả nợ", money(monthly_income * saving_pct / 100), f"{saving_pct:.0f}% thu nhập"),
        ])
        st.dataframe(budget, use_container_width=True, hide_index=True)
        plot_pie(budget, "Nhóm ngân sách", "Ngân sách đề xuất", "Phân bổ thu nhập cá nhân")
        st.caption("Đây là tỷ lệ tham khảo. Người dùng nên điều chỉnh dựa trên chi phí thực tế, nợ phải trả và mục tiêu cá nhân.")
        if st.button("Lưu phương án ngân sách cá nhân", key="save_personal_budget"):
            try:
                save_tool_record("personal_budget_50_30_20", "Phân bổ ngân sách cá nhân", {
                    "monthly_income": float(monthly_income),
                    "essential_percent": float(essential_pct),
                    "personal_percent": float(personal_pct),
                    "saving_percent": float(saving_pct),
                    "budget": budget.to_dict(orient="records"),
                })
                st.success("Đã lưu phương án vào lịch sử hồ sơ của bạn.")
            except Exception as e:
                notify_error("Không lưu được phương án", e)

elif page == "🎯 Personal Expense Plan":
    heading("Dự trù chi phí mục tiêu cá nhân", "Lập danh sách các khoản tiền bạn dự kiến cần chi cho một kế hoạch cá nhân và tính tổng ngân sách cần chuẩn bị.")
    plan_name = st.text_input("Tên kế hoạch", value="Kế hoạch cá nhân của tôi", placeholder="Ví dụ: Du lịch, học tập, mua laptop, chuyển nhà")
    flexible_default = profile_variable_budget if profile_variable_budget > 0 else 0.0
    defaults = pd.DataFrame([
        {"Khoản chi": "Chi phí linh hoạt theo hồ sơ", "Dự toán (VNĐ)": flexible_default},
        {"Khoản chi": "Chi phí phát sinh", "Dự toán (VNĐ)": 0},
    ])
    st.caption("Đã gợi ý ngân sách linh hoạt từ hồ sơ cá nhân. Bạn có thể thêm hoặc sửa các khoản theo kế hoạch cụ thể.")
    costs = st.data_editor(defaults, num_rows="dynamic", use_container_width=True, key="personal_expense_plan_editor")
    costs["Dự toán (VNĐ)"] = pd.to_numeric(costs["Dự toán (VNĐ)"], errors="coerce").fillna(0).clip(lower=0)
    reserve = st.slider("Tỷ lệ dự phòng (%)", 0, 50, 10)
    subtotal = float(costs["Dự toán (VNĐ)"].sum())
    contingency = subtotal * reserve / 100
    total = subtotal + contingency
    metrics([("Tổng các khoản", money(subtotal), "Tổng chi phí bạn đã nhập"), ("Khoản dự phòng", money(contingency), f"{reserve}% dự phòng"), ("Ngân sách cần chuẩn bị", money(total), "Tổng dự toán")])
    if not costs.empty:
        plot_pie(costs, "Khoản chi", "Dự toán (VNĐ)", f"Cơ cấu chi phí: {plan_name}")
    if st.button("Lưu kế hoạch chi phí cá nhân", key="save_personal_expense_plan"):
        try:
            save_tool_record("personal_expense_plan", f"Dự trù: {plan_name}", {
                "plan_name": plan_name,
                "items": costs.to_dict(orient="records"),
                "reserve_percent": int(reserve),
                "subtotal": subtotal,
                "total": total,
            })
            st.success("Đã lưu kế hoạch vào hồ sơ cá nhân của bạn.")
        except Exception as e:
            notify_error("Không lưu được kế hoạch", e)

elif page == "🌱 Goal Savings Calculator":
    heading("Tính số tiền tiết kiệm mỗi tháng", "Tính khoản cần dành ra hàng tháng để đạt mục tiêu trong thời gian bạn lựa chọn.")
    st.info("Cách tính: lấy số tiền mục tiêu trừ số tiền đã có, sau đó ước tính khoản góp đều mỗi tháng theo thời gian và lãi suất giả định.")
    a,b=st.columns(2)
    with a:
        goal=st.number_input("Số tiền mục tiêu",min_value=0.0,value=500000000.0,step=5000000.0)
        current=st.number_input("Số tiền hiện có", min_value=0.0, value=profile_savings, step=1000000.0, key=f"goal_calc_current_{uid}_{profile_updated_key}")
    with b:
        months=st.number_input("Thời gian (tháng)",1,600,36)
        rate=st.number_input("Lãi suất giả định (%/năm)",0.0,30.0,4.0,.5)/100
    remaining=max(0,goal-current); r=rate/12
    monthly=remaining/months if r==0 else (remaining*r/((1+r)**months-1) if remaining else 0)
    metrics([("Còn thiếu",money(remaining),""),("Cần góp/tháng",money(monthly),""),("Tổng góp trong kỳ",money(monthly*months),"")])
    balance=current; rows=[{"Tháng":0,"Số dư":balance}]
    for m in range(1,int(months)+1):
        balance=balance*(1+r)+monthly; rows.append({"Tháng":m,"Số dư":balance})
    plot_line(pd.DataFrame(rows),"Tháng","Số dư","Lộ trình tích lũy")
    if st.button("Lưu lộ trình tích lũy",key="save_goal_savings_tool"):
        try:
            save_tool_record("goal_savings","Lộ trình tích lũy",{
                "target":goal,"current":current,"months":months,
                "annual_rate":rate,"monthly_contribution":float(monthly)
            })
            st.success("Đã lưu lộ trình.")
        except Exception as e: notify_error("Không lưu được",e)

# =========================================================
# SMART TRANSACTION INPUT – quick templates, one-confirmation workflow
# =========================================================
elif page == "⚡ Smart Transaction Input":
    heading("Nhập giao dịch nhanh", "Ghi nhận một khoản thu hoặc chi trong vài giây. Chọn mẫu để hệ thống tự điền tên và danh mục; bạn chỉ cần kiểm tra số tiền rồi xác nhận.")
    templates = {
        "Ăn uống": ("expense", "Ăn uống", "Bữa ăn"),
        "Di chuyển": ("expense", "Di chuyển", "Xăng xe / đi lại"),
        "Mua sắm": ("expense", "Mua sắm", "Mua sắm cá nhân"),
        "Hóa đơn": ("expense", "Hóa đơn", "Thanh toán hóa đơn"),
        "Lương": ("income", "Lương", "Lương tháng"),
        "Freelance": ("income", "Freelance", "Thu nhập dự án"),
        "Khác": ("expense", "Khác", "Giao dịch khác"),
    }
    chosen_template = st.selectbox("Chọn mẫu giao dịch", list(templates), key="quick_tx_template")
    t_kind, t_category, t_title = templates[chosen_template]
    with st.form("quick_transaction_form", clear_on_submit=True):
        a,b = st.columns(2)
        with a:
            quick_kind = st.radio("Loại giao dịch", ["Chi tiêu", "Thu nhập"], index=0 if t_kind == "expense" else 1, horizontal=True)
            quick_title = st.text_input("Tên giao dịch", value=t_title)
            quick_amount = st.number_input("Số tiền (VNĐ)", min_value=0.0, value=0.0, step=10000.0, format="%.0f")
        with b:
            quick_categories = ["Ăn uống", "Nhà ở", "Di chuyển", "Mua sắm", "Giải trí", "Sức khỏe", "Giáo dục", "Hóa đơn", "Du lịch", "Lương", "Freelance", "Kinh doanh", "Hoa hồng", "Thưởng", "Khác"]
            quick_category = st.selectbox("Danh mục", quick_categories, index=quick_categories.index(t_category) if t_category in quick_categories else 0)
            quick_date = st.date_input("Ngày phát sinh", value=date.today())
            quick_note = st.text_input("Ghi chú (không bắt buộc)")
        quick_save = st.form_submit_button("Lưu giao dịch", type="primary", use_container_width=True)
    if quick_save:
        if not quick_title.strip() or quick_amount <= 0:
            st.error("Nhập tên giao dịch và số tiền lớn hơn 0 trước khi lưu.")
        else:
            try:
                insert_owned("transactions", {"title": quick_title.strip(), "kind": "income" if quick_kind == "Thu nhập" else "expense", "amount": quick_amount, "category": quick_category, "transaction_date": quick_date.isoformat(), "note": quick_note})
                st.success("Đã lưu giao dịch. Các báo cáo và cảnh báo sẽ tự cập nhật.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được giao dịch", e)
    st.caption("Lưu ý: mẫu chỉ giúp điền nhanh, không tự tạo giao dịch. FINANCELIFE chỉ ghi dữ liệu sau khi bạn nhấn Lưu giao dịch.")
    try:
        recent = db_select("transactions", order=("transaction_date", True), limit=5)
        if recent:
            st.markdown("#### 5 giao dịch gần đây")
            rdf = pd.DataFrame(recent)
            rdf["Loại"] = rdf["kind"].map({"income":"Thu nhập", "expense":"Chi tiêu"})
            st.dataframe(rdf[["transaction_date", "title", "Loại", "category", "amount"]], use_container_width=True, hide_index=True)
    except Exception as e:
        notify_error("Không tải được giao dịch gần đây", e)

# =========================================================
# FINANCIAL ALERT CENTER – actionable alerts from saved data
# =========================================================
elif page == "🔔 Financial Alert Center":
    heading("Trung tâm cảnh báo tài chính", "Một nơi tổng hợp những việc bạn nên chú ý. Cảnh báo được tạo từ dữ liệu đã lưu, không tự thay đổi giao dịch hay ngân sách.")
    today = date.today(); month_key = today.strftime("%Y-%m")
    alerts = []
    try:
        txs = db_select("transactions", limit=2000)
        budgets_now = db_select("budgets", filters=[("eq", ("budget_month", month_key))], limit=500)
        debt_rows = db_select("debt_accounts", limit=500)
        df = pd.DataFrame(txs)
        if not df.empty:
            df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
            df = df[df["transaction_date"].astype(str).str.startswith(month_key)]
        spent_by_cat = df[df["kind"] == "expense"].groupby("category")["amount"].sum().to_dict() if not df.empty else {}
        for bgt in budgets_now:
            cap = safe_float(bgt.get("planned_amount")); used = safe_float(spent_by_cat.get(bgt.get("category"), 0))
            ratio = used / cap if cap > 0 else 0
            if cap > 0 and ratio >= 1:
                alerts.append(("critical", "Đã vượt ngân sách", f"{bgt.get('category')}: đã chi {money(used)}, vượt hạn mức {money(cap)}."))
            elif cap > 0 and ratio >= .8:
                alerts.append(("warning", "Sắp chạm ngân sách", f"{bgt.get('category')}: đã dùng {ratio:.0%} ngân sách ({money(used)} / {money(cap)})."))
        due_soon = []
        for d in debt_rows:
            due_day = int(safe_float(d.get("due_day"), 1) or 1)
            due_day = max(1, min(due_day, 28))
            due_date = today.replace(day=due_day)
            if due_date < today:
                next_month = (today.replace(day=1) + timedelta(days=32)).replace(day=1)
                due_date = next_month.replace(day=min(due_day, 28))
            days = (due_date - today).days
            if safe_float(d.get("current_balance")) > 0 and 0 <= days <= 7:
                due_soon.append((d.get("name") or "Khoản nợ", days, safe_float(d.get("monthly_payment"))))
        for name, days, payment in due_soon:
            alerts.append(("warning", "Khoản nợ sắp đến hạn", f"{name}: còn {days} ngày; khoản trả định kỳ khai báo {money(payment)}."))
        reserve = safe_float(active_profile.get("emergency_fund"))
        essentials = safe_float(active_profile.get("fixed_expenses")) + safe_float(active_profile.get("family_support_monthly")) + safe_float(active_profile.get("monthly_debt_payment"))
        target_reserve = essentials * 3
        if essentials > 0 and reserve < target_reserve:
            alerts.append(("warning", "Quỹ dự phòng chưa đạt mốc 3 tháng", f"Hiện có {money(reserve)}; mốc tham khảo 3 tháng nghĩa vụ thiết yếu là {money(target_reserve)}."))
        if not budgets_now:
            alerts.append(("info", "Chưa có ngân sách tháng này", "Tạo ngân sách để FINANCELIFE có thể theo dõi mức sử dụng và cảnh báo sớm."))
        if not alerts:
            st.success("Chưa phát hiện cảnh báo từ dữ liệu hiện có. Hãy tiếp tục cập nhật giao dịch để kết quả sát thực tế hơn.")
        else:
            for level, title, detail in alerts:
                if level == "critical": st.error(f"**{title}** — {detail}")
                elif level == "warning": st.warning(f"**{title}** — {detail}")
                else: st.info(f"**{title}** — {detail}")
        st.markdown("#### Việc nên làm tiếp theo")
        st.write("1. Mở Ngân sách cá nhân để điều chỉnh hạn mức nếu cần.\n2. Kiểm tra khoản nợ và lịch đến hạn.\n3. Ưu tiên bổ sung quỹ dự phòng từ phần dòng tiền còn lại.")
        st.caption("Cảnh báo dựa trên dữ liệu bạn đã nhập; ngày đến hạn hoặc số dư không được khai báo sẽ không thể tạo cảnh báo chính xác.")
    except Exception as e:
        notify_error("Không tổng hợp được cảnh báo", e)

# =========================================================
# GOAL PRIORITY PLANNER – transparent and user-overridable ranking
# =========================================================
elif page == "🎯 Goal Priority Planner":
    heading("Ưu tiên mục tiêu tài chính", "FINANCELIFE gợi ý thứ tự dựa trên thời hạn, tiến độ và dòng tiền. Đây là gợi ý hỗ trợ ra quyết định, bạn có thể thay đổi thứ tự theo hoàn cảnh thực tế.")
    try:
        goals = db_select("goals", order=("due_date", False), limit=500)
        txs = db_select("transactions", limit=2000)
        txdf = pd.DataFrame(txs)
        this_month = date.today().strftime("%Y-%m")
        if not txdf.empty:
            txdf["amount"] = pd.to_numeric(txdf["amount"], errors="coerce").fillna(0)
            txdf = txdf[txdf["transaction_date"].astype(str).str.startswith(this_month)]
            inc = float(txdf.loc[txdf["kind"] == "income", "amount"].sum())
            exp = float(txdf.loc[txdf["kind"] == "expense", "amount"].sum())
            surplus = inc - exp
        else:
            surplus = profile_income - profile_fixed_expenses - profile_variable_budget - safe_float(active_profile.get("family_support_monthly")) - safe_float(active_profile.get("monthly_debt_payment"))
        if not goals:
            st.info("Bạn chưa có mục tiêu nào. Hãy tạo mục tiêu trong mục Mục tiêu tiết kiệm; trang này sẽ tự xếp hạng sau khi có dữ liệu.")
        else:
            scored=[]
            for g in goals:
                target=max(0,safe_float(g.get("target_amount"))); saved=max(0,safe_float(g.get("saved_amount")))
                progress=min(saved/target,1) if target else 0
                due=str(g.get("due_date") or "")[:10]
                days=None
                try: days=(date.fromisoformat(due)-date.today()).days if due else None
                except Exception: pass
                urgency=30 if days is not None and days <= 30 else 20 if days is not None and days <= 90 else 10 if days is not None and days <= 365 else 0
                importance=20 if any(k in str(g.get("goal_type","")).lower() for k in ["khẩn", "học", "nợ", "nhà", "sức khỏe"]) else 10
                feasibility=20 if surplus > 0 and target-saved <= surplus*12 else 5 if surplus > 0 else 0
                score=urgency+importance+feasibility+progress*20
                scored.append({"Mục tiêu":g.get("name"),"Loại":g.get("goal_type"),"Tiến độ":f"{progress:.0%}","Còn thiếu":target-saved,"Hạn hoàn thành":due or "Chưa đặt", "Điểm ưu tiên":round(score),"_id":g.get("id")})
            ranked=sorted(scored,key=lambda x:x["Điểm ưu tiên"],reverse=True)
            for i,g in enumerate(ranked,1):
                with st.container(border=True):
                    c1,c2=st.columns([4,1]); c1.markdown(f"**{i}. {g['Mục tiêu']}**")
                    c1.caption(f"{g['Loại'] or 'Mục tiêu cá nhân'} • Tiến độ {g['Tiến độ']} • Hạn: {g['Hạn hoàn thành']}")
                    c2.metric("Điểm gợi ý",g["Điểm ưu tiên"])
                    c1.write(f"Số tiền còn thiếu: {money(g['Còn thiếu'])}")
            st.caption("Điểm ưu tiên là quy tắc tham khảo (thời hạn 30%, mức độ thiết yếu 20%, khả năng dòng tiền 20%, tiến độ 20% và phần còn lại theo tính cấp thiết). Không phải đánh giá tuyệt đối; hãy ưu tiên nghĩa vụ thiết yếu và tình huống cá nhân trước.")
            st.metric("Dòng tiền tháng ước tính / đã ghi nhận", money(surplus), help="Dùng giao dịch thực tế tháng này; nếu chưa có giao dịch thì dùng mức nền hồ sơ.")
    except Exception as e:
        notify_error("Không xếp hạng được mục tiêu", e)

# =========================================================
# MONTHLY AUTO REVIEW – current month vs previous month
# =========================================================
elif page == "🗓️ Monthly Auto Review":
    heading("Đánh giá tài chính tháng", "Tự động tổng kết tháng hiện tại, so sánh với tháng trước và đưa ra gợi ý điều chỉnh. Báo cáo chỉ dựa trên giao dịch thực tế đã lưu.")
    try:
        rows=db_select("transactions",order=("transaction_date",True),limit=2000)
        df=pd.DataFrame(rows)
        current=date.today().replace(day=1)
        previous=(current-timedelta(days=1)).replace(day=1)
        def month_summary(frame, key):
            part=frame[frame["transaction_date"].astype(str).str.startswith(key)] if not frame.empty else pd.DataFrame()
            income=float(part.loc[part["kind"]=="income","amount"].sum()) if not part.empty else 0.0
            expense=float(part.loc[part["kind"]=="expense","amount"].sum()) if not part.empty else 0.0
            return income,expense,income-expense,part
        if not df.empty:
            df["amount"]=pd.to_numeric(df["amount"],errors="coerce").fillna(0)
        ci,ce,cb,cdf=month_summary(df,current.strftime("%Y-%m"))
        pi,pe,pb,pdf=month_summary(df,previous.strftime("%Y-%m"))
        metrics([("Thu tháng này",money(ci),"Giao dịch thu đã ghi nhận."),("Chi tháng này",money(ce),"Giao dịch chi đã ghi nhận."),("Dòng tiền ròng",money(cb),"Thu trừ chi thực tế."),("Tháng trước",money(pb),"Dòng tiền ròng tháng trước.")])
        if not cdf.empty:
            st.markdown("#### Cơ cấu chi tiêu tháng này")
            cat=cdf[cdf["kind"]=="expense"].groupby("category",as_index=False)["amount"].sum().sort_values("amount",ascending=False)
            if not cat.empty: st.dataframe(cat,use_container_width=True,hide_index=True)
        st.markdown("#### Nhận xét và đề xuất cho tháng tới")
        recommendations=[]
        if cb<0: recommendations.append("Dòng tiền tháng này đang âm: rà soát chi tiêu không thiết yếu và xác định khoản có thể hoãn.")
        elif ci>0 and ce/ci>=.8: recommendations.append("Tỷ lệ chi/thu từ 80% trở lên: đặt giới hạn cho 1–2 nhóm chi linh hoạt lớn nhất.")
        elif ci>0: recommendations.append("Dòng tiền đang dương: chuyển một phần thặng dư sang quỹ dự phòng hoặc mục tiêu quan trọng.")
        else: recommendations.append("Chưa có giao dịch thu thực tế trong tháng: hãy cập nhật giao dịch để báo cáo phản ánh đúng tình hình.")
        if pi>0 and ci<pi: recommendations.append("Thu nhập ghi nhận thấp hơn tháng trước: kiểm tra các nguồn thu biến động và chuẩn bị ngân sách thận trọng.")
        if pe>0 and ce>pe: recommendations.append("Chi tiêu cao hơn tháng trước: xem nhóm danh mục tăng mạnh trước khi điều chỉnh toàn bộ ngân sách.")
        for rec in recommendations: st.info(rec)
        st.caption(f"Kỳ so sánh: {current.strftime('%m/%Y')} với {previous.strftime('%m/%Y')}. Nếu tháng chưa kết thúc, số liệu tháng này là tạm thời và có thể thay đổi khi bạn thêm giao dịch.")
        if st.button("Tải báo cáo tháng dạng CSV",type="secondary"):
            export=cdf[[c for c in ["transaction_date","title","kind","category","amount","note"] if c in cdf.columns]]
            st.download_button("Tải CSV",export.to_csv(index=False).encode("utf-8-sig"),file_name=f"financelife_review_{current.strftime('%Y_%m')}.csv",mime="text/csv")
    except Exception as e:
        notify_error("Không tạo được đánh giá tháng",e)

# =========================================================
# PROFILE
# =========================================================
elif page == "⚙️ Hồ sơ & Tài khoản" or page == "👤 Hồ sơ tài chính cá nhân":
    heading("Hồ sơ tài chính cá nhân", "Khai báo thông tin nền một lần. Các công cụ như ngân sách, 50/30/20 và tính giá dịch vụ sẽ tự lấy số liệu ở đây làm mặc định.")
    st.info("Hồ sơ lưu các mức bình quân/ước tính (ví dụ thu nhập trung bình và chi phí cố định). Bạn không cần nhập lại các mức này ở từng công cụ. Riêng giao dịch thu – chi là khoản thực tế theo ngày, nên cần ghi nhận riêng để báo cáo không bị tính trùng.")
    profile_rows=db_select("profiles",filters=[("eq",("user_id",uid))],limit=1)
    profile=profile_rows[0] if profile_rows else {}
    if profile:
        metrics([
            ("Thu nhập bình quân", money(profile.get("monthly_income")), "Được dùng làm mặc định cho công cụ tính toán."),
            ("Chi phí cố định", money(profile.get("fixed_expenses")), "Dùng làm dữ liệu nền cho ngân sách."),
            ("Tiết kiệm hiện có", money(profile.get("savings_balance")), "Được dùng làm số dư ban đầu cho công cụ tiết kiệm."),
        ])
    with st.form("profile_form"):
        st.markdown("#### 1. Thông tin cơ bản")
        c1,c2=st.columns(2)
        with c1:
            display=st.text_input("Tên hiển thị",value=profile.get("display_name",""))
            age_range=st.selectbox("Nhóm tuổi",["Chưa chọn","Dưới 22","22–25","26–30","31–40","41–50","Trên 50"],index=["Chưa chọn","Dưới 22","22–25","26–30","31–40","41–50","Trên 50"].index(profile.get("age_range") or "Chưa chọn"))
            occupation=st.selectbox("Nghề nghiệp",["Chưa chọn","Sinh viên","Nhân viên văn phòng","Freelancer","Creator","Kinh doanh tự do","Chủ doanh nghiệp","Nội trợ","Khác"],index=["Chưa chọn","Sinh viên","Nhân viên văn phòng","Freelancer","Creator","Kinh doanh tự do","Chủ doanh nghiệp","Nội trợ","Khác"].index(profile.get("occupation") or "Chưa chọn"))
        with c2:
            income_source=st.selectbox("Nguồn thu nhập chính",["Chưa chọn","Lương cố định","Freelance / dự án","Kinh doanh","Hoa hồng","Nhiều nguồn thu","Chưa có thu nhập"],index=["Chưa chọn","Lương cố định","Freelance / dự án","Kinh doanh","Hoa hồng","Nhiều nguồn thu","Chưa có thu nhập"].index(profile.get("income_source") or "Chưa chọn"))
            income_stability=st.selectbox("Độ ổn định thu nhập",["Chưa chọn","Ổn định","Biến động nhẹ","Biến động mạnh","Theo mùa / dự án"],index=["Chưa chọn","Ổn định","Biến động nhẹ","Biến động mạnh","Theo mùa / dự án"].index(profile.get("income_stability") or "Chưa chọn"))
            dependents=st.number_input("Số người phụ thuộc tài chính",0,20,int(safe_float(profile.get("dependents"))))
        st.markdown("#### 2. Tình trạng gia đình")
        family_options=["Chưa lập gia đình","Đã lập gia đình","Đang sống cùng gia đình/người thân","Khác","Không muốn cung cấp"]
        current_family=profile.get("family_status") or "Chưa lập gia đình"
        if current_family not in family_options:
            current_family="Chưa lập gia đình"
        family_status=st.selectbox("Bạn đã có gia đình chưa? / Tình trạng gia đình",family_options,index=family_options.index(current_family),help="Thông tin này giúp điều chỉnh phân tích chi phí và nghĩa vụ tài chính cá nhân; không tạo tài khoản chung với người thân.")
        family_cols=st.columns(2)
        with family_cols[0]:
            children_count=st.number_input("Số con (nếu có)",0,15,int(safe_float(profile.get("children_count"))),help="Chỉ dùng làm bối cảnh phân tích, không bắt buộc.")
        with family_cols[1]:
            family_support_monthly=st.number_input("Khoản đóng góp/hỗ trợ gia đình mỗi tháng (VNĐ)",min_value=0.0,value=safe_float(profile.get("family_support_monthly")),step=250000.0,help="Nhập riêng khoản hỗ trợ gia đình; không tính trùng trong chi phí thiết yếu bên dưới.")
        st.markdown("#### 3. Thu nhập và nghĩa vụ tài chính (VNĐ)")
        c1,c2,c3=st.columns(3)
        with c1:
            monthly_income=st.number_input("Thu nhập trung bình/tháng",min_value=0.0,value=safe_float(profile.get("monthly_income")),step=500000.0)
            fixed_expenses=st.number_input("Chi phí thiết yếu cá nhân/tháng (chưa gồm hỗ trợ gia đình)",min_value=0.0,value=safe_float(profile.get("fixed_expenses")),step=250000.0)
        with c2:
            variable_budget=st.number_input("Ngân sách chi linh hoạt/tháng",min_value=0.0,value=safe_float(profile.get("variable_budget")),step=250000.0)
            monthly_debt_payment=st.number_input("Khoản trả nợ/tháng",min_value=0.0,value=safe_float(profile.get("monthly_debt_payment")),step=250000.0)
        with c3:
            debt_balance=st.number_input("Tổng dư nợ hiện tại",min_value=0.0,value=safe_float(profile.get("debt_balance")),step=1000000.0)
            savings_balance=st.number_input("Tiền tiết kiệm hiện có",min_value=0.0,value=safe_float(profile.get("savings_balance")),step=1000000.0)
        emergency_fund=st.number_input("Quỹ dự phòng riêng hiện có",min_value=0.0,value=safe_float(profile.get("emergency_fund")),step=500000.0)
        st.caption("Khoản hỗ trợ gia đình được khai báo riêng ở phần trên. Vì vậy, khi nhập chi phí thiết yếu bên dưới, không cộng lại khoản hỗ trợ gia đình để tránh tính trùng.")
        st.markdown("#### 4. Mục tiêu và khẩu vị tài chính")
        c1,c2=st.columns(2)
        with c1:
            financial_priority=st.selectbox("Mục tiêu ưu tiên",["Chưa chọn","Ổn định chi tiêu","Trả hết nợ","Tạo quỹ khẩn cấp","Mua nhà","Mua xe","Học tập / phát triển nghề nghiệp","Mục tiêu cá nhân khác","Đầu tư dài hạn","Nghỉ hưu sớm"],index=["Chưa chọn","Ổn định chi tiêu","Trả hết nợ","Tạo quỹ khẩn cấp","Mua nhà","Mua xe","Học tập / phát triển nghề nghiệp","Mục tiêu cá nhân khác","Đầu tư dài hạn","Nghỉ hưu sớm"].index(profile.get("financial_priority") or "Chưa chọn"))
            goal_horizon=st.selectbox("Thời hạn mục tiêu",["Chưa chọn","Dưới 1 năm","1–3 năm","3–5 năm","Trên 5 năm"],index=["Chưa chọn","Dưới 1 năm","1–3 năm","3–5 năm","Trên 5 năm"].index(profile.get("goal_horizon") or "Chưa chọn"))
        with c2:
            risk_profile=st.selectbox("Khẩu vị rủi ro",["Chưa chọn","Thận trọng","Cân bằng","Tăng trưởng"],index=["Chưa chọn","Thận trọng","Cân bằng","Tăng trưởng"].index(profile.get("risk_profile") or "Chưa chọn"))
        st.markdown("#### 5. Ảnh cá nhân và ghi chú")
        avatar=st.file_uploader("Ảnh đại diện (PNG/JPG/WEBP)",type=["png","jpg","jpeg","webp"])
        profile_note=st.text_area("Thông tin bổ sung (không bắt buộc)",value=profile.get("profile_note",""),placeholder="Ví dụ: thu nhập thường tăng vào cuối năm, đang tiết kiệm để học thêm...")
        save=st.form_submit_button("Lưu hồ sơ tài chính",type="primary",use_container_width=True)
    if save:
        try:
            avatar_path=upload_private_image(avatar,"avatars") if avatar else profile.get("avatar_path")
            payload={
                "user_id":uid,"display_name":display,"avatar_path":avatar_path,
                "age_range":None if age_range=="Chưa chọn" else age_range,
                "occupation":None if occupation=="Chưa chọn" else occupation,
                "income_source":None if income_source=="Chưa chọn" else income_source,
                "income_stability":None if income_stability=="Chưa chọn" else income_stability,
                "dependents":dependents,"family_status":family_status,
                "children_count":children_count,"family_support_monthly":family_support_monthly,
                "monthly_income":monthly_income,
                "fixed_expenses":fixed_expenses,"variable_budget":variable_budget,
                "monthly_debt_payment":monthly_debt_payment,"debt_balance":debt_balance,
                "savings_balance":savings_balance,"emergency_fund":emergency_fund,
                "financial_priority":None if financial_priority=="Chưa chọn" else financial_priority,
                "goal_horizon":None if goal_horizon=="Chưa chọn" else goal_horizon,
                "risk_profile":None if risk_profile=="Chưa chọn" else risk_profile,
                "profile_note":profile_note
            }
            if profile:
                db_execute("""UPDATE profiles SET display_name=%s, avatar_path=%s, age_range=%s,
                    occupation=%s,income_source=%s,income_stability=%s,dependents=%s,
                    family_status=%s,children_count=%s,family_support_monthly=%s,
                    monthly_income=%s,fixed_expenses=%s,variable_budget=%s,
                    monthly_debt_payment=%s,debt_balance=%s,savings_balance=%s,
                    emergency_fund=%s,financial_priority=%s,goal_horizon=%s,
                    risk_profile=%s,profile_note=%s,updated_at=NOW()
                    WHERE user_id=%s""",
                    [display,avatar_path,payload["age_range"],payload["occupation"],payload["income_source"],
                     payload["income_stability"],dependents,family_status,children_count,family_support_monthly,
                     monthly_income,fixed_expenses,variable_budget,monthly_debt_payment,debt_balance,savings_balance,
                     emergency_fund,payload["financial_priority"],payload["goal_horizon"],payload["risk_profile"],profile_note,uid])
            else:
                db_insert("profiles",payload)
            db_execute("UPDATE users SET display_name=%s WHERE id=%s", [display, uid])
            st.session_state.display_name = display or st.session_state.get("display_name", "")
            st.success("Đã lưu hồ sơ tài chính riêng cho bạn.")
            st.rerun()
        except Exception as e:
            notify_error("Không lưu được hồ sơ",e)
    if profile.get("avatar_path"):
        image_preview(profile["avatar_path"],150)
    st.caption("Bạn đang chỉnh sửa hồ sơ cá nhân hiện tại. Dùng nút ‘Đổi hồ sơ’ ở thanh bên để mở hồ sơ khác.")
    st.caption("Thông tin hồ sơ chỉ phục vụ phân tích cho hồ sơ cá nhân hiện tại.")

st.divider()
st.caption("FINANCELIFE • Quản lý tài chính cá nhân • Streamlit + Turso Cloud (khi đã cấu hình Secrets)")
