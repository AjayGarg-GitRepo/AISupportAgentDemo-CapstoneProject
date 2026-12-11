import os,uuid
os.environ.setdefault("DEMO_API_TOKEN","synthetic-test-token-1234567890")
os.environ.setdefault("REVIEW_TOKEN","synthetic-review-token-1234567890")
os.environ["LIVE_RAG"]="false";os.environ["LIVE_GEMINI"]="false"
from fastapi.testclient import TestClient
from main import app
with TestClient(app) as c:
    h={"x-demo-token":os.environ["DEMO_API_TOKEN"]};r={"x-reviewer-token":os.environ["REVIEW_TOKEN"]}
    assert c.get("/health").status_code==200
    assert c.post("/support",json={"thread_id":"unauth","user_id":"alice","query":"Where is ORD-100?"}).status_code==401
    t=uuid.uuid4().hex
    def ask(q,thread=t,user="alice"):
        x=c.post("/support",headers=h,json={"thread_id":thread,"user_id":user,"query":q});assert x.status_code==200,x.text;return x.json()
    assert "In transit" in ask("Where is ORD-100?")["answer"]
    assert ask("When will it arrive?")["route"]=="order"
    assert ask("Where is ORD-200?",thread=uuid.uuid4().hex)["reason"]=="not_found_or_denied"
    assert c.post("/support",headers=h,json={"thread_id":t,"user_id":"bob","query":"Where is ORD-200?"}).status_code==403
    tid=uuid.uuid4().hex
    assert ask("My account was hacked",thread=tid)["pending_approval"]
    assert c.post("/approve",headers=r,json={"thread_id":tid,"user_id":"alice","approved":True}).json()["tool_result"]["synthetic"]
    tid=uuid.uuid4().hex
    assert ask("My account was hacked",thread=tid)["pending_approval"]
    assert c.post("/approve",headers=r,json={"thread_id":tid,"user_id":"alice","approved":False}).json()["reason"]=="approval_rejected"
    assert c.post("/evaluation/live-draft",headers=r,json={"query":"invoice dispute"}).json()["status"]=="disabled"
print("PASS: offline API smoke tests")
