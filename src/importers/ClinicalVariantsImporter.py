import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class ClinicalVariantsImporter(BaseImporter):
    def import_data(self, clinical_variants_path):
        print("Importing Clinical Variants")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS clinical_variants')
            cursor.execute('DROP TABLE IF EXISTS clinical_variants_variants')
            cursor.execute('DROP TABLE IF EXISTS clinical_variants_genes')
            cursor.execute('DROP TABLE IF EXISTS clinical_variants_types')
            cursor.execute('DROP TABLE IF EXISTS clinical_variants_chemicals')
            cursor.execute('DROP TABLE IF EXISTS clinical_variants_phenotypes')

            cursor.execute('CREATE TABLE clinical_variants ('
                           'clinical_variant_id INTEGER PRIMARY KEY,'
                           'level_of_evidence VARCHAR (2)'
                           ')')

            cursor.execute('CREATE TABLE clinical_variants_variants ('
                           'clinical_variant_id INTEGER,'
                           'variant VARCHAR (50),'
                           'PRIMARY KEY (clinical_variant_id, variant),'
                           'FOREIGN KEY (clinical_variant_id) REFERENCES clinical_variants (clinical_variant_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE clinical_variants_genes ('
                           'clinical_variant_id INTEGER,'
                           'gene VARCHAR (50),'
                           'PRIMARY KEY (clinical_variant_id, gene),'
                           'FOREIGN KEY (clinical_variant_id) REFERENCES clinical_variants (clinical_variant_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE clinical_variants_types ('
                           'clinical_variant_id INTEGER,'
                           'type VARCHAR (50),'
                           'PRIMARY KEY (clinical_variant_id, type),'
                           'FOREIGN KEY (clinical_variant_id) REFERENCES clinical_variants (clinical_variant_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE clinical_variants_chemicals ('
                           'clinical_variant_id INTEGER,'
                           'chemical VARCHAR (50),'
                           'PRIMARY KEY (clinical_variant_id, chemical),'
                           'FOREIGN KEY (clinical_variant_id) REFERENCES clinical_variants (clinical_variant_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE clinical_variants_phenotypes ('
                           'clinical_variant_id INTEGER,'
                           'phenotype VARCHAR (50),'
                           'PRIMARY KEY (clinical_variant_id, phenotype),'
                           'FOREIGN KEY (clinical_variant_id) REFERENCES clinical_variants (clinical_variant_id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(clinical_variants_path,
                              [
                                  {
                                      'index': 0,
                                      'separator': ', ',
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 1,
                                      'separator': ',',
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 2,
                                      'separator': ',',
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 4,
                                      'separator': ',',
                                      'pattern': 'No blank char',
                                      'known_values': self.get_names('chemicals', 'drugs')
                                  },
                                  {
                                      'index': 5,
                                      'separator': ',',
                                      'pattern': 'No blank char',
                                      'known_values': self.get_names('phenotypes')
                                  }
                              ])

            row_count = 0
            error_count = 0
            for row in tsvin:
                if row_count != 0:
                    # Clinical Variants writing
                    cursor.execute('INSERT INTO clinical_variants VALUES (?, ?)', (row_count, row[3]))

                    # Clinical Variants variants writing
                    for variant in row[0]:
                        if variant != '' and variant != 'null':
                            try:
                                cursor.execute('INSERT INTO clinical_variants_variants VALUES (?, ?)', (row_count,
                                               str(variant)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into clinical_variants_variants "
                                              + "(" + str(e) + "). Faulty statement wasn't performed. ("
                                              + str(row_count) + " / " + str(variant) + ")")
                                error_count += 1

                    # Clinical Variants genes writing
                    for gene in row[1]:
                        if gene != '' and gene != 'null':
                            try:
                                cursor.execute('INSERT INTO clinical_variants_genes VALUES (?, ?)', (row_count,
                                               str(gene)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into clinical_variants_genes "
                                              + "(" + str(e) + "). Faulty statement wasn't performed. ("
                                              + str(row_count) + " / " + str(gene) + ")")
                                error_count += 1

                    # Clinical Variants types writing
                    for cv_type in row[2]:
                        if cv_type != '' and cv_type != 'null':
                            try:
                                cursor.execute('INSERT INTO clinical_variants_types VALUES (?, ?)', (row_count,
                                               str(cv_type)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into clinical_variants_types "
                                              + "(" + str(e) + "). Faulty statement wasn't performed. ("
                                              + str(row_count) + " / " + str(cv_type) + ")")
                                error_count += 1

                    # Clinical Variants chemicals writing
                    for chemical in row[4]:
                        if chemical != '' and chemical != 'null':
                            try:
                                cursor.execute('INSERT INTO clinical_variants_chemicals VALUES (?, ?)', (row_count,
                                               str(chemical)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into clinical_variants_chemicals "
                                              + "(" + str(e) + "). Faulty statement wasn't performed. ("
                                              + str(row_count) + " / " + str(chemical) + ")")
                                error_count += 1

                    # Clinical Variants phenotypes writing
                    for phenotype in row[5]:
                        if phenotype != '' and phenotype != 'null':
                            try:
                                cursor.execute('INSERT INTO clinical_variants_phenotypes VALUES (?, ?)', (row_count,
                                               str(phenotype)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into "
                                              + "clinical_variants_phenotypes (" + str(e) +
                                              "). Faulty statement wasn't performed. (" + str(row_count) + " / "
                                              + str(phenotype) + ")")
                                error_count += 1

                row_count += 1

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Clinical Variants import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing clinical variants: " + str(e))
            print("A critical error occurred during Clinical Variants import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()
