import sqlite3

__author__ = "Pierre Monnin"


class BaseImporter:
    def __init__(self, database_path):
        self.db_connection = sqlite3.connect(database_path)
        self.db_connection.execute('PRAGMA foreign_keys = 1')

    def close(self):
        self.db_connection.close()
