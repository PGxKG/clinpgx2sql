import logging

from importers.BaseImporter import *
from parsers.TSVParser import *
from parsers.SourceIDNameReferenceParser import *

__author__ = "Pierre Monnin"


class PhenotypesImporter(BaseImporter):
    def import_data(self, phenotypes_path):
        print("Importing Phenotypes")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS phenotypes')
            cursor.execute('DROP TABLE IF EXISTS phenotypes_alternate_names')
            cursor.execute('DROP TABLE IF EXISTS phenotypes_cross_references')
            cursor.execute('DROP TABLE IF EXISTS phenotypes_external_vocabularies')

            cursor.execute('CREATE TABLE phenotypes ('
                           'pharmgkb_id VARCHAR (50) PRIMARY KEY,'
                           'name VARCHAR (50)'
                           ')')

            cursor.execute('CREATE TABLE phenotypes_alternate_names ('
                           'pharmgkb_id VARCHAR (50),'
                           'name VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, name),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES phenotypes (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE phenotypes_cross_references ('
                           'pharmgkb_id VARCHAR (50),'
                           'cross_reference_source VARCHAR (50) NOT NULL CHECK (cross_reference_source <> ""),'
                           'cross_reference_id VARCHAR (50) NOT NULL CHECK (cross_reference_id <> ""),'
                           'PRIMARY KEY (pharmgkb_id, cross_reference_source, cross_reference_id),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES phenotypes (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE phenotypes_external_vocabularies ('
                           'pharmgkb_id VARCHAR (50),'
                           'vocabulary_source VARCHAR (50) NOT NULL CHECK (vocabulary_source <> ""),'
                           'vocabulary_id VARCHAR (50) NOT NULL CHECK (vocabulary_id <> ""),'
                           'vocabulary_name VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, vocabulary_source, vocabulary_id),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES phenotypes (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(phenotypes_path,
                              [
                                  {
                                      'index': 2,
                                      'separator': ', ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 3,
                                      'separator': ', ',
                                      'pattern': 'Source:ID'
                                  },
                                  {
                                      'index': 4,
                                      'separator': ', ',
                                      'pattern': 'Source:ID(name)'
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    # Phenotype writing
                    cursor.execute('INSERT INTO phenotypes VALUES (?, ?)', (row[0], str(row[1])))

                    # Alternate names writing
                    for alternate_name in row[2]:
                        if alternate_name != '':
                            try:
                                cursor.execute('INSERT INTO phenotypes_alternate_names (pharmgkb_id, name) VALUES '
                                               '(?, ?)', (row[0], str(alternate_name)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into phenotypes_alternate_names ("
                                              + str(e) + "). Faulty statement wasn't performed. (" + row[0] + " / " +
                                              alternate_name + ")")
                                error_count += 1

                    # Cross-references writing
                    for cross_reference in row[3]:
                        if cross_reference != '' and cross_reference != 'null':
                            parsed_cr = SourceIDReferenceParser.parse_reference(cross_reference)

                            try:
                                cursor.execute('INSERT INTO phenotypes_cross_references (pharmgkb_id, '
                                               'cross_reference_source, cross_reference_id) '
                                               'VALUES (?, ?, ?)', (row[0], parsed_cr['external source'],
                                                                       parsed_cr['id']))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into phenotypes_cross_references "
                                              "(" + str(e) + "). Faulty statement wasn't performed. (Bad "
                                              "cross-reference: " + row[0] + " / " + cross_reference + ")")
                                error_count += 1

                    # External vocabularies writing
                    for external_vocabulary_ref in row[4]:
                        if external_vocabulary_ref != '' and external_vocabulary_ref != 'null':
                            parsed_ev = SourceIDNameReferenceParser.parse_reference(external_vocabulary_ref)

                            try:
                                cursor.execute('INSERT INTO phenotypes_external_vocabularies VALUES (?, ?, ?, ?)',
                                               (row[0], parsed_ev['external source'], parsed_ev['id'],
                                                parsed_ev['name']))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into " +
                                              "phenotypes_external_vocabularies (" + str(e) + "). Faulty statement "
                                              "wasn't performed. (Bad external reference: " + row[0] + " / " +
                                              external_vocabulary_ref + ")")
                                error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Phenotypes import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing phenotypes: " + str(e))
            print("A critical error occurred during Phenotypes import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()
