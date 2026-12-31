import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import app as atlas
def client(tmp_path):
    atlas.app.config.update(TESTING=True, DATABASE=str(tmp_path/"test.db"))
    return atlas.app.test_client()
def test_dashboard_and_queue(tmp_path):
    c=client(tmp_path); assert c.get("/").status_code==200
    assert b"Ticket queue" in c.get("/tickets").data
def test_create_ticket_and_validation(tmp_path):
    c=client(tmp_path)
    bad=c.post("/tickets/new",data={"subject":"Hi","requester":"","email":"bad","category":"Technical","priority":"High","description":"short"})
    assert b"valid email" in bad.data
    ok=c.post("/tickets/new",data={"subject":"Printer is offline","requester":"Ana","email":"ana@example.com","category":"Technical","priority":"High","description":"The office printer stopped responding this morning.","agent_id":"1"},follow_redirects=True)
    assert b"Printer is offline" in ok.data and b"created" in ok.data
def test_404(tmp_path):
    assert client(tmp_path).get("/tickets/9999").status_code==404
