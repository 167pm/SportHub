from datetime import datetime, date, time, timezone, timedelta
import csv, io
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from .db import db
from .models import Club, Employee, User, Criterion, Assessment, Answer, Feedback
from .security import current_user, verify_password, token, allowed, writer
from .metrics import competence, service_metrics

app = FastAPI(title='SportHub 2.0', version='2.0.0')
class Login(BaseModel):
    username: str = Field(min_length=1,max_length=100)
    password: str = Field(min_length=1,max_length=200)
class EmployeeIn(BaseModel):
    club_id: int
    name: str = Field(min_length=2,max_length=120)
    position: str = Field(min_length=2,max_length=100)
class AssessmentIn(BaseModel):
    employee_id: int
    answers: dict[int,int]
class FeedbackIn(BaseModel):
    rating: int = Field(ge=1,le=5)
    recommendation: int = Field(ge=0,le=10)
    comment: str = Field(default='',max_length=1000)
def obj(row, fields): return {k:getattr(row,k) for k in fields.split()}
def scope(s,u,club_id=None):
    if club_id is not None: allowed(u, club_id)
    stmt = select(Club)
    if u.role != 'admin': stmt = stmt.where(Club.id == u.club_id)
    if club_id is not None: stmt = stmt.where(Club.id == club_id)
    return list(s.scalars(stmt))
@app.get('/api/health')
def health(): return {'status':'ok'}
@app.post('/api/login')
def login(data: Login,s: Session=Depends(db)):
    u=s.scalar(select(User).where(User.username==data.username))
    if not u or not verify_password(data.password,u.password_hash): raise HTTPException(401,'Неверный логин или пароль')
    return {'access_token':token(u),'role':u.role,'username':u.username}
@app.get('/api/me')
def me(u: User=Depends(current_user)): return obj(u,'id username role club_id')
@app.get('/api/clubs')
def clubs(u: User=Depends(current_user),s: Session=Depends(db)):
    return [obj(c,'id name slug') for c in scope(s,u)]
@app.get('/api/employees')
def employees(club_id:int|None=None,u: User=Depends(current_user),s: Session=Depends(db)):
    ids=[c.id for c in scope(s,u,club_id)]
    return [obj(e,'id club_id name position') for e in s.scalars(select(Employee).where(Employee.club_id.in_(ids)).order_by(Employee.name))]
@app.post('/api/employees',status_code=201)
def create_employee(data:EmployeeIn,u:User=Depends(current_user),s:Session=Depends(db)):
    writer(u); allowed(u,data.club_id)
    if not s.get(Club,data.club_id): raise HTTPException(404,'Филиал не найден')
    e=Employee(**data.model_dump()); s.add(e); s.commit(); return obj(e,'id club_id name position')
@app.get('/api/criteria')
def criteria(u:User=Depends(current_user),s:Session=Depends(db)):
    return [obj(c,'id name weight') for c in s.scalars(select(Criterion).order_by(Criterion.id))]
@app.post('/api/assessments',status_code=201)
def assess(data:AssessmentIn,u:User=Depends(current_user),s:Session=Depends(db)):
    writer(u); employee=s.get(Employee,data.employee_id)
    if not employee: raise HTTPException(404,'Сотрудник не найден')
    allowed(u,employee.club_id)
    criteria=list(s.scalars(select(Criterion)))
    if not criteria or set(data.answers)!=set(c.id for c in criteria) or any(v<1 or v>5 for v in data.answers.values()):
        raise HTTPException(422,'Необходимо оценить каждый критерий от 1 до 5')
    score=competence([(data.answers[c.id],c.weight) for c in criteria])
    a=Assessment(employee_id=employee.id,author_id=u.id,score=score); s.add(a); s.flush()
    s.add_all([Answer(assessment_id=a.id,criterion_id=c.id,value=data.answers[c.id],weight=c.weight) for c in criteria]); s.commit()
    return obj(a,'id employee_id score created_at')
@app.get('/api/public/clubs/{slug}')
def public_club(slug:str,s:Session=Depends(db)):
    c=s.scalar(select(Club).where(Club.slug==slug))
    if not c: raise HTTPException(404,'Филиал не найден')
    return obj(c,'name slug')
@app.post('/api/public/clubs/{slug}/feedback',status_code=201)
def feedback(slug:str,data:FeedbackIn,s:Session=Depends(db)):
    c=s.scalar(select(Club).where(Club.slug==slug))
    if not c: raise HTTPException(404,'Филиал не найден')
    s.add(Feedback(club_id=c.id,**data.model_dump())); s.commit(); return {'saved':True}

def period_filter(stmt, model, start, end):
    if start and end and start>end: raise HTTPException(422,'Неверный период')
    if start: stmt=stmt.where(model.created_at>=datetime.combine(start,time.min,tzinfo=timezone.utc))
    if end: stmt=stmt.where(model.created_at<datetime.combine(end+timedelta(days=1),time.min,tzinfo=timezone.utc))
    return stmt

def report(s,u,club_id,start,end):
    cs=scope(s,u,club_id); ids=[c.id for c in cs]
    em=list(s.scalars(select(Employee).where(Employee.club_id.in_(ids))))
    es={e.id:e for e in em}; names={c.id:c.name for c in cs}
    feedback=list(s.scalars(period_filter(select(Feedback).where(Feedback.club_id.in_(ids)),Feedback,start,end).order_by(Feedback.created_at.desc())))
    assessments=list(s.scalars(period_filter(select(Assessment).where(Assessment.employee_id.in_(list(es))),Assessment,start,end).order_by(Assessment.created_at.desc(),Assessment.id.desc())))
    latest={}
    for a in assessments: latest.setdefault(a.employee_id,a)
    ranks=sorted([{'id':e.id,'name':e.name,'position':e.position,'club':names[e.club_id],'score':latest[e.id].score} for e in em if e.id in latest],key=lambda e:(-e['score'],e['name'],e['id']))
    last=None; rank=0
    for i,r in enumerate(ranks,1):
        if r['score']!=last: rank=i; last=r['score']
        r['rank']=rank
    metrics=service_metrics([(f.rating,f.recommendation) for f in feedback])
    metrics['competence']=round(sum(r['score'] for r in ranks)/len(ranks),2) if ranks else None
    metrics['employees']=len(em); metrics['assessed']=len(ranks)
    by_club=[{'name':c.name,**service_metrics([(f.rating,f.recommendation) for f in feedback if f.club_id==c.id])} for c in cs]
    days={}
    for f in feedback: days.setdefault(f.created_at.date().isoformat(),[]).append(f.rating)
    return {'metrics':metrics,'ranking':ranks,'clubs':by_club,'trend':[{'date':d,'average':round(sum(v)/len(v),2),'count':len(v)} for d,v in sorted(days.items())], 'feedback':[dict(obj(f,'id rating recommendation comment created_at'),club=names[f.club_id]) for f in feedback[:100]],'assessments':[dict(obj(a,'id score created_at'),employee=es[a.employee_id].name) for a in assessments[:100]]}
@app.get('/api/dashboard')
def dashboard(club_id:int|None=None,start:date|None=None,end:date|None=None,u:User=Depends(current_user),s:Session=Depends(db)):
    return report(s,u,club_id,start,end)
@app.get('/api/export')
def export(club_id:int|None=None,start:date|None=None,end:date|None=None,u:User=Depends(current_user),s:Session=Depends(db)):
    out=io.StringIO(); w=csv.writer(out,delimiter=';'); w.writerow(['Место','Сотрудник','Должность','Филиал','Индекс, %'])
    def safe(v): return "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v
    for r in report(s,u,club_id,start,end)['ranking']: w.writerow([r['rank'],safe(r['name']),safe(r['position']),safe(r['club']),r['score']])
    return Response('\ufeff'+out.getvalue(),media_type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename=sporthub-ranking.csv'})
