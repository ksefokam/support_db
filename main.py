import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from technical_support_db import SupportDB

app = FastAPI()


@app.get('/')
def read_root():
    return {'message': 'Сервер работает'}


class EngineerCreate(BaseModel):
    name: str
    specialization: str


@app.get('/engineers/request-count')
def get_engineers_request_count():
    db = SupportDB('support.db')
    try:
        engineers = db.get_engineers_request_count()
        result = []
        for engineer in engineers:
            result.append({
                'engineer_id': engineer[0],
                'name': engineer[1],
                'requests_count': engineer[2]
            })
    finally:
        db.close()
    return {'engineers_request_count': result}


@app.get('/engineers/{engineer_id}/requests')
def get_requests_by_engineer(engineer_id: int):
    db = SupportDB('support.db')
    try:
        requests = db.get_requests_by_engineer(engineer_id)
        result = []
        for request in requests:
            result.append({
                'request_id': request[0],
                'problem': request[1],
                'priority': request[2],
                'status': request[3],
                'engineer_id': request[4]
            })
    finally:
        db.close()
    return {'requests_by_engineer': result}


@app.get('/engineers')
def get_engineers():
    db = SupportDB('support.db')
    try:
        engineers = db.get_all_engineers()
        result = []
        for engineer in engineers:
            result.append({
                'engineer_id': engineer[0],
                'name': engineer[1],
                'specialization': engineer[2]
            })
    finally:
        db.close()
    return {'engineers': result}


@app.post('/engineers')
def create_engineer(engineer: EngineerCreate):
    db = SupportDB('support.db')
    try:
        db.add_engineer(engineer.name, engineer.specialization)
    finally:
        db.close()
    return {'message': f'Инженер {engineer.name} добавлен'}


@app.delete('/engineers/{engineer_id}')
def delete_engineer(engineer_id: int):
    db = SupportDB('support.db')
    try:
        found = db.delete_engineer(engineer_id)
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail='Нельзя удалить инженера, у которого есть заявки'
        )
    finally:
        db.close()
    if not found:
        raise HTTPException(
            status_code=404,
            detail='Инженер не найден'
        )
    return {'message': f'Инженер с id={engineer_id} удален'}


class RequestCreate(BaseModel):
    problem: str
    priority: str
    status: str
    engineer_id: int


class RequestStatusUpdate(BaseModel):
    status: str


@app.get('/requests/with-engineer')
def get_requests_with_engineer():
    db = SupportDB('support.db')
    try:
        requests = db.get_requests_with_engineer()
        result = []
        for request in requests:
            result.append({
                'request_id': request[0],
                'problem': request[1],
                'priority': request[2],
                'status': request[3],
                'engineer_id': request[4],
                'engineer_name': request[5]
            })
    finally:
        db.close()
    return {'requests_with_engineer': result}


@app.get('/requests')
def get_requests():
    db = SupportDB('support.db')
    try:
        requests = db.get_all_requests()
        result = []
        for request in requests:
            result.append({
                'request_id': request[0],
                'problem': request[1],
                'priority': request[2],
                'status': request[3],
                'engineer_id': request[4]
            })
    finally:
        db.close()
    return {'requests': result}


@app.post('/requests')
def create_request(request: RequestCreate):
    db = SupportDB('support.db')
    try:
        db.add_request(request.problem, request.priority, request.status, request.engineer_id)
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail='Не существует инженера с выбранным id'
        )
    finally:
        db.close()
    return {'message': f'Заявка {request.problem} создана'}


@app.patch('/requests/{request_id}')
def update_request_status(request_id: int, data: RequestStatusUpdate):
    db = SupportDB('support.db')
    try:
        found = db.change_status_request(request_id, data.status)
    finally:
        db.close()
    if not found:
        raise HTTPException(
            status_code=404,
            detail='Заявка не найдена'
        )
    return {'message': 'Статус успешно изменен'}


@app.delete('/requests/{request_id}')
def delete_request(request_id: int):
    db = SupportDB('support.db')
    try:
        found = db.delete_request(request_id)
    finally:
        db.close()
    if not found:
        raise HTTPException(
            status_code=404,
            detail='Заявка не найдена'
        )
    return {'message': 'Заявка удалена'}
