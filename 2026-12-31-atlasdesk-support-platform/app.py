"""AtlasDesk — Support Ticket Platform. © Wilmer Prada. All rights reserved."""
import os, secrets, sqlite3
from datetime import datetime, timedelta
from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY","atlasdesk-demo-secret"),
                  DATABASE=os.environ.get("ATLASDESK_DB", os.path.join(os.path.dirname(__file__),"atlasdesk.db")))
PRIORITIES=["Low","Medium","High","Critical"]; STATUSES=["Open","In progress","Waiting","Resolved"]
CATEGORIES=["Account","Billing","Technical","Feature request","Other"]
SLA_HOURS={"Critical":4,"High":8,"Medium":24,"Low":72}

def db():
    if "db" not in g:
        g.db=sqlite3.connect(app.config["DATABASE"]); g.db.row_factory=sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db
@app.teardown_appcontext
def close_db(_=None):
    d=g.pop("db",None)
    if d: d.close()
def init_db():
    d=db(); d.executescript("""
    CREATE TABLE IF NOT EXISTS agents(id INTEGER PRIMARY KEY,name TEXT NOT NULL,specialty TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY,code TEXT UNIQUE NOT NULL,subject TEXT NOT NULL,
      requester TEXT NOT NULL,email TEXT NOT NULL,category TEXT NOT NULL,priority TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'Open',description TEXT NOT NULL,agent_id INTEGER REFERENCES agents(id),
      created_at TEXT NOT NULL,sla_due TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY,ticket_id INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
      author TEXT NOT NULL,body TEXT NOT NULL,created_at TEXT NOT NULL);
    """)
    if not d.execute("SELECT 1 FROM agents LIMIT 1").fetchone():
        agents=[("Marta Ruiz","Technical support"),("Diego Sanz","Billing"),("Lucía Vidal","Accounts"),("Omar Benali","Product")]
        d.executemany("INSERT INTO agents(name,specialty) VALUES (?,?)",agents)
        now=datetime.now()
        samples=[("Cannot reset my password","Ana López","ana@example.com","Account","High","Open","The reset link expires before I can use it.",3),
                 ("Invoice total looks wrong","Carlos Méndez","carlos@example.com","Billing","Medium","In progress","VAT is applied twice on the last invoice.",2),
                 ("Dashboard loads slowly","Sofia Martín","sofia@example.com","Technical","Critical","Open","Reports take more than a minute to open.",1),
                 ("Add CSV export","Pablo Torres","pablo@example.com","Feature request","Low","Waiting","We need to export monthly reports as CSV.",4),
                 ("Two-factor codes delayed","Elena Gil","elena@example.com","Technical","High","Resolved","Codes arrived several minutes late.",1)]
        for subject,req,email,cat,prio,status,desc,agent in samples:
            created=now-timedelta(hours=6); due=created+timedelta(hours=SLA_HOURS[prio])
            d.execute("INSERT INTO tickets(code,subject,requester,email,category,priority,status,description,agent_id,created_at,sla_due) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                      ("AT-"+secrets.token_hex(3).upper(),subject,req,email,cat,prio,status,desc,agent,created.isoformat(timespec="minutes"),due.isoformat(timespec="minutes")))
    d.commit()
@app.before_request
def setup(): init_db()

@app.route("/")
def index():
    d=db(); stats={s:d.execute("SELECT COUNT(*) FROM tickets WHERE status=?", (s,)).fetchone()[0] for s in STATUSES}
    stats["total"]=sum(stats.values())
    stats["overdue"]=d.execute("SELECT COUNT(*) FROM tickets WHERE status!='Resolved' AND sla_due<?",(datetime.now().isoformat(timespec="minutes"),)).fetchone()[0]
    recent=d.execute("SELECT t.*,a.name agent FROM tickets t LEFT JOIN agents a ON a.id=t.agent_id ORDER BY t.created_at DESC LIMIT 5").fetchall()
    return render_template("index.html",stats=stats,recent=recent)

@app.route("/tickets")
def tickets():
    q=request.args.get("q","").strip(); status=request.args.get("status",""); priority=request.args.get("priority","")
    sql="SELECT t.*,a.name agent FROM tickets t LEFT JOIN agents a ON a.id=t.agent_id WHERE 1=1"; args=[]
    if q: sql+=" AND (t.subject LIKE ? OR t.requester LIKE ? OR t.code LIKE ?)"; args += [f"%{q}%"]*3
    if status in STATUSES: sql+=" AND t.status=?"; args.append(status)
    if priority in PRIORITIES: sql+=" AND t.priority=?"; args.append(priority)
    sql+=" ORDER BY CASE t.priority WHEN 'Critical' THEN 0 WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,t.created_at DESC"
    return render_template("tickets.html",tickets=db().execute(sql,args).fetchall(),q=q,status=status,priority=priority,statuses=STATUSES,priorities=PRIORITIES)

@app.route("/tickets/new",methods=["GET","POST"])
def new_ticket():
    agents=db().execute("SELECT * FROM agents ORDER BY name").fetchall(); errors=[]; form={}
    if request.method=="POST":
        form={k:request.form.get(k,"").strip() for k in ["subject","requester","email","category","priority","description","agent_id"]}
        if len(form["subject"])<6: errors.append("Subject must be at least 6 characters.")
        if not form["requester"]: errors.append("Your name is required.")
        if "@" not in form["email"] or "." not in form["email"].split("@")[-1]: errors.append("Enter a valid email address.")
        if form["category"] not in CATEGORIES: errors.append("Choose a valid category.")
        if form["priority"] not in PRIORITIES: errors.append("Choose a valid priority.")
        if len(form["description"])<20: errors.append("Description must be at least 20 characters.")
        if not errors:
            now=datetime.now(); code="AT-"+secrets.token_hex(3).upper()
            cur=db().execute("INSERT INTO tickets(code,subject,requester,email,category,priority,description,agent_id,created_at,sla_due) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (code,form["subject"],form["requester"],form["email"],form["category"],form["priority"],form["description"],
                 int(form["agent_id"]) if form["agent_id"].isdigit() else None,now.isoformat(timespec="minutes"),
                 (now+timedelta(hours=SLA_HOURS[form["priority"]])).isoformat(timespec="minutes")))
            db().commit(); flash(f"Ticket {code} created. SLA target: {SLA_HOURS[form['priority']]} hours.","success")
            return redirect(url_for("ticket_detail",ticket_id=cur.lastrowid))
    return render_template("new_ticket.html",agents=agents,categories=CATEGORIES,priorities=PRIORITIES,errors=errors,form=form)

@app.route("/tickets/<int:ticket_id>",methods=["GET","POST"])
def ticket_detail(ticket_id):
    d=db(); ticket=d.execute("SELECT t.*,a.name agent FROM tickets t LEFT JOIN agents a ON a.id=t.agent_id WHERE t.id=?",(ticket_id,)).fetchone()
    if not ticket: abort(404)
    if request.method=="POST":
        action=request.form.get("action")
        if action=="status" and request.form.get("status") in STATUSES:
            d.execute("UPDATE tickets SET status=? WHERE id=?",(request.form["status"],ticket_id)); d.commit(); flash("Status updated.","success")
        elif action=="comment":
            body=request.form.get("body","").strip()
            if len(body)>=3:
                d.execute("INSERT INTO comments(ticket_id,author,body,created_at) VALUES (?,?,?,?)",(ticket_id,"Support team",body,datetime.now().isoformat(timespec="minutes"))); d.commit(); flash("Reply added.","success")
            else: flash("Reply is too short.","danger")
        return redirect(url_for("ticket_detail",ticket_id=ticket_id))
    comments=d.execute("SELECT * FROM comments WHERE ticket_id=? ORDER BY created_at",(ticket_id,)).fetchall()
    return render_template("ticket_detail.html",ticket=ticket,comments=comments,statuses=STATUSES)

@app.route("/help")
def help_page(): return render_template("help.html",sla=SLA_HOURS)
@app.errorhandler(404)
def not_found(_): return render_template("404.html"),404
if __name__=="__main__": app.run(debug=True)
