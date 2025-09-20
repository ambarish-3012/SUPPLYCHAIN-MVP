import os, requests, streamlit as st
from dotenv import load_dotenv
load_dotenv()

API_BASE = os.getenv("API_BASE", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "dev-key")
headers = {"X-API-Key": API_KEY}

st.set_page_config(page_title="Supply Chain Risk Manager (MVP)", layout="wide")
st.title("🚢 AI Supply Chain Risk Manager — MVP")

evt = {"title": "Port workers on strike in Chennai",
       "summary": "Ongoing strike expected to delay cargo loading by several days.",
       "date": "2025-09-15"}

col1, col2 = st.columns(2)
with col1:
    st.subheader("1) Create Event")
    r = requests.post(f"{API_BASE}/v1/events", json=evt, headers=headers)
    event = r.json()
    st.json(event)

with col2:
    st.subheader("2) Classify Event (OpenAI)")
    r = requests.post(f"{API_BASE}/v1/events/{event['id']}/classify", headers=headers)
    event = r.json()
    st.json(event)

st.subheader("3) Impacted Shipments (from MySQL)")
r = requests.get(f"{API_BASE}/v1/shipments", params={"origin_port": event.get("geo_city","")}, headers=headers)
shipments = r.json()
st.dataframe(shipments)

st.subheader("4) Generate & Persist Alert")
r = requests.post(f"{API_BASE}/v1/alerts/from_event/{event['id']}", headers=headers)
alert = r.json()
st.write("**AI Alert:**")
st.write(alert.get("body","(no body)"))
st.write("**Impacts:**")
st.dataframe(alert.get("impacts", []))
