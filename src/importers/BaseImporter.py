import sqlite3

__author__ = "Pierre Monnin"


class BaseImporter:
    def __init__(self, database_path):
        self.db_connection = sqlite3.connect(database_path)
        self.db_connection.execute('PRAGMA foreign_keys = 1')

    def get_names(self, *tables):
        """
        Returns the names stored in the given tables. They are used to recognize names that contain a separator
        :param tables: names of already imported tables that have a "name" column
        :return: the set of all names in these tables
        """
        names = set()
        for table in tables:
            names.update(row[0] for row in self.db_connection.execute('SELECT name FROM ' + table) if row[0])
        return names

    def close(self):
        self.db_connection.close()
