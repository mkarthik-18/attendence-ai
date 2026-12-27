import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from datetime import date

from fastapi.testclient import TestClient
from attendai.main import app
from attendai import db, ml

HEADERS={"X-AttendAI":"1"}

class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"ATTENDAI_DB":str(Path(self.tmp.name)/"test.sqlite"),"ATTENDAI_SECURE_COOKIE":"false","ATTENDAI_ALLOW_TEACHER_SIGNUP":"true"})
        self.env.start()
        self.teacher=TestClient(app,headers=HEADERS)
        self.student=TestClient(app,headers=HEADERS)
        self.other=TestClient(app,headers=HEADERS)
        self.teacher.__enter__()
        self.student.__enter__()
        self.other.__enter__()
        self.t=self.account(self.teacher,"teacher","teacher@example.com")
        self.s=self.account(self.student,"student","student@example.com")
        self.o=self.account(self.other,"teacher","other@example.com")
    def tearDown(self):
        self.other.__exit__(None,None,None)
        self.student.__exit__(None,None,None)
        self.teacher.__exit__(None,None,None)
        self.env.stop()
        self.tmp.cleanup()
    def account(self,client,role,email):
        r=client.post("/api/register",json={"role":role,"name":"Test "+role,"email":email,"password":"correct-horse-42","roll":"CS001"})
        self.assertEqual(r.status_code,201,r.text)
        self.assertNotIn("password_hash",r.json())
        return r.json()
    def create_course(self):
        r=self.teacher.post("/api/courses",json={"title":"Cyber Security","section":"A"})
        self.assertEqual(r.status_code,201,r.text)
        return r.json()
    def test_landing_and_auth(self):
        self.assertEqual(self.teacher.get("/health").json(),{"status":"ok"})
        self.assertIn("AttendAI",self.teacher.get("/").text)
        self.assertEqual(self.teacher.get("/assets/app.js").status_code,200)
        self.assertEqual(self.teacher.get("/api/me").json()["id"],self.t["id"])
        self.teacher.post("/api/logout")
        self.assertEqual(self.teacher.get("/api/me").status_code,401)
        self.assertEqual(self.teacher.post("/api/login",json={"email":"teacher@example.com","password":"wrong"}).status_code,401)
        self.assertEqual(self.teacher.post("/api/login",json={"email":"teacher@example.com","password":"correct-horse-42"}).status_code,200)
        with db.connect() as con:
            self.assertNotIn("correct-horse-42",con.execute("SELECT password_hash FROM accounts LIMIT 1").fetchone()[0])
    def test_attendance_flow_and_scope(self):
        course=self.create_course()
        path="/api/courses/"+str(course["id"])
        self.assertEqual(self.student.post("/api/join",json={"code":course["code"]}).status_code,200)
        self.assertEqual(self.student.post("/api/join",json={"code":course["code"]}).status_code,200)
        self.assertEqual(len(self.teacher.get(path+"/roster").json()),1)
        self.assertEqual(self.other.get(path+"/roster").status_code,404)
        self.assertEqual(self.student.get(path+"/roster").status_code,403)
        record={"date":date.today().isoformat(),"label":"Period 1","method":"manual","present_ids":[self.s["id"]],"roster_ids":[self.s["id"]]}
        self.assertEqual(self.teacher.post(path+"/classes",json={**record,"roster_ids":[]}).status_code,409)
        self.assertEqual(self.teacher.post(path+"/classes",json=record).status_code,201)
        self.assertEqual(self.teacher.post(path+"/classes",json=record).status_code,409)
        self.assertEqual(self.student.get("/api/courses").json()[0]["attended"],1)
        self.assertEqual(self.student.get("/api/student/history").json()[0]["present"],1)
        self.assertIn("Present",self.teacher.get(path+"/export").text)
        self.assertEqual(self.other.get(path+"/export").status_code,404)
        self.assertEqual(self.student.delete(path+"/membership").status_code,200)
        self.assertEqual(len(self.student.get("/api/courses").json()),0)
        self.assertEqual(len(self.student.get("/api/student/history").json()),1)
    def test_biometric_consent_scoped_suggestions_and_deletion(self):
        course=self.create_course()
        path="/api/courses/"+str(course["id"])
        self.student.post("/api/join",json={"code":course["code"]})
        sample={"kind":"face","data":"YWJj","consent":False}
        self.assertEqual(self.student.post("/api/biometrics",json=sample).status_code,400)
        with patch("attendai.ml.vectors_for",return_value=[[0.0,1.0]]):
            self.assertEqual(self.student.post("/api/biometrics",json={**sample,"consent":True}).status_code,200)
            self.assertEqual(self.teacher.post(path+"/analyze",json=sample).status_code,400)
            r=self.teacher.post(path+"/analyze",json={**sample,"consent":True})
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(r.json()["matches"][0]["student_id"],self.s["id"])
            self.assertEqual(self.other.post(path+"/analyze",json={**sample,"consent":True}).status_code,404)
            self.assertEqual(self.teacher.get(path+"/classes").json(),[])
        self.assertEqual(self.student.delete("/api/biometrics/face").status_code,200)
        self.assertEqual(self.student.get("/api/biometrics").json(),{})
        self.assertEqual(self.teacher.post(path+"/analyze",json={**sample,"consent":True}).status_code,400)
    def test_post_requires_header(self):
        with TestClient(app) as client:
            self.assertEqual(client.post("/api/logout").status_code,403)

class MatchingTests(unittest.TestCase):
    def test_face_accept_reject_and_ambiguity(self):
        self.assertEqual(ml.match_vector([0.02,0.01],{1:[0,0],2:[1,1]},"face")["student_id"],1)
        self.assertIsNone(ml.match_vector([3,3],{1:[0,0]},"face"))
        self.assertIsNone(ml.match_vector([0,0],{1:[0.1,0],2:[-0.1,0]},"face"))
    def test_voice_accept_reject(self):
        self.assertEqual(ml.match_vector([1,0],{3:[1,0],4:[0,1]},"voice")["student_id"],3)
        self.assertIsNone(ml.match_vector([0,1],{3:[1,0]},"voice"))
        self.assertIsNone(ml.match_vector([1,0],{3:[1,0],4:[1,0]},"voice"))
    def test_bad_media(self):
        with self.assertRaises(ValueError): ml.decode_media("!")
        with self.assertRaises(ValueError): ml.decode_media("")
        self.assertEqual(ml.decode_media("YWJj"),b"abc")

if __name__=="__main__":
    unittest.main()
