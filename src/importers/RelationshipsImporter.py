import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class RelationshipsImporter(BaseImporter):
    def import_data(self, relationships_path):
        print("Importing Relationships")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS relationships')
            cursor.execute('DROP TABLE IF EXISTS relationships_evidences')
            cursor.execute('DROP TABLE IF EXISTS relationships_pmids')

            cursor.execute('CREATE TABLE relationships ('
                           'id INTEGER PRIMARY KEY, '
                           'entity1_id VARCHAR(50),'
                           'entity1_name VARCHAR(100),'
                           'entity1_type VARCHAR(50),'
                           'entity2_id VARCHAR(50),'
                           'entity2_name VARCHAR(100),'
                           'entity2_type VARCHAR(50),'
                           'association VARCHAR(50),'
                           'PK BOOLEAN DEFAULT FALSE,'
                           'PD BOOLEAN DEFAULT FALSE,'
                           'CONSTRAINT association CHECK (association IN ("associated", "not associated", '
                           '"ambiguous"))'
                           ')')

            cursor.execute('CREATE TABLE relationships_evidences ('
                           'id INTEGER,'
                           'evidence VARCHAR(50) NOT NULL CHECK (evidence <> ""),'
                           'PRIMARY KEY (id, evidence),'
                           'FOREIGN KEY (id) REFERENCES relationships (id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE relationships_pmids ('
                           'id INTEGER,'
                           'pmid INTEGER NOT NULL CHECK (pmid <> ""),'
                           'PRIMARY KEY (id, pmid),'
                           'FOREIGN KEY (id) REFERENCES relationships (id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(relationships_path,
                              [
                                  {
                                      'index': 6,
                                      'separator': ',',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 10,
                                      'separator': ';',
                                      'pattern': ''
                                  }
                              ])

            row_counter = 0
            error_count = 0
            for row in tsvin:
                if row_counter != 0:
                    try:
                        cursor.execute('INSERT INTO relationships VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                       (row_counter, row[0], row[1], row[2], row[3], row[4], row[5], row[7],
                                        row[8] == "PK", row[9] == "PD"))

                        for evidence in row[6]:
                            if evidence != '':
                                try:
                                    cursor.execute('INSERT INTO relationships_evidences VALUES (?, ?)',
                                                   (row_counter, evidence))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into relationships_evidences "
                                                  "(" + str(e) + "). Faulty statement wasn't performed. (Bad evidence " +
                                                  row[0] + " / " + row[3] + " / " + evidence + ")")
                                    error_count += 1

                        for pmid in row[10]:
                            if pmid != '':
                                try:
                                    cursor.execute('INSERT INTO relationships_pmids VALUES (?, ?)',
                                                   (row_counter, pmid))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into relationships_pmids (" +
                                                  str(e) + "). Faulty statement wasn't performed. (Bad PMID " + row[0] +
                                                  " / " + row[3] + " / " + pmid + ")")
                                    error_count += 1

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into relationships (" + str(e) +
                                      "). Faulty statement wasn't performed. (" + row[0] + " / " + row[3] + ")")
                        error_count += 1

                row_counter += 1

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Relationships import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing relationships: " + str(e))
            print("A critical error occurred during Relationships import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()
