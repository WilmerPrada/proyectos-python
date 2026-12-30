"""TaskFlow API - demo FastAPI app with SQLite. © Wilmer Prada. All rights reserved."""
import sqlite3, hashlib, secrets
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel

app = FastAPI(title="TaskFlow API", version="1.0.0")
DB="taskflow.db"
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE, pw TEXT, token TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, user_id INT, title TEXT, done INT DEFAULT 0)")
    return c
class Auth(BaseModel): email:str; password:str
class Task(BaseModel): title:str
def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()
def user_from(token):
    c=db(); u=c.execute("SELECT * FROM users WHERE token=?", (token,)).fetchone(); c.close()
    if not u: raise HTTPException(401,"Invalid token")
    return u
@app.get("/")
def root(): return {"name":"TaskFlow API","docs":"/docs","status":"ok"}
@app.post("/register")
def register(a:Auth):
    c=db(); token=secrets.token_hex(16)
    try: c.execute("INSERT INTO users(email,pw,token) VALUES(?,?,?)",(a.email,hash_pw(a.password),token)); c.commit()
    except sqlite3.IntegrityError: raise HTTPException(400,"User exists")
    c.close(); return {"token":token}
@app.post("/login")
def login(a:Auth):
    c=db(); u=c.execute("SELECT * FROM users WHERE email=? AND pw=?",(a.email,hash_pw(a.password))).fetchone(); c.close()
    if not u: raise HTTPException(401,"Bad credentials")
    return {"token":u["token"]}
@app.post("/tasks")
def create(t:Task, authorization:str=Header(default="")):
    u=user_from(authorization.replace("Bearer ","")); c=db()
    cur=c.execute("INSERT INTO tasks(user_id,title) VALUES(?,?)",(u["id"],t.title)); c.commit(); tid=cur.lastrowid; c.close()
    return {"id":tid,"title":t.title,"done":False}
@app.get("/tasks")
def list_tasks(authorization:str=Header(default="")):
    u=user_from(authorization.replace("Bearer ","")); c=db()
    rows=[dict(r) for r in c.execute("SELECT id,title,done FROM tasks WHERE user_id=?",(u["id"],))]; c.close()
    return rows
