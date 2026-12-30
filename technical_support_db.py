import sqlite3

class SupportDB:
    def __init__(self, db_name):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.cursor.execute('PRAGMA foreign_keys = ON')
        self.cursor.execute('''
             CREATE TABLE IF NOT EXISTS engineers (
             id INTEGER PRIMARY KEY AUTOINCREMENT,
             name TEXT,
             specialization TEXT
             )
        '''
        )
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem TEXT,
            priority TEXT,
            status TEXT,
            engineer_id INTEGER,
            FOREIGN KEY (engineer_id) REFERENCES engineers(id)
            )
        '''     
        )
        self.conn.commit()

    def add_engineer(self, name, specialization):
        self.cursor.execute(
            'INSERT INTO engineers (name, specialization) VALUES (?, ?)',
            (name, specialization)
        )
        self.conn.commit()

    def add_request(self, problem, priority, status, engineer_id):
        self.cursor.execute(
            'INSERT INTO requests (problem, priority, status, engineer_id) VALUES (?, ?, ?, ?)',
            (problem, priority, status, engineer_id)
        )
        self.conn.commit()

    def get_all_engineers(self):
        self.cursor.execute('SELECT * FROM engineers')
        return self.cursor.fetchall()

    def get_all_requests(self):
        self.cursor.execute('SELECT * FROM requests')
        return self.cursor.fetchall()

    def get_requests_by_engineer(self, engineer_id):
        self.cursor.execute(
            'SELECT * FROM requests WHERE engineer_id = ?',
            (engineer_id,)
        )
        return self.cursor.fetchall()

    def get_requests_with_engineer(self):
        self.cursor.execute('''
        SELECT requests.id, requests.problem, requests.priority, requests.status, engineers.id, engineers.name
        FROM requests
        JOIN engineers ON requests.engineer_id = engineers.id
        '''
        )
        return self.cursor.fetchall()

    def get_engineers_request_count(self):
        self.cursor.execute('''
            SELECT engineers.id, engineers.name, COUNT(requests.id)
            FROM engineers
            LEFT JOIN requests ON engineers.id = requests.engineer_id
            GROUP BY engineers.id
        '''
        )
        return self.cursor.fetchall()

    def change_status_request(self, request_id, new_status):
        self.cursor.execute(
            'UPDATE requests SET status = ? WHERE id = ?',
            (new_status, request_id)
        )
        self.conn.commit()
        return self.cursor.rowcount > 0

    def delete_engineer(self, engineer_id):
        self.cursor.execute(
            'DELETE FROM engineers WHERE id = ?',
            (engineer_id,)
        )
        self.conn.commit()
        return self.cursor.rowcount > 0

    def delete_request(self, request_id):
        self.cursor.execute(
            'DELETE FROM requests WHERE id = ?',
            (request_id,)
        )
        self.conn.commit()
        return self.cursor.rowcount > 0

    def close(self):
        self.conn.close()