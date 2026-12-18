import os
from datetime import timedelta
from sqlalchemy import select
from .db import SessionLocal
from .models import Club, User, Employee, Criterion, Assessment, Answer, Feedback, now
from .metrics import competence
from .security import hash_password

def seed():
    with SessionLocal() as s:
        if s.scalar(select(Club.id).limit(1)): return
        password=os.environ['DEMO_PASSWORD']
        if len(password)<12: raise ValueError('DEMO_PASSWORD must be at least 12 characters')
        clubs=[Club(name='SportHub Центр',slug='center'),Club(name='SportHub Север',slug='north')]; s.add_all(clubs); s.flush()
        users=[User(username='admin',role='admin',password_hash=hash_password(password)),User(username='manager',role='manager',club_id=clubs[0].id,password_hash=hash_password(password)),User(username='viewer',role='viewer',club_id=clubs[0].id,password_hash=hash_password(password))]; s.add_all(users)
        criteria=[Criterion(name=n,weight=w) for n,w in [('Коммуникация',3),('Знание услуг',2),('Стандарты сервиса',3),('Работа с жалобами',2)]]; s.add_all(criteria)
        people=[Employee(club_id=clubs[i%2].id,name=n,position=p) for i,(n,p) in enumerate([('Анна Смирнова','Администратор'),('Иван Волков','Тренер'),('Мария Соколова','Менеджер'),('Алексей Орлов','Тренер'),('Елена Кузнецова','Администратор'),('Дмитрий Петров','Менеджер')])]; s.add_all(people); s.flush()
        for i,e in enumerate(people):
            vals=[5,4,3+i%3,4+i%2]; a=Assessment(employee_id=e.id,author_id=users[0].id,score=competence([(v,c.weight) for v,c in zip(vals,criteria)]),created_at=now()-timedelta(days=i)); s.add(a); s.flush(); s.add_all([Answer(assessment_id=a.id,criterion_id=c.id,value=v,weight=c.weight) for v,c in zip(vals,criteria)])
        for i in range(40):
            s.add(Feedback(club_id=clubs[i%2].id,rating=[5,4,5,3,5,4,2][i%7],recommendation=[10,9,8,6,9,7,4][i%7],comment=['Отличная работа команды','Спасибо за обслуживание','Хотелось бы меньше ожидания'][i%3],created_at=now()-timedelta(days=i%14)))
        s.commit()
if __name__=='__main__': seed()
