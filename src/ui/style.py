"""Locally rendered visual system; no third-party scripts, fonts or image requests."""

CSS = """
<style>
:root {color-scheme:dark;}
.stApp {background:radial-gradient(ellipse at 75% 0%,#122b48 0, #091321 53%);color:#e6eefb;}
html,body,[class*="css"] {font-family:Inter,Segoe UI,sans-serif;}
[data-testid="stSidebar"] {background:#0b1728;border-right:1px solid #20334e;}
[data-testid="stHeader"] {background:rgba(9,19,33,.88);}
.block-container {max-width:1280px;padding-top:2.2rem;padding-bottom:3rem;}
h1,h2,h3 {letter-spacing:-.035em;color:#f1f6ff;}
h1 {font-size:2.7rem !important;font-weight:750 !important;}
p,li {line-height:1.65;}
[data-testid="stMetric"] {background:#102139;border:1px solid #25405c;border-radius:16px;
padding:18px 20px;min-height:112px;}
[data-testid="stMetricLabel"] {color:#aebfd6;}
[data-testid="stMetricValue"] {color:#67e8f9;font-size:1.9rem;}
.hero {padding:34px;border:1px solid #2b4c70;border-radius:24px;
background:linear-gradient(125deg,#132e4b,#101e36 65%);margin:14px 0 25px;}
.hero h2 {font-size:2.4rem;margin:8px 0 14px;line-height:1.15;}
.eyebrow {font-size:.78rem;letter-spacing:.16em;color:#67e8f9;font-weight:700;}
.muted {color:#b6c7de;max-width:720px;}
.brand {display:flex;align-items:center;gap:12px;font-size:1.6rem;font-weight:750;margin:4px 0 5px;}
.brandmark {background:linear-gradient(135deg,#22d3ee,#3b82f6);padding:3px 13px;
border-radius:12px;color:#061222;font-weight:900;}
.chip {display:inline-block;padding:5px 11px;border:1px solid #355675;border-radius:30px;
color:#a5f3fc;font-size:.78rem;margin:4px 6px 5px 0;}
.gesture {min-height:178px;border:1px solid #263e5b;border-radius:18px;background:#101f34;
padding:22px;margin-bottom:16px;}
.gesture .icon {font-size:2.2rem;}.gesture h3 {font-size:1.12rem;margin:8px 0;}
.gesture p {font-size:.9rem;color:#b6c7de;}
.step {border-left:3px solid #22d3ee;padding:8px 18px;margin:14px 0;background:#102039;}
.stButton>button {border-radius:10px;border:1px solid #315675;min-height:44px;}
.stButton>button[kind="primary"] {background:linear-gradient(100deg,#0891b2,#2563eb);color:white;}
.stRadio label {padding:3px 0;}
[data-testid="stFileUploader"] {border-radius:18px;}
.footer {margin-top:35px;padding-top:18px;border-top:1px solid #263c55;
color:#a6b9d3;font-size:.8rem;}
@media(max-width:640px){.block-container{padding:1rem;}h1{font-size:2rem!important;}
.hero{padding:22px;}.hero h2{font-size:1.8rem;}.gesture{min-height:150px;}}
[data-testid="stSidebar"] * {color:#e6eefb !important;}
.stButton>button {background:#18334f;color:#f1f6ff !important;}
.stButton>button:hover {background:#245377;border-color:#67e8f9;}
[data-testid="stRadio"] label {color:#f1f6ff !important;}
[data-testid="stMetricValue"] {font-size:clamp(1.15rem,2.4vw,1.9rem);color:#a5f3fc;}
[data-testid="stCaptionContainer"] p {color:#bfd1e7;line-height:1.55;}
.stButton>button[kind="primary"] {background:#155e75;}
.stButton>button:focus-visible, [role="radiogroup"] label:focus-within {
outline:3px solid #fde68a;outline-offset:3px;}
[data-testid="stRadio"] label {min-height:40px;align-items:center;}
@media(max-width:640px){
.block-container {padding-top:3.75rem;}
.stButton>button {width:100%;white-space:normal;}
[data-testid="stMetricValue"] {white-space:normal;overflow-wrap:anywhere;}
}
</style>
"""
