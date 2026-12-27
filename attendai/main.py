"""AttendAI HTTP API and web entrypoint."""
import csv
import io
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db, ml

load_dotenv()
WEB = Path(__file__).resolve().parent.parent / "web"
COOKIE = "attendai_session"
SESSION_SECONDS = 60 * 60 * 12

@asynccontextmanager
async def lifespan(app):
    db.initialize()
    yield

app = FastAPI(title="AttendAI", version="1.0.0", lifespan=lifespan)
app.mount("/assets", StaticFiles(directory=WEB), name="assets")

@app.middleware("http")
async def security(request: Request, call_next):
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        if request.headers.get("x-attendai") != "1":
            return JSONResponse({"detail": "Invalid request."}, status_code=403)
        try:
            size = int(request.headers.get("content-length", "0"))
        except ValueError:
            return JSONResponse({"detail":"Invalid request length."},status_code=400)
        if size > 12 * 1024 * 1024:
            return JSONResponse({"detail":"Upload exceeds size limit."},status_code=413)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB / "index.html")

@app.get("/health")
def health():
    return {"status":"ok"}

class Registration(BaseModel):
    name: str = Field(min_length=2,max_length=80)
    email: str = Field(min_length=5,max_length=160)
    password: str = Field(min_length=10,max_length=128)
    role: str
    roll: str = Field(default="",max_length=40)

class Login(BaseModel):
    email: str = Field(max_length=160)
    password: str = Field(max_length=128)

class Course(BaseModel):
    title: str = Field(min_length=2,max_length=100)
    section: str = Field(min_length=1,max_length=50)

class Join(BaseModel):
    code: str = Field(min_length=4,max_length=16)

class Media(BaseModel):
    kind: str
    data: str = Field(max_length=11_184_820)
    consent: bool = False

class ClassRecord(BaseModel):
    date: date
    label: str = Field(min_length=1,max_length=80)
    method: str = "manual"
    present_ids: list[int] = Field(max_length=2000)
    roster_ids: list[int] = Field(max_length=2000)

def public_user(row):
    return {k:row[k] for k in ("id","name","role","email","roll")}

def current_user(request, role=None):
    token = request.cookies.get(COOKIE)
    if not token:
        raise HTTPException(401,"Please sign in.")
    with db.connect() as con:
        user = con.execute("""SELECT a.* FROM accounts a JOIN auth_sessions s
            ON a.id=s.user_id WHERE s.token_hash=? AND s.expires>?""",
            (db.token_hash(token),int(time.time()))).fetchone()
    if not user:
        raise HTTPException(401,"Your session has expired. Sign in again.")
    if role and user["role"] != role:
        raise HTTPException(403,"This action is not available for your role.")
    return user

def set_session(response, user_id):
    token = secrets.token_urlsafe(32)
    with db.connect() as con:
        con.execute("DELETE FROM auth_sessions WHERE expires<=?",(int(time.time()),))
        con.execute("INSERT INTO auth_sessions VALUES(?,?,?)",(db.token_hash(token),user_id,int(time.time())+SESSION_SECONDS))
    response.set_cookie(COOKIE,token,max_age=SESSION_SECONDS,httponly=True,samesite="strict",
                        secure=os.getenv("ATTENDAI_SECURE_COOKIE","false").lower()=="true",path="/")

@app.post("/api/register", status_code=201)
def register(payload: Registration, response: Response):
    email=payload.email.strip().lower()
    name=payload.name.strip()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email) or len(name)<2:
        raise HTTPException(400,"Enter a valid email and name.")
    if payload.role not in {"teacher","student"}:
        raise HTTPException(400,"Select a valid account role.")
    if payload.role=="teacher" and os.getenv("ATTENDAI_ALLOW_TEACHER_SIGNUP","true").lower()!="true":
        raise HTTPException(403,"Teacher registration is disabled.")
    if payload.role=="student" and not payload.roll.strip():
        raise HTTPException(400,"Enter your roll number.")
    hashed=db.password_hash(payload.password)
    try:
        with db.connect() as con:
            cursor=con.execute("INSERT INTO accounts(role,name,email,password_hash,roll) VALUES(?,?,?,?,?)",
                (payload.role,name,email,hashed,payload.roll.strip() if payload.role=="student" else None))
            user=con.execute("SELECT * FROM accounts WHERE id=?",(cursor.lastrowid,)).fetchone()
    except sqlite3.IntegrityError:
        raise HTTPException(409,"An account already exists for this email.")
    set_session(response,user["id"])
    return public_user(user)

@app.post("/api/login")
def login(payload: Login, response: Response):
    with db.connect() as con:
        user=con.execute("SELECT * FROM accounts WHERE email=?",(payload.email.strip().lower(),)).fetchone()
    if not user or not db.verify_password(payload.password,user["password_hash"]):
        raise HTTPException(401,"Incorrect email or password.")
    set_session(response,user["id"])
    return public_user(user)

@app.post("/api/logout")
def logout(request: Request,response: Response):
    token=request.cookies.get(COOKIE)
    if token:
        with db.connect() as con:
            con.execute("DELETE FROM auth_sessions WHERE token_hash=?",(db.token_hash(token),))
    response.delete_cookie(COOKIE,path="/")
    return {"ok":True}

@app.get("/api/me")
def me(request: Request):
    return public_user(current_user(request))

def own_course(con, course_id, teacher_id):
    course=con.execute("SELECT * FROM courses WHERE id=? AND teacher_id=?",(course_id,teacher_id)).fetchone()
    if not course:
        raise HTTPException(404,"Course not found.")
    return course

def roster(con,course_id):
    return db.rows(con.execute("""SELECT a.id,a.name,a.roll,
        EXISTS(SELECT 1 FROM biometrics b WHERE b.student_id=a.id AND b.kind='face') AS face_ready,
        EXISTS(SELECT 1 FROM biometrics b WHERE b.student_id=a.id AND b.kind='voice') AS voice_ready
        FROM memberships m JOIN accounts a ON a.id=m.student_id
        WHERE m.course_id=? ORDER BY a.name COLLATE NOCASE,a.id""",(course_id,)))

@app.get("/api/courses")
def courses(request: Request):
    user=current_user(request)
    with db.connect() as con:
        if user["role"]=="teacher":
            return db.rows(con.execute("""SELECT c.*,
                (SELECT COUNT(*) FROM memberships WHERE course_id=c.id) students,
                (SELECT COUNT(*) FROM classes WHERE course_id=c.id) total,
                (SELECT COALESCE(SUM(a.present)*100.0/NULLIF(COUNT(*),0),0)
                 FROM attendance a JOIN classes l ON l.id=a.class_id WHERE l.course_id=c.id) attendance_rate
                FROM courses c WHERE c.teacher_id=? ORDER BY c.id DESC""",(user["id"],)))
        return db.rows(con.execute("""SELECT c.id,c.title,c.section,c.code,t.name teacher,
            (SELECT COUNT(*) FROM attendance a JOIN classes l ON l.id=a.class_id
                WHERE l.course_id=c.id AND a.student_id=m.student_id) total,
            (SELECT COALESCE(SUM(a.present),0) FROM attendance a JOIN classes l ON l.id=a.class_id
                WHERE l.course_id=c.id AND a.student_id=m.student_id) attended
            FROM memberships m JOIN courses c ON c.id=m.course_id JOIN accounts t ON t.id=c.teacher_id
            WHERE m.student_id=? ORDER BY c.title""",(user["id"],)))

@app.post("/api/courses",status_code=201)
def create_course(payload: Course,request: Request):
    user=current_user(request,"teacher")
    title,section=payload.title.strip(),payload.section.strip()
    if len(title)<2 or not section:
        raise HTTPException(400,"Enter a course title and section.")
    code=secrets.token_hex(4).upper()
    with db.connect() as con:
        ident=con.execute("INSERT INTO courses(teacher_id,title,section,code) VALUES(?,?,?,?)",
                          (user["id"],title,section,code)).lastrowid
    return {"id":ident,"code":code}

@app.post("/api/join")
def join(payload: Join,request: Request):
    user=current_user(request,"student")
    with db.connect() as con:
        course=con.execute("SELECT id FROM courses WHERE code=?",(payload.code.strip().upper(),)).fetchone()
        if not course:
            raise HTTPException(404,"Course code not found.")
        con.execute("INSERT OR IGNORE INTO memberships(course_id,student_id) VALUES(?,?)",(course["id"],user["id"]))
    return {"ok":True}

@app.delete("/api/courses/{course_id}/membership")
def leave(course_id: int,request: Request):
    user=current_user(request,"student")
    with db.connect() as con:
        con.execute("DELETE FROM memberships WHERE course_id=? AND student_id=?",(course_id,user["id"]))
    return {"ok":True}

@app.get("/api/courses/{course_id}/roster")
def course_roster(course_id: int,request: Request):
    user=current_user(request,"teacher")
    with db.connect() as con:
        own_course(con,course_id,user["id"])
        return roster(con,course_id)

@app.get("/api/biometrics")
def biometric_status(request: Request):
    user=current_user(request,"student")
    with db.connect() as con:
        records=db.rows(con.execute("SELECT kind,created_at FROM biometrics WHERE student_id=?",(user["id"],)))
    return {r["kind"]:r["created_at"] for r in records}

def extract(payload):
    if payload.kind not in {"face","voice"}:
        raise HTTPException(400,"Unknown recognition mode.")
    try:
        return ml.vectors_for(payload.kind,ml.decode_media(payload.data))
    except ml.ModelUnavailable as exc:
        raise HTTPException(503,str(exc))
    except ValueError as exc:
        raise HTTPException(400,str(exc))

@app.post("/api/biometrics")
def enroll_biometrics(payload: Media,request: Request):
    user=current_user(request,"student")
    if not payload.consent:
        raise HTTPException(400,"Explicit consent is required.")
    vectors=extract(payload)
    if len(vectors)!=1:
        raise HTTPException(400,"Provide a clear recording or photo of exactly one person.")
    with db.connect() as con:
        con.execute("""INSERT INTO biometrics(student_id,kind,vector) VALUES(?,?,?)
            ON CONFLICT(student_id,kind) DO UPDATE SET vector=excluded.vector,created_at=CURRENT_TIMESTAMP""",
            (user["id"],payload.kind,json.dumps(vectors[0],allow_nan=False)))
    return {"ok":True}

@app.delete("/api/biometrics/{kind}")
def erase_biometrics(kind: str,request: Request):
    user=current_user(request,"student")
    if kind not in {"face","voice"}:
        raise HTTPException(400,"Unknown recognition mode.")
    with db.connect() as con:
        con.execute("DELETE FROM biometrics WHERE student_id=? AND kind=?",(user["id"],kind))
    return {"ok":True}

@app.post("/api/courses/{course_id}/analyze")
def analyze(course_id: int,payload: Media,request: Request):
    user=current_user(request,"teacher")
    if not payload.consent:
        raise HTTPException(400,"Confirm permission to process this media.")
    with db.connect() as con:
        own_course(con,course_id,user["id"])
        candidates={r["student_id"]:json.loads(r["vector"]) for r in con.execute("""SELECT b.student_id,b.vector
           FROM biometrics b JOIN memberships m ON b.student_id=m.student_id
           WHERE m.course_id=? AND b.kind=?""",(course_id,payload.kind))}
    if not candidates:
        raise HTTPException(400,"No consenting students in this course have enrolled this recognition method.")
    vectors=extract(payload)
    matches={}
    unknown=0
    for vector in vectors:
        result=ml.match_vector(vector,candidates,payload.kind)
        if result is None:
            unknown+=1
        else:
            matches[result["student_id"]]=result
    return {"matches":list(matches.values()),"detected":len(vectors),"unmatched":unknown,
            "metric":"distance" if payload.kind=="face" else "cosine_similarity"}

@app.post("/api/courses/{course_id}/classes",status_code=201)
def save_class(course_id: int,payload: ClassRecord,request: Request):
    user=current_user(request,"teacher")
    if payload.method not in {"manual","face","voice","mixed"} or not payload.label.strip():
        raise HTTPException(400,"Invalid session details.")
    if payload.date > date.today():
        raise HTTPException(400,"Attendance cannot be recorded for a future date.")
    try:
        with db.connect() as con:
            con.execute("BEGIN IMMEDIATE")
            own_course(con,course_id,user["id"])
            actual={r["id"] for r in roster(con,course_id)}
            present=set(payload.present_ids)
            if not actual or set(payload.roster_ids)!=actual or not present.issubset(actual):
                raise HTTPException(409,"The roster changed. Reload it before saving.")
            ident=con.execute("INSERT INTO classes(course_id,date,label,method) VALUES(?,?,?,?)",
                (course_id,payload.date.isoformat(),payload.label.strip(),payload.method)).lastrowid
            con.executemany("INSERT INTO attendance(class_id,student_id,present) VALUES(?,?,?)",
                            [(ident,s,int(s in present)) for s in actual])
    except sqlite3.IntegrityError:
        raise HTTPException(409,"A session with the same date and label already exists.")
    return {"id":ident,"present":len(present),"total":len(actual)}

@app.get("/api/courses/{course_id}/classes")
def classes(course_id: int,request: Request):
    user=current_user(request,"teacher")
    with db.connect() as con:
        own_course(con,course_id,user["id"])
        return db.rows(con.execute("""SELECT l.id,l.date,l.label,l.method,COUNT(a.student_id) total,
            COALESCE(SUM(a.present),0) present FROM classes l JOIN attendance a ON a.class_id=l.id
            WHERE l.course_id=? GROUP BY l.id ORDER BY l.date DESC,l.id DESC""",(course_id,)))

@app.get("/api/courses/{course_id}/classes/{class_id}")
def class_detail(course_id: int,class_id: int,request: Request):
    user=current_user(request,"teacher")
    with db.connect() as con:
        own_course(con,course_id,user["id"])
        return db.rows(con.execute("""SELECT a.present,s.name,s.roll FROM attendance a JOIN accounts s
            ON s.id=a.student_id JOIN classes l ON l.id=a.class_id
            WHERE l.course_id=? AND l.id=? ORDER BY s.name""",(course_id,class_id)))

@app.get("/api/student/history")
def student_history(request: Request):
    user=current_user(request,"student")
    with db.connect() as con:
        return db.rows(con.execute("""SELECT l.date,l.label,c.title,a.present FROM attendance a JOIN classes l
            ON l.id=a.class_id JOIN courses c ON c.id=l.course_id WHERE a.student_id=? ORDER BY l.date DESC,l.id DESC""",
            (user["id"],)))

def csv_safe(value):
    if isinstance(value,str) and value.lstrip().startswith(("=","+","-","@","\t","\r","\n")):
        return "'"+value
    return value

@app.get("/api/courses/{course_id}/export")
def export(course_id: int,request: Request):
    user=current_user(request,"teacher")
    with db.connect() as con:
        own_course(con,course_id,user["id"])
        records=con.execute("""SELECT l.date,l.label,s.roll,s.name,CASE WHEN a.present THEN 'Present' ELSE 'Absent' END status,
            l.method FROM attendance a JOIN classes l ON l.id=a.class_id JOIN accounts s ON s.id=a.student_id
            WHERE l.course_id=? ORDER BY l.date DESC,l.id,s.name""",(course_id,)).fetchall()
    out=io.StringIO(newline="")
    writer=csv.writer(out)
    writer.writerow(["Date","Session","Roll number","Student","Status","Method"])
    writer.writerows([[csv_safe(value) for value in row] for row in records])
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",
        headers={"Content-Disposition":f'attachment; filename="course-{course_id}-attendance.csv"'})
