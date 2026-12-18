import os
import tempfile
from pathlib import Path

# Окружение задается до импорта приложения: engine создается при импорте app.db.
TMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ['DATABASE_URL'] = f"sqlite:///{(Path(TMP.name) / 'test.db').as_posix()}"
os.environ['JWT_SECRET'] = 'test-secret-for-automated-tests-only-0001'
os.environ['DEMO_PASSWORD'] = 'test-password-123'

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app
from app.metrics import competence, service_metrics
from app.seed import seed


@pytest.fixture(scope='session')
def client():
    Base.metadata.create_all(engine)
    seed()
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(engine)
    engine.dispose()


def auth(client, username='admin'):
    r = client.post('/api/login', json={'username': username, 'password': os.environ['DEMO_PASSWORD']})
    assert r.status_code == 200
    return {'Authorization': f"Bearer {r.json()['access_token']}"}


def test_competence():
    assert competence([(5, 3), (4, 2), (3, 3), (4, 2)]) == 80
    assert competence([(5, 1)]) == 100
    with pytest.raises(ValueError):
        competence([])
    with pytest.raises(ValueError):
        competence([(6, 1)])


def test_metrics():
    assert service_metrics([(5, 10), (4, 8), (2, 2)]) == {'csat': 66.67, 'nps': 0.0, 'average': 3.67, 'count': 3}
    assert service_metrics([])['nps'] is None


def test_login(client):
    assert client.post('/api/login', json={'username': 'admin', 'password': 'wrong'}).status_code == 401
    assert client.get('/api/dashboard').status_code == 401
    assert client.get('/api/me', headers=auth(client)).json()['role'] == 'admin'


def test_scoping(client):
    h = auth(client, 'manager')
    assert len(client.get('/api/clubs', headers=h).json()) == 1
    assert client.get('/api/dashboard?club_id=2', headers=h).status_code == 403
    assert client.post('/api/employees', headers=h,
                       json={'club_id': 2, 'name': 'Test employee', 'position': 'Trainer'}).status_code == 403
    assert client.post('/api/assessments', headers=h,
                       json={'employee_id': 2, 'answers': {}}).status_code == 403


def test_viewer(client):
    h = auth(client, 'viewer')
    assert client.get('/api/dashboard', headers=h).status_code == 200
    assert client.post('/api/employees', headers=h,
                       json={'club_id': 1, 'name': 'Test employee', 'position': 'Trainer'}).status_code == 403


def test_assess(client):
    h = auth(client)
    e = client.post('/api/employees', headers=h,
                    json={'club_id': 1, 'name': 'Test employee', 'position': 'Trainer'}).json()
    criteria = client.get('/api/criteria', headers=h).json()
    answers = {str(c['id']): 5 for c in criteria}
    assert client.post('/api/assessments', headers=h,
                       json={'employee_id': e['id'], 'answers': {}}).status_code == 422
    r = client.post('/api/assessments', headers=h, json={'employee_id': e['id'], 'answers': answers})
    assert r.status_code == 201 and r.json()['score'] == 100
    r = client.get('/api/dashboard', headers=h).json()
    assert r['ranking'][0]['id'] == e['id'] and r['ranking'][0]['rank'] == 1
    assert client.get('/api/export', headers=h).text.startswith('\ufeff')


def test_feedback(client):
    h = auth(client)
    before = client.get('/api/dashboard', headers=h).json()['metrics']['count']
    assert client.post('/api/public/clubs/center/feedback',
                       json={'rating': 6, 'recommendation': 5}).status_code == 422
    assert client.post('/api/public/clubs/nope/feedback',
                       json={'rating': 4, 'recommendation': 7}).status_code == 404
    assert client.post('/api/public/clubs/center/feedback',
                       json={'rating': 5, 'recommendation': 10, 'comment': 'Test'}).status_code == 201
    assert client.get('/api/dashboard', headers=h).json()['metrics']['count'] == before + 1


def test_period(client):
    h = auth(client)
    assert client.get('/api/dashboard?start=2026-01-02&end=2026-01-01', headers=h).status_code == 422
    r = client.get('/api/dashboard?start=2099-01-01', headers=h).json()
    assert r['metrics']['count'] == 0 and r['metrics']['nps'] is None
