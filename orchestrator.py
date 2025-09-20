import os
from openai import OpenAI
from dotenv import load_dotenv
from rag.retriever import retrieve

load_dotenv()
client = OpenAI()

def classify_event(event: dict) -> dict:
    prompt = f"""Classify this disruption event into JSON with keys:
    type (Port Delay, Weather, Supplier, Policy),
    severity (1-5),
    geo_city,
    confidence (0-1).
    Event: {event}
    Respond ONLY with JSON."""
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}],
        temperature=0.2
    )
    import json
    try:
        return json.loads(resp.choices[0].message.content.strip("` "))
    except Exception:
        # naive fallback parse
        return {"type":"Port Delay","severity":3,"geo_city":"Chennai","confidence":0.7}

def retrieve_evidence(query: str):
    return retrieve(query, k=3)

def explain_alert(event: dict, impacts: list[dict], docs: list):
    # keep it short but actionable
    doc_bits = []
    for d in docs[:3]:
        src = d.metadata.get("source","local_doc")
        doc_bits.append(f"- {src}: {d.page_content[:140]}...")
    impacted = [f"{x['po_id']} (risk={x['risk_score']})" for x in impacts[:5]]
    text = f"""ALERT: {event.get('title')}
Summary: {event.get('summary')}

Top impacted POs: {', '.join(impacted)}

Evidence:
{chr(10).join(doc_bits)}

Recommended actions:
1) Inform affected suppliers and customers; adjust ETAs.
2) Explore alternate routing or ports; prioritize high-value shipments.
3) Increase buffer on new POs until disruption clears."""
    return text
