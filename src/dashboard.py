
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os
import requests

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CircuitIQ | 3D Electronics Lab",
    page_icon="⚡",
    layout="wide"
)

st_autorefresh = None

try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=3000, key="circuitiq_refresh")
except ImportError:
    pass


# ==========================================
# THINGSPEAK LIVE SENSOR DATA
# ==========================================

THINGSPEAK_CHANNEL_ID = "3632719"
THINGSPEAK_FEEDS_URL = (
    f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json"
)

@st.cache_data(ttl=10)
def fetch_thingspeak_data():
    """Fetch recent ESP32 readings from the private ThingSpeak channel."""
    try:
        read_key = st.secrets.get("THINGSPEAK_READ_API_KEY", "")
    except Exception:
        read_key = ""
    if not read_key:
        return pd.DataFrame(), "ThingSpeak Read API Key is not configured in app Secrets."

    try:
        response = requests.get(
            THINGSPEAK_FEEDS_URL,
            params={"api_key": read_key, "results": 100},
            timeout=12
        )
        response.raise_for_status()
        feeds = response.json().get("feeds", [])
        if not feeds:
            return pd.DataFrame(), "ThingSpeak has no readings yet."

        live = pd.DataFrame(feeds).rename(columns={
            "field1": "Voltage (V)",
            "field2": "Current (mA)",
            "field3": "Sensor Reading"
        })
        required = ["created_at", "Voltage (V)", "Current (mA)", "Sensor Reading"]
        if not all(column in live.columns for column in required):
            return pd.DataFrame(), "ThingSpeak fields 1, 2 and 3 are not configured as expected."

        timestamps = pd.to_datetime(live["created_at"], errors="coerce", utc=True)
        live["Date and Time"] = timestamps.dt.tz_convert("Asia/Kolkata").dt.strftime("%Y-%m-%d %H:%M:%S")
        for column in ["Voltage (V)", "Current (mA)", "Sensor Reading"]:
            live[column] = pd.to_numeric(live[column], errors="coerce")
        live = live.dropna(subset=["Date and Time", "Voltage (V)", "Current (mA)", "Sensor Reading"])
        live = live.sort_values("Date and Time").reset_index(drop=True)
        return live, None
    except requests.RequestException as exc:
        return pd.DataFrame(), f"ThingSpeak connection failed: {exc}"
    except (ValueError, KeyError, TypeError) as exc:
        return pd.DataFrame(), f"ThingSpeak data could not be parsed: {exc}"

# ==========================================
# PURPLE HOLOGRAPHIC THEME
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
:root{--bg:#070A10;--panel:#101824;--cyan:#00D9FF;--violet:#8B5CF6;--red:#FF1744;--green:#18E6A0;--white:#E8F1FF}
.stApp{background:radial-gradient(ellipse at 8% 8%,rgba(0,217,255,.10),transparent 28%),radial-gradient(ellipse at 90% 10%,rgba(139,92,246,.13),transparent 30%),linear-gradient(135deg,#070A10,#0B111B 55%,#090B14);color:var(--white);font-family:Inter,sans-serif}
.block-container{max-width:1700px;padding-top:1rem;padding-bottom:2rem}
h1,h2,h3{font-family:Orbitron,sans-serif!important;color:#F1F7FF!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#070D16,#101827 60%,#0A101A);border-right:1px solid rgba(0,217,255,.24)}
[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(22,35,51,.96),rgba(10,17,27,.98));padding:17px;border-radius:16px;border:1px solid rgba(0,217,255,.24);box-shadow:0 8px 28px rgba(0,0,0,.28);transition:.25s}
[data-testid="stMetric"]:hover{transform:translateY(-4px);border-color:#00D9FF;box-shadow:0 12px 30px rgba(0,217,255,.12)}
[data-testid="stMetricLabel"]{color:#91A4B9!important}[data-testid="stMetricValue"]{color:#F4F8FF!important}
.stButton>button,.stDownloadButton>button{background:linear-gradient(100deg,#10364A,#282050,#401629);color:white;border:1px solid rgba(0,217,255,.45);border-radius:11px;transition:.25s}
.stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-2px);border-color:#FF1744;box-shadow:0 0 24px rgba(255,23,68,.22)}
[data-testid="stDataFrame"],[data-testid="stPlotlyChart"]{border:1px solid rgba(139,92,246,.24);border-radius:15px;background:rgba(10,17,27,.72)}
hr{border-color:rgba(145,164,185,.18)!important}
.stProgress>div>div>div>div{background:linear-gradient(90deg,#00D9FF,#8B5CF6,#FF1744)}
div[data-baseweb="select"]>div,div[data-baseweb="input"]>div{background:#111C2A;border-color:rgba(0,217,255,.25);color:white}
.brand{display:flex;align-items:center;gap:12px;padding:10px 5px 22px}
.brand-name{font:800 25px Orbitron,sans-serif;color:#F5F8FF;letter-spacing:-1px}
.brand-name span{background:linear-gradient(90deg,#00D9FF,#8B5CF6,#FF1744);-webkit-background-clip:text;background-clip:text;color:transparent}
.brand-tag{font-size:8px;letter-spacing:1.3px;color:#8FA5BC;margin-top:5px}
.hero{padding:20px 24px;border:1px solid rgba(0,217,255,.25);border-radius:18px;background:linear-gradient(105deg,rgba(13,27,41,.96),rgba(20,17,40,.92),rgba(40,12,29,.72));box-shadow:0 18px 45px rgba(0,0,0,.25);margin:4px 0 14px}
.hero h1{font-size:clamp(25px,3vw,42px);margin:0!important}.hero h1 span{color:#00D9FF}
.hero p{color:#A8B9CB;letter-spacing:2px;font-size:11px;margin:7px 0 0}
.statusline{font:10px Orbitron,sans-serif;letter-spacing:2px;color:#00D9FF}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
</style>
""", unsafe_allow_html=True)

# ==========================================
# CIRCUITIQ CINEMATIC LANDING SCREEN
# ==========================================

if "circuitiq_entered" not in st.session_state:
    st.session_state.circuitiq_entered = False

if not st.session_state.circuitiq_entered:
    st.markdown(r"""
    <style>
    .block-container{padding-top:1.2rem!important;max-width:1500px!important}
    .landing{position:relative;min-height:690px;overflow:hidden;border:1px solid rgba(0,217,255,.28);border-radius:26px;
      background:radial-gradient(ellipse at 78% 48%,rgba(0,217,255,.16),transparent 32%),
      radial-gradient(ellipse at 70% 80%,rgba(139,92,246,.18),transparent 35%),
      linear-gradient(120deg,#050a12 0%,#091321 48%,#100b20 100%);
      box-shadow:0 25px 90px rgba(0,0,0,.48);padding:42px 5.5%;}
    .landing:before{content:"";position:absolute;inset:0;opacity:.23;pointer-events:none;
      background-image:linear-gradient(rgba(0,217,255,.12) 1px,transparent 1px),linear-gradient(90deg,rgba(0,217,255,.12) 1px,transparent 1px);
      background-size:42px 42px;mask-image:linear-gradient(90deg,black,transparent 90%)}
    .land-nav{position:relative;z-index:2;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(150,190,220,.14);padding-bottom:22px}
    .land-brand{font:800 22px Orbitron,Arial;letter-spacing:2px;color:#edf8ff}.land-brand b{color:#00d9ff}
    .land-status{font:10px Inter,Arial;letter-spacing:2px;color:#18e6a0}
    .land-content{position:relative;z-index:2;display:grid;grid-template-columns:1.05fr .95fr;gap:25px;align-items:center;min-height:525px}
    .eyebrow{font:11px Orbitron,Arial;letter-spacing:3px;color:#00d9ff;margin-bottom:22px}
    .land-title{font:800 clamp(38px,5.3vw,76px)/1.08 Orbitron,Arial;color:#f3f8ff;letter-spacing:-3px;margin:0;max-width:700px}
    .land-title span{background:linear-gradient(90deg,#00d9ff,#8b5cf6 65%,#ff4770);-webkit-background-clip:text;background-clip:text;color:transparent}
    .land-copy{font:15px/1.8 Inter,Arial;color:#9eb1c7;max-width:540px;margin-top:25px}
    .land-tags{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px}.land-tag{border:1px solid rgba(0,217,255,.25);border-radius:30px;padding:8px 13px;color:#b7d8e7;font:10px Inter,Arial;letter-spacing:1px;background:rgba(0,217,255,.045)}
    .visual{height:390px;position:relative;display:flex;align-items:center;justify-content:center;perspective:900px}
    .orbit{position:absolute;width:310px;height:310px;border:1px solid rgba(0,217,255,.4);border-radius:50%;transform:rotateX(68deg);box-shadow:0 0 35px rgba(0,217,255,.13),inset 0 0 35px rgba(0,217,255,.1);animation:orbit 12s linear infinite}
    .orbit.two{width:390px;height:390px;border-color:rgba(139,92,246,.35);animation-duration:19s;animation-direction:reverse}
    .core{width:180px;height:180px;position:relative;display:grid;place-items:center;border:1px solid rgba(0,217,255,.65);border-radius:32px;transform:rotate(-12deg);background:linear-gradient(145deg,rgba(20,56,76,.94),rgba(20,16,44,.96));box-shadow:0 0 55px rgba(0,217,255,.2),inset 0 0 35px rgba(0,217,255,.12);animation:floatcore 4s ease-in-out infinite}
    .core:before{content:"";position:absolute;inset:13px;border:1px solid rgba(139,92,246,.65);border-radius:23px}.core-mark{font:800 66px Orbitron,Arial;color:#e9faff;text-shadow:0 0 24px #00d9ff;transform:rotate(12deg)}
    .chip-label{position:absolute;bottom:18px;left:50%;transform:translateX(-50%);font:10px Orbitron,Arial;letter-spacing:3px;color:#9cecff;white-space:nowrap}
    .node{position:absolute;width:9px;height:9px;border-radius:50%;background:#00d9ff;box-shadow:0 0 18px 5px rgba(0,217,255,.45);animation:pulse 2s infinite}
    .node.n1{top:18%;left:18%}.node.n2{right:13%;top:27%;background:#ff1744;box-shadow:0 0 18px 5px rgba(255,23,68,.4);animation-delay:.7s}.node.n3{bottom:14%;left:22%;background:#8b5cf6;box-shadow:0 0 18px 5px rgba(139,92,246,.5);animation-delay:1.2s}
    .land-foot{position:absolute;z-index:2;bottom:22px;left:5.5%;right:5.5%;display:flex;justify-content:space-between;color:#617a92;font:9px Inter,Arial;letter-spacing:2px}
    @keyframes orbit{to{transform:rotateX(68deg) rotateZ(360deg)}}@keyframes floatcore{0%,100%{translate:0 0}50%{translate:0 -13px}}
    @keyframes pulse{0%,100%{opacity:.45;transform:scale(.7)}50%{opacity:1;transform:scale(1.3)}}
    @media(max-width:760px){.landing{padding:25px 22px;min-height:780px}.land-content{grid-template-columns:1fr;gap:0;padding-top:50px}.visual{height:300px}.land-title{font-size:42px}.land-foot{font-size:8px}.orbit.two{width:300px;height:300px}}
    </style>
    <section class="landing">
      <div class="land-nav"><div class="land-brand">CIRCUIT<b>IQ</b></div><div class="land-status">● INTELLIGENCE CORE / ONLINE</div></div>
      <div class="land-content">
        <div>
          <div class="eyebrow">NEXT-GEN ELECTRONICS DIAGNOSTICS</div>
          <h1 class="land-title">Understand.<br><span>Test.</span> Diagnose.</h1>
          <p class="land-copy">An intelligent electronics laboratory combining embedded hardware, precision measurements and AI-powered fault detection — built to make circuit analysis smarter.</p>
          <div class="land-tags"><span class="land-tag">EMBEDDED SYSTEMS</span><span class="land-tag">AI FAULT DETECTION</span><span class="land-tag">LIVE HARDWARE</span></div>
        </div>
        <div class="visual"><div class="orbit"></div><div class="orbit two"></div><div class="core"><div class="core-mark">C<span style="color:#00d9ff">Q</span></div></div><i class="node n1"></i><i class="node n2"></i><i class="node n3"></i><div class="chip-label">CIRCUIT INTELLIGENCE ENGINE</div></div>
      </div>
      <div class="land-foot"><span>ENGINEERED FOR THE FUTURE OF ELECTRONICS</span><span>ECE · AI · IOT · EMBEDDED</span></div>
    </section>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])
    with center:
        if st.button("⚡  EXPLORE CIRCUITIQ", type="primary", use_container_width=True):
            st.session_state.circuitiq_entered = True
            st.rerun()
    st.stop()

# Small return-to-home control once the lab is open
home_col, _ = st.columns([1, 5])
with home_col:
    if st.button("← CircuitIQ Home", key="circuitiq_home"):
        st.session_state.circuitiq_entered = False
        st.rerun()

# ==========================================
# ESP32 CONNECTION STATUS (ThingSpeak cloud data)
# ==========================================

hardware, thingspeak_error = fetch_thingspeak_data()
esp32_online = False
last_seen_text = "No recent data"

if not hardware.empty:
    latest_timestamp = pd.to_datetime(hardware["Date and Time"].iloc[-1], errors="coerce")
    if pd.notna(latest_timestamp):
        now_ist = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)
        age_seconds = (now_ist - latest_timestamp).total_seconds()
        esp32_online = 0 <= age_seconds <= 45
        last_seen_text = (
            "Updated just now" if age_seconds <= 10
            else f"Last data {int(max(age_seconds, 0))}s ago"
        )

if esp32_online:
    st.markdown(
        '<div style="display:flex;align-items:center;gap:10px;padding:11px 16px;'
        'border:1px solid rgba(24,230,160,.38);border-radius:12px;'
        'background:rgba(24,230,160,.07);margin:10px 0 14px">'
        '<span style="width:9px;height:9px;border-radius:50%;background:#18E6A0;'
        'box-shadow:0 0 12px #18E6A0"></span>'
        '<b style="color:#18E6A0;font-family:Orbitron,sans-serif;font-size:12px;'
        'letter-spacing:1.5px">ESP32 ONLINE</b>'
        '<span style="color:#9eb1c7;font-size:11px">ThingSpeak data received · '
        + last_seen_text + '</span></div>', unsafe_allow_html=True
    )
else:
    st.markdown(
        '<div style="display:flex;align-items:center;gap:10px;padding:11px 16px;'
        'border:1px solid rgba(255,23,68,.38);border-radius:12px;'
        'background:rgba(255,23,68,.07);margin:10px 0 14px">'
        '<span style="width:9px;height:9px;border-radius:50%;background:#FF4568;'
        'box-shadow:0 0 12px #FF1744"></span>'
        '<b style="color:#FF718A;font-family:Orbitron,sans-serif;font-size:12px;'
        'letter-spacing:1.5px">ESP32 OFFLINE</b>'
        '<span style="color:#b7a4ad;font-size:11px">No recent ThingSpeak data · '
        + last_seen_text + '</span></div>', unsafe_allow_html=True
    )
    if thingspeak_error:
        st.caption(f"ThingSpeak detail: {thingspeak_error}")

# ==========================================
# CIRCUITIQ INTERACTIVE 3D ELECTRONICS STAGE
# ==========================================

st.markdown('<div class="statusline">LIVE 3D COMPONENT EXPLORER  /  INTERACTIVE SCENE</div>', unsafe_allow_html=True)

components.html(r"""
<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#070A10}
#stage{position:relative;width:100%;height:680px;overflow:hidden;border-radius:24px;border:1px solid rgba(0,217,255,.32);
background:radial-gradient(ellipse at 50% 55%,rgba(0,217,255,.13),transparent 38%),radial-gradient(ellipse at 85% 25%,rgba(139,92,246,.12),transparent 30%),linear-gradient(130deg,#050a13,#0a1220 55%,#100b1b)}
canvas{display:block;width:100%;height:100%}
.hud{position:absolute;z-index:3;pointer-events:none;font:10px Orbitron,Arial,sans-serif;letter-spacing:2px;color:#9defff;text-shadow:0 0 14px #00d9ff}
.hud.top{top:22px;left:26px}.hud.right{top:22px;right:26px;text-align:right;color:#ff9caf}
.hud.bottom{bottom:22px;left:26px;color:#9eacc2}
#tip{position:absolute;bottom:22px;right:26px;color:#9eacc2;font:10px Inter,Arial;letter-spacing:1px;z-index:3}
.scanline{position:absolute;z-index:2;left:0;right:0;height:2px;top:-3px;background:linear-gradient(90deg,transparent,#00d9ff,#8b5cf6,#ff1744,transparent);box-shadow:0 0 20px #00d9ff;opacity:.65;animation:scan 6s linear infinite;pointer-events:none}
@keyframes scan{to{transform:translateY(685px)}}
.corner{position:absolute;width:30px;height:30px;border-color:#00d9ff;opacity:.8;z-index:3;pointer-events:none}
.c1{left:12px;top:12px;border-left:1px solid;border-top:1px solid}.c2{right:12px;top:12px;border-right:1px solid;border-top:1px solid}
.c3{left:12px;bottom:12px;border-left:1px solid;border-bottom:1px solid}.c4{right:12px;bottom:12px;border-right:1px solid;border-bottom:1px solid}
</style></head><body>
<div id="stage">
 <div class="hud top">CIRCUITIQ / ADVANCED COMPONENT LAB</div>
 <div class="hud right">3D DIAGNOSTICS // LIVE<br><span style="color:#18e6a0">● HARDWARE LINK STATUS ABOVE</span></div>
 <div class="hud bottom">SEMICONDUCTORS · PASSIVES · EMBEDDED HARDWARE</div>
 <div id="tip">DRAG TO ORBIT · SCROLL TO ZOOM</div><div class="scanline"></div>
 <i class="corner c1"></i><i class="corner c2"></i><i class="corner c3"></i><i class="corner c4"></i>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(()=>{
const host=document.getElementById('stage');
if(!window.THREE){host.innerHTML+='<p style="color:white;padding:100px;text-align:center">3D engine unavailable. Enable browser internet access to load Three.js.</p>';return;}
const scene=new THREE.Scene(); scene.fog=new THREE.FogExp2(0x080d18,.018);
const camera=new THREE.PerspectiveCamera(38,host.clientWidth/host.clientHeight,.1,100);
camera.position.set(0,6.4,15.8);
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(host.clientWidth,host.clientHeight);
renderer.outputEncoding=THREE.sRGBEncoding;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.28;
host.appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xb9dfff,0x11172a,1.35));
function light(c,i,x,y,z){const l=new THREE.PointLight(c,i,30);l.position.set(x,y,z);scene.add(l)}
light(0x00d9ff,4.5,-5,6,5);light(0x8b5cf6,4,5,5,-3);light(0xff1744,3,1,3,7);
const mat=(color,metalness=.4,roughness=.3,emissive=0,ei=0)=>new THREE.MeshStandardMaterial({color,metalness,roughness,emissive,emissiveIntensity:ei});
const pcb=mat(0x102b3b,.72,.34,0x00364a,.28), edge=mat(0x1b4254,.8,.28,0x003c51,.35);
const dark=mat(0x101a29,.72,.25,0x071b2b,.35), metal=mat(0xb8c8d8,.9,.2), gold=mat(0xd6ad62,.82,.22);
const cyan=new THREE.MeshBasicMaterial({color:0x00d9ff}), red=new THREE.MeshBasicMaterial({color:0xff1744}), violet=new THREE.MeshBasicMaterial({color:0x9b6cff});
const world=new THREE.Group();scene.add(world);
function box(g,w,h,d,m,x=0,y=0,z=0){const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);o.position.set(x,y,z);g.add(o);return o}
function cyl(g,r,h,m,x=0,y=0,z=0,rotX=0,rotZ=0){const o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,40),m);o.position.set(x,y,z);o.rotation.set(rotX,0,rotZ);g.add(o);return o}
function rod(g,a,b,m,r=.025){const A=new THREE.Vector3(...a),B=new THREE.Vector3(...b),v=new THREE.Vector3().subVectors(B,A);const o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,v.length(),12),m);o.position.copy(A).add(B).multiplyScalar(.5);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize());g.add(o);return o}
function labelTexture(text,color='#8eeeff'){const c=document.createElement('canvas');c.width=512;c.height=128;const x=c.getContext('2d');x.clearRect(0,0,512,128);x.fillStyle=color;x.font='bold 58px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText(text,256,64);const t=new THREE.CanvasTexture(c);return t}
// Main raised PCB with chamfer-like layered edges
box(world,10.2,.22,6.3,edge,0,-1.28,0);box(world,10,.13,6.1,pcb,0,-1.13,0);
for(let i=0;i<13;i++){const z=-2.65+i*.44;rod(world,[-4.7,-1.045,z],[-2.85,-1.045,z],i%3===0?red:cyan,.012);rod(world,[2.85,-1.045,z],[4.7,-1.045,z],i%3===0?violet:cyan,.012)}
for(let i=0;i<18;i++){const x=-4.45+i*.52;const n=new THREE.Mesh(new THREE.SphereGeometry(.045,12,12),i%4===0?red:cyan);n.position.set(x,-1.035,2.72);world.add(n)}
// Dense trace routes around central processor
for(let i=0;i<7;i++){const z=-2.2+i*.7;rod(world,[-4.5,-1.035,z],[-1.55,-1.035,z],i%2?cyan:red,.014);rod(world,[1.55,-1.035,z],[4.5,-1.035,z],i%2?cyan:violet,.014)}
// Central processor, socket, four-sided gull-wing pins and branded lid
const chip=new THREE.Group();chip.position.set(0,-.12,0);world.add(chip);
box(chip,3.05,.5,2.65,dark,0,0,0);box(chip,2.72,.08,2.32,gold,0,.29,0);
box(chip,2.5,.14,2.1,mat(0x17283b,.85,.2,0x00465c,.8),0,.38,0);
box(chip,2.18,.035,1.78,mat(0x0c1828,.6,.2,0x002d43,.8),0,.47,0);
const brand=new THREE.Mesh(new THREE.PlaneGeometry(1.85,.46),new THREE.MeshBasicMaterial({map:labelTexture('CIRCUITIQ'),transparent:true,side:THREE.DoubleSide}));
brand.rotation.x=-Math.PI/2;brand.position.set(0,.495,0);chip.add(brand);
for(let i=0;i<14;i++){const p=-1.18+i*.182;rod(chip,[p,-.03,1.32],[p,-.03,1.72],metal,.035);rod(chip,[p,-.03,-1.32],[p,-.03,-1.72],metal,.035);rod(chip,[1.52,-.03,p],[1.92,-.03,p],metal,.035);rod(chip,[-1.52,-.03,p],[-1.92,-.03,p],metal,.035)}
// ESP32 development board on left rear
const esp=new THREE.Group();esp.position.set(-3.55,-.32,-1.75);esp.rotation.y=.22;world.add(esp);
box(esp,2.55,.18,1.45,mat(0x123e35,.5,.4,0x005b42,.25));box(esp,1.25,.12,.92,mat(0x77818c,.85,.25),0,.16,-.05);
box(esp,.78,.035,.52,mat(0x172331,.75,.2),0,.24,-.05);
for(let i=0;i<10;i++){const x=-1.08+i*.24;rod(esp,[x,.12,.61],[x,.12,.76],gold,.025);rod(esp,[x,.12,-.61],[x,.12,-.76],gold,.025)}
// Antenna trace
for(let i=0;i<5;i++)rod(esp,[.35,.27,-.5+i*.16],[.9,.27,-.5+i*.16],gold,.012);
// Resistor: ceramic body, four clear bands, long leads
function resistor(){const g=new THREE.Group();cyl(g,.22,1.18,mat(0xd7b58e,.12,.38),0,0,0,0,Math.PI/2);[-.34,-.11,.12,.35].forEach((x,i)=>cyl(g,.226,.075,[mat(0x8b1e32),mat(0x20242b),mat(0xe47a27),mat(0xd7bd7b)][i],x,0,0,0,Math.PI/2));rod(g,[-1.2,0,0],[-.58,0,0],metal,.025);rod(g,[.58,0,0],[1.2,0,0],metal,.025);return g}
const res=resistor();res.position.set(-3.25,1.05,.55);res.rotation.z=.12;world.add(res);
// Electrolytic capacitor with scored aluminium top and polarity stripe
const cap=new THREE.Group();cyl(cap,.43,1.12,mat(0x183b5b,.72,.25,0x00618c,.45),0,0,0);
cyl(cap,.435,.09,metal,0,.6,0);for(let a=0;a<3;a++){rod(cap,[-.22,.65,-.22+a*.22],[.22,.65,.22-a*.22],dark,.012)}
box(cap,.045,.92,.12,mat(0xe7edf3,.25,.3),-.28,0,.2);
rod(cap,[-.16,-.55,0],[-.16,-1.12,0],metal,.03);rod(cap,[.16,-.55,0],[.16,-1.12,0],metal,.03);
cap.position.set(3.45,.95,.35);world.add(cap);
// TO-220 MOSFET with mounting hole and three leads
const fet=new THREE.Group();box(fet,.92,.82,.2,mat(0x202b39,.8,.22),0,.22,0);box(fet,.9,.43,.1,mat(0x8d9aaa,.88,.22),0,.78,-.02);
cyl(fet,.105,.04,mat(0x080e17,.1,.8),0,.79,.045,Math.PI/2);
for(let x of [-.28,0,.28])rod(fet,[x,-.18,0],[x,-.95,0],metal,.035);
fet.position.set(3.75,-.05,-2.0);fet.rotation.y=-.25;world.add(fet);
// DIP IC with notch and rows of pins
const dip=new THREE.Group();box(dip,1.35,.34,.8,mat(0x151c2b,.65,.25,0x081c30,.35));
cyl(dip,.12,.04,mat(0x050910),0,.18,-.4,Math.PI/2);
for(let i=0;i<8;i++){const x=-.55+i*.157;rod(dip,[x,-.1,.38],[x,-.53,.38],metal,.022);rod(dip,[x,-.1,-.38],[x,-.53,-.38],metal,.022)}
dip.position.set(-3.85,-.05,-2.35);dip.rotation.y=.25;world.add(dip);
// Diode and LED cluster
function diode(color){const g=new THREE.Group();cyl(g,.14,.7,mat(0x24354a,.65,.22),0,0,0,0,Math.PI/2);cyl(g,.145,.07,mat(color,.4,.2,color,.35),.22,0,0,0,Math.PI/2);rod(g,[-.75,0,0],[-.36,0,0],metal,.02);rod(g,[.36,0,0],[.75,0,0],metal,.02);return g}
const dio=diode(0xff1744);dio.position.set(-.15,1.75,-2.55);world.add(dio);
const led=new THREE.Group();cyl(led,.16,.38,mat(0x00d9ff,.2,.18,0x00d9ff,.6),0,0,0);cyl(led,.17,.06,metal,0,-.22,0);rod(led,[-.08,-.2,0],[-.08,-.65,0],metal,.018);rod(led,[.08,-.2,0],[.08,-.65,0],metal,.018);led.position.set(1.85,.8,-2.6);world.add(led);
// Holographic orbital rings around the chip
const rings=[];for(let i=0;i<3;i++){const r=new THREE.Mesh(new THREE.TorusGeometry(2.35+i*.19,.014,8,160),new THREE.MeshBasicMaterial({color:i===1?0xff1744:0x00d9ff,transparent:true,opacity:.72}));r.rotation.x=Math.PI/2;r.position.y=-.73+i*.045;world.add(r);rings.push(r)}
// Suspended data particles
const count=850,arr=new Float32Array(count*3);for(let i=0;i<count;i++){arr[i*3]=(Math.random()-.5)*24;arr[i*3+1]=(Math.random()-.5)*9;arr[i*3+2]=(Math.random()-.5)*18}
const pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(arr,3));const stars=new THREE.Points(pg,new THREE.PointsMaterial({color:0x9bdfff,size:.022,transparent:true,opacity:.55}));scene.add(stars);
// subtle floor grid, positioned behind the board
const grid=new THREE.GridHelper(28,56,0x16415a,0x142238);grid.position.y=-1.43;world.add(grid);
// interaction and motion
let down=false,px=0,py=0,rotY=0,rotX=0,zoom=15.8;
renderer.domElement.addEventListener('pointerdown',e=>{down=true;px=e.clientX;py=e.clientY;renderer.domElement.setPointerCapture(e.pointerId)});
renderer.domElement.addEventListener('pointerup',()=>down=false);renderer.domElement.addEventListener('pointercancel',()=>down=false);
renderer.domElement.addEventListener('pointermove',e=>{if(down){rotY+=(e.clientX-px)*.006;rotX+=(e.clientY-py)*.003;rotX=Math.max(-.24,Math.min(.38,rotX));px=e.clientX;py=e.clientY}});
renderer.domElement.addEventListener('wheel',e=>{zoom=Math.max(12,Math.min(20,zoom+e.deltaY*.012));e.preventDefault()},{passive:false});
let t=0;function animate(){requestAnimationFrame(animate);t+=.012;
chip.position.y=-.12+Math.sin(t*1.15)*.055;chip.rotation.y=.035*Math.sin(t*.6);
res.position.y=1.05+Math.sin(t*1.4)*.12;res.rotation.y=.12+Math.sin(t*.65)*.2;
cap.position.y=.95+Math.sin(t*1.1+1)*.1;cap.rotation.y+=.002;
fet.rotation.y=-.25+Math.sin(t*.5)*.08;dip.rotation.y=.25+Math.sin(t*.4)*.06;dio.rotation.x=Math.sin(t*.65)*.12;
rings.forEach((r,i)=>r.rotation.z+=(i===1?.003:-.0025));stars.rotation.y+=.00025;
camera.position.x=Math.sin(rotY)*zoom*.2;camera.position.z=Math.cos(rotY)*zoom;camera.position.y=6.4+rotX*3;camera.lookAt(0,-.05,0);
renderer.render(scene,camera)}
animate();
new ResizeObserver(()=>{camera.aspect=host.clientWidth/host.clientHeight;camera.updateProjectionMatrix();renderer.setSize(host.clientWidth,host.clientHeight)}).observe(host);
})();
</script></body></html>
""", height=695, scrolling=False)

st.markdown('<div class="statusline">● 3D COMPONENT STAGE ACTIVE  /  DRAG TO ROTATE  /  SCROLL TO ZOOM</div>', unsafe_allow_html=True)

st.divider()

# ==========================================
# LIVE HARDWARE TESTING
# ==========================================

st.header("🔌 Live Hardware Testing")

required_columns = [
    "Date and Time",
    "Voltage (V)",
    "Current (mA)",
    "Sensor Reading"
]

if not hardware.empty and all(
    col in hardware.columns for col in required_columns
):

    for col in ["Voltage (V)", "Current (mA)", "Sensor Reading"]:
        hardware[col] = pd.to_numeric(
            hardware[col], errors="coerce"
        )

    hardware = hardware.dropna(
        subset=["Voltage (V)", "Current (mA)", "Sensor Reading"]
    )

if not hardware.empty:

    latest = hardware.iloc[-1]

    c1,c2,c3 = st.columns(3)

    c1.metric(
        "Measured Resistance",
        f"{latest['Sensor Reading']:.2f} Ω"
    )

    c2.metric(
        "Voltage",
        f"{latest['Voltage (V)']:.3f} V"
    )

    c3.metric(
        "Current",
        f"{latest['Current (mA)']:.3f} mA"
    )

    st.subheader("Resistance Monitoring")

    st.line_chart(
        hardware.set_index("Date and Time")["Sensor Reading"]
    )

    st.subheader("Recent Hardware Readings")

    st.dataframe(
        hardware.tail(10).iloc[::-1],
        use_container_width=True,
        hide_index=True
    )

else:

    st.warning(
        "Waiting for ESP32 hardware readings. "
        "Check the ThingSpeak channel and Read API Key in Streamlit Secrets."
    )

st.caption(
    "Voltage and current are calculated estimates using the "
    "resistor-divider model."
)

st.divider()

# ==========================================
# ADVANCED RESISTOR INTELLIGENCE
# ==========================================

st.header("🔬 Advanced Resistor Intelligence")

if not hardware.empty:

    latest_resistance = float(
        hardware["Sensor Reading"].iloc[-1]
    )

    # SMART RESISTANCE RANGE

    st.subheader("1. Smart Resistance Range Detection")

    if latest_resistance < 1000:
        resistance_range = "Low Resistance"
        range_description = "Below 1 kΩ"

    elif latest_resistance <= 100000:
        resistance_range = "Medium Resistance"
        range_description = "1 kΩ to 100 kΩ"

    else:
        resistance_range = "High Resistance"
        range_description = "Above 100 kΩ"

    c1,c2 = st.columns(2)

    c1.metric("Detected Range",resistance_range)
    c2.metric("Range Band",range_description)

    st.caption(
        "Software-based classification. This does not automatically "
        "switch the physical measurement range."
    )

    st.divider()

    # TOLERANCE ANALYSIS

    st.subheader("2. Resistor Tolerance Analysis")

    c1,c2 = st.columns(2)

    with c1:
        nominal_value=st.number_input(
            "Nominal Resistance (Ω)",
            min_value=1.0,
            value=2700.0,
            step=100.0,
            key="advanced_nominal"
        )

    with c2:
        tolerance=st.selectbox(
            "Resistor Tolerance",
            [1.0,2.0,5.0,10.0],
            index=2,
            format_func=lambda x:f"±{x}%",
            key="advanced_tolerance"
        )

    deviation=(
        abs(latest_resistance-nominal_value)/nominal_value
    )*100

    lower_limit=nominal_value*(1-tolerance/100)
    upper_limit=nominal_value*(1+tolerance/100)

    c1,c2,c3=st.columns(3)

    c1.metric("Measured",f"{latest_resistance:.2f} Ω")
    c2.metric("Deviation",f"{deviation:.2f}%")
    c3.metric("Tolerance",f"±{tolerance:.1f}%")

    st.caption(
        f"Acceptable range: {lower_limit:.2f} Ω – "
        f"{upper_limit:.2f} Ω"
    )

    if lower_limit<=latest_resistance<=upper_limit:
        st.success("PASS: Within selected tolerance.")
    else:
        st.error("FAIL: Outside selected tolerance.")

    st.divider()

    # STABILITY ANALYSIS

    st.subheader("3. Measurement Stability Analysis")

    recent=hardware["Sensor Reading"].tail(20).dropna()

    if len(recent)>=2:

        average=recent.mean()
        std_dev=recent.std()

        variation=(
            std_dev/abs(average)*100
            if average!=0 else 0
        )

        c1,c2,c3=st.columns(3)

        c1.metric("Average",f"{average:.2f} Ω")
        c2.metric("Standard Deviation",f"{std_dev:.2f} Ω")
        c3.metric("Variation",f"{variation:.2f}%")

        if variation<=1:
            st.success("Stable measurement readings.")
        elif variation<=3:
            st.warning("Moderate reading fluctuations.")
        else:
            st.error("High reading fluctuations.")

        stability_fig=go.Figure()

        stability_fig.add_trace(go.Scatter(
            x=list(range(1,len(recent)+1)),
            y=recent,
            mode="lines+markers",
            name="Resistance",
            line=dict(color="#d946ef",width=3),
            marker=dict(color="#a855f7",size=7)
        ))

        stability_fig.update_layout(
            title="Resistance Stability • Last 20 Samples",
            xaxis_title="Sample",
            yaxis_title="Resistance (Ω)",
            template="plotly_dark",
            height=320
        )

        st.plotly_chart(
            stability_fig,
            use_container_width=True
        )

    else:
        st.info("At least two readings are required.")

st.divider()

# ==========================================
# V-I SIGNATURE INTELLIGENCE
# ==========================================

st.header("📈 V-I Signature Intelligence")

if not hardware.empty:

    vi_data=hardware.tail(100).copy()

    if len(vi_data)>=2:

        nominal=st.number_input(
            "Nominal Test Resistance (Ω)",
            min_value=1.0,
            value=2700.0,
            step=100.0,
            key="vi_nominal"
        )

        measured=vi_data["Sensor Reading"].median()

        error=abs(measured-nominal)/nominal*100

        voltage_values=np.linspace(
            0,
            max(float(vi_data["Voltage (V)"].max()),0.1),
            100
        )

        ideal_current=(voltage_values/nominal)*1000

        fig=go.Figure()

        fig.add_trace(go.Scatter(
            x=voltage_values,
            y=ideal_current,
            mode="lines",
            name="Ideal V-I Signature",
            line=dict(color="#d946ef",dash="dash",width=3)
        ))

        fig.add_trace(go.Scatter(
            x=vi_data["Voltage (V)"],
            y=vi_data["Current (mA)"],
            mode="markers",
            name="Measured V-I Signature",
            marker=dict(color="#48eaff",size=8)
        ))

        fig.update_layout(
            title="Measured vs Ideal V-I Characteristics",
            xaxis_title="Voltage (V)",
            yaxis_title="Current (mA)",
            template="plotly_dark",
            height=450
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        score=max(0,min(100,100-error))

        c1,c2,c3=st.columns(3)

        c1.metric("Measured Resistance",f"{measured:.2f} Ω")
        c2.metric("Deviation",f"{error:.2f}%")
        c3.metric("Signature Health",f"{score:.1f}/100")

        st.progress(score/100)

        st.subheader("Automatic Signature Diagnosis")

        if error<=2:
            st.success("Resistance is within 2% of nominal.")
        elif error<=10:
            st.warning("Resistance deviation detected.")
        else:
            st.error("Abnormal resistance signature detected.")

        st.caption(
            "Voltage and current are calculated estimates from the "
            "divider model, not independently measured V-I sweep data."
        )

    else:
        st.info("Collect at least two readings for V-I analysis.")

else:
    st.info("Waiting for hardware data.")

st.divider()

# ==========================================
# LIVE ML FAULT DETECTION
# ==========================================

st.header("🤖 AI-Based Live Fault Detection")

prediction_file="dataset/circuitiq_live_predictions.csv"
predictions=pd.DataFrame()

if os.path.exists(prediction_file):

    try:
        predictions=pd.read_csv(prediction_file)
    except Exception:
        predictions=pd.DataFrame()

if not predictions.empty:

    latest_prediction=predictions.iloc[-1]

    condition=str(
        latest_prediction.get("Detected Condition","Unknown")
    )

    measured=pd.to_numeric(
        latest_prediction.get("Measured Resistance",np.nan),
        errors="coerce"
    )

    deviation=pd.to_numeric(
        latest_prediction.get("Deviation (%)",np.nan),
        errors="coerce"
    )

    st.subheader("Latest ML Prediction")

    c1,c2,c3=st.columns(3)

    c1.metric(
        "Measured Resistance",
        f"{measured:.2f} Ω" if pd.notna(measured) else "N/A"
    )

    c2.metric(
        "Deviation",
        f"{deviation:.2f}%" if pd.notna(deviation) else "N/A"
    )

    c3.metric("Detected Condition",condition)

    if condition.strip().lower()=="normal":
        st.success("PASS - Component condition is NORMAL")
    else:
        st.error(f"FAIL - Fault detected: {condition}")

    # COMPONENT HEALTH

    st.subheader("💚 Component Health Intelligence")

    if pd.notna(deviation):

        health=max(0,min(100,100-abs(deviation)))

        st.metric(
            "Component Health Indicator",
            f"{health:.1f}/100"
        )

        st.progress(health/100)

        st.caption(
            "Prototype indicator based on resistance deviation, "
            "not a validated physical health measurement."
        )

    # FAULT EXPLANATION

    st.subheader("🧠 AI Fault Explanation")

    explanations={
        "Normal":"Resistance is within the model's learned normal region.",
        "Drift":"Resistance differs from the expected nominal value.",
        "Short":"The model identifies a very low-resistance condition.",
        "Open":"The model identifies an open-circuit condition."
    }

    st.info(
        explanations.get(condition,"Unknown component condition.")
    )

    # ML HISTORY

    st.subheader("ML Prediction History")

    st.dataframe(
        predictions.tail(10).iloc[::-1],
        use_container_width=True,
        hide_index=True
    )

    # DOWNLOAD REPORT

    st.subheader("📥 Download ML Test Report")

    csv_data=predictions.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Complete ML Test Report",
        data=csv_data,
        file_name="CircuitIQ_ML_Test_Report.csv",
        mime="text/csv"
    )

    # FAULT DISTRIBUTION

    st.subheader("Fault Distribution")

    if "Detected Condition" in predictions.columns:

        fault_summary=(
            predictions["Detected Condition"]
            .value_counts()
            .rename_axis("Condition")
            .reset_index(name="Count")
        )

        st.bar_chart(
            fault_summary.set_index("Condition")
        )

else:

    st.info("Waiting for ML prediction data...")

st.divider()

# ==========================================
# HISTORICAL TESTING OVERVIEW
# ==========================================

st.header("📊 Historical Testing Overview")

history_file="dataset/circuitiq_history.csv"

if not os.path.exists(history_file):

    st.warning("No historical testing history found.")

else:

    try:
        data=pd.read_csv(history_file)
    except Exception:
        data=pd.DataFrame()

    if data.empty:

        st.warning("Testing history is empty.")

    elif "Date and Time" not in data.columns:

        st.warning("Date and Time column is missing from history.")

    else:

        data["Date and Time"]=pd.to_datetime(
            data["Date and Time"],
            errors="coerce"
        )

        data=data.dropna(subset=["Date and Time"])

        if not data.empty:

            st.sidebar.title("Dashboard Filters")

            min_date=data["Date and Time"].min().date()
            max_date=data["Date and Time"].max().date()

            date_range=st.sidebar.date_input(
                "Select date range",
                value=(min_date,max_date)
            )

            if (
                isinstance(date_range,(tuple,list))
                and len(date_range)==2
            ):

                start_date,end_date=date_range

                filtered=data[
                    (data["Date and Time"].dt.date>=start_date)
                    &
                    (data["Date and Time"].dt.date<=end_date)
                ]

            else:

                filtered=data.copy()

            if filtered.empty:

                st.warning("No tests found for selected dates.")

            else:

                condition=filtered.get(
                    "Detected Condition",
                    pd.Series("Unknown",index=filtered.index)
                ).fillna("Unknown")

                result=filtered.get(
                    "Test Result",
                    pd.Series("Unknown",index=filtered.index)
                ).fillna("Unknown")

                total=len(filtered)

                normal=(condition=="Normal").sum()
                open_fault=(condition=="Open").sum()
                short_fault=(condition=="Short").sum()
                drift=(condition=="Drift").sum()
                unknown=(condition=="Unknown").sum()

                faulty=open_fault+short_fault+drift

                pass_count=(result=="PASS").sum()
                fail_count=(result=="FAIL").sum()

                st.subheader("Testing Overview")

                c1,c2,c3,c4=st.columns(4)

                c1.metric("Total Tests",total)
                c2.metric("Normal",normal)
                c3.metric("Faulty",faulty)
                c4.metric("Unknown",unknown)

                st.divider()

                st.subheader("🔍 Fault Detection Summary")

                summary=pd.DataFrame({
                    "Condition":["Drift","Normal","Open","Short"],
                    "Count":[drift,normal,open_fault,short_fault]
                })

                st.bar_chart(summary.set_index("Condition"))

                st.divider()

                st.subheader("📈 Test Performance")

                c1,c2=st.columns(2)

                c1.metric("PASS Tests",pass_count)
                c2.metric("FAIL Tests",fail_count)

                st.divider()

                st.subheader("🕒 Latest Component Test")

                st.dataframe(
                    filtered.tail(1),
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.subheader("⚡ Resistance Analysis")

                resistance_columns=[
                    "Nominal Resistance",
                    "Measured Resistance",
                    "Tolerance (%)",
                    "Deviation (%)",
                    "Detected Condition",
                    "Test Result"
                ]

                available=[
                    col for col in resistance_columns
                    if col in filtered.columns
                ]

                if available:

                    st.dataframe(
                        filtered[available],
                        use_container_width=True,
                        hide_index=True
                    )

                st.divider()

                st.subheader("📋 Complete Testing History")

                st.dataframe(
                    filtered.sort_values(
                        "Date and Time",
                        ascending=False
                    ),
                    use_container_width=True,
                    hide_index=True
                )

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#c9a8e8;
    padding:15px;
    letter-spacing:2px;
    font-size:11px;
">
    CIRCUITIQ • INTELLIGENT ELECTRONICS LAB • ECE • AI • EMBEDDED SYSTEMS
</div>
""",unsafe_allow_html=True)
