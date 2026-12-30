from fastapi.testclient import TestClient
import app as m
m.DB="test.db"
import os
if os.path.exists("test.db"): os.remove("test.db")
client=TestClient(m.app)
def test_flow():
    assert client.get("/").status_code==200
    r=client.post("/register",json={"email":"demo@example.com","password":"demo1234"}); assert r.status_code==200
    h={"Authorization":"Bearer "+r.json()["token"]}
    assert client.post("/tasks",json={"title":"Ship it"},headers=h).status_code==200
    assert len(client.get("/tasks",headers=h).json())==1
