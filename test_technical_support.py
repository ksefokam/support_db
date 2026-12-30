import sqlite3
import pytest
@pytest.fixture
def db():
    database = SupportDB(':memory:')
    yield database
    database.close()

from technical_support_db import SupportDB

def test_add_engineer(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_engineer('Света', 'сборка')
    engineers = db.get_all_engineers()
    assert len(engineers) == 2
    assert engineers[0][1] == 'Миша'
    assert engineers[1][1] == 'Света'
    assert engineers[0][2] == 'доставка'
    assert engineers[1][2] == 'сборка'


def test_add_request(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    with pytest.raises(sqlite3.IntegrityError):
        db.add_request('Задержка', 'не срочный', 'открыто', 999)
    requests = db.get_all_requests()
    assert len(requests) == 1
    assert requests[0][1] == 'Потеря'
    assert requests[0][2] == 'срочный'
    assert requests[0][3] == 'открыто'
    assert requests[0][4] == 1


def test_get_requests_by_engineer(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    db.add_request('Задержка', 'не срочный', 'открыто', 1)
    requests_by_engineer = db.get_requests_by_engineer(1)
    assert len(requests_by_engineer) == 2
    assert requests_by_engineer[0][1] == 'Потеря'
    assert requests_by_engineer[1][1] == 'Задержка'
    assert requests_by_engineer[0][4] == 1


def test_get_requests_with_engineer(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_engineer('Света', 'сборка')
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    db.add_request('Расклеилась', 'не срочный', 'открыто', 2)
    requests_with_engineers = db.get_requests_with_engineer()
    assert len(requests_with_engineers) == 2
    assert requests_with_engineers[0][5] == 'Миша'
    assert requests_with_engineers[1][5] == 'Света'
    assert requests_with_engineers[0][4] == 1
    assert requests_with_engineers[0][0] == 1
    assert requests_with_engineers[1][4] == 2
    assert requests_with_engineers[1][0] == 2


def test_get_engineers_request_count(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_engineer('Света', 'сборка')
    db.add_engineer('Петя', 'заявки')
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    db.add_request('Задержка', 'не срочный', 'открыто', 1)
    db.add_request('Расклеилась', 'не срочный', 'открыто', 2)
    engineers_request_count = db.get_engineers_request_count()
    assert len(engineers_request_count) == 3
    assert engineers_request_count[0][2] == 2
    assert engineers_request_count[1][2] == 1
    assert engineers_request_count[2][2] == 0


def test_change_status_request(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    db.change_status_request(1, 'закрыто')
    change_request = db.get_all_requests()
    assert change_request[0][3] == 'закрыто'
    assert change_request[1][3] == 'открыто'


def test_delete_engineer(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_engineer('Света', 'сборка')
    db.delete_engineer(1)
    engineers = db.get_all_engineers()
    assert len(engineers) == 1
    assert engineers[0][1] == 'Света'
    db.delete_engineer(2)
    engineers = db.get_all_engineers()
    assert len(engineers) == 0


def test_delete_engineer_with_requests(db: SupportDB):
    db.add_engineer('Миша', 'доставка')
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    with pytest.raises(sqlite3.IntegrityError):
        db.delete_engineer(1)
    assert len(db.get_all_engineers()) == 1


def test_delete_request(db):
    db.add_engineer('Миша', 'доставка')
    db.add_request('Потеря', 'срочный', 'открыто', 1)
    db.add_request('Задержка', 'не срочный', 'открыто', 1)
    db.delete_request(1)
    requests = db.get_all_requests()
    assert len(requests) == 1
    assert requests[0][1] == 'Задержка'
