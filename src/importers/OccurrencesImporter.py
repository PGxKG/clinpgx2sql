import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class OccurrencesImporter(BaseImporter):
    def import_data(self, occurrences_path):
        print("Importing Occurrences")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS occurrences')

            cursor.execute('CREATE TABLE occurrences ('
                           'occurrence_id INTEGER PRIMARY KEY,'
                           'source_type VARCHAR (50),'
                           'source_id VARCHAR (100),'
                           'source_name VARCHAR (200),'
                           'object_type VARCHAR (50),'
                           'object_id VARCHAR (50),'
                           'object_name VARCHAR (50)'
                           ')')

            tsvin = TSVParser(occurrences_path,[])

            row_number = 0
            error_count = 0
            for row in tsvin:
                if row_number != 0:
                    # Occurrences writing
                    cursor.execute('INSERT INTO occurrences VALUES (?, ?, ?, ?, ?, ?, ?)',
                                   (row_number, row[0], row[1], row[2], row[3], row[4], row[5]))

                row_number += 1

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Occurrences import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing occurrences: " + str(e))
            print("A critical error occurred during Occurrences import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()
