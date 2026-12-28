import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class VariantsImporter(BaseImporter):
    def import_data(self, variants_path):
        print("Importing Variants")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS variants')
            cursor.execute('DROP TABLE IF EXISTS variants_synonyms')
            cursor.execute('DROP TABLE IF EXISTS variants_genes')

            cursor.execute('CREATE TABLE variants ('
                           'pharmgkb_id VARCHAR(50) PRIMARY KEY,'
                           'variant_name VARCHAR(50) NOT NULL CHECK (variant_name <> ""),'
                           'location VARCHAR(50),'
                           'variant_annotation_count INTEGER,'
                           'clinical_annotation_count INTEGER,'
                           'level_1_2__clinical_annotation_count INTEGER,'
                           'guideline_annotation_count INTEGER,'
                           'label_annotation_count INTEGER'
                           ')')

            cursor.execute('CREATE TABLE variants_synonyms ('
                           'pharmgkb_id VARCHAR(50),'
                           'variant_synonym VARCHAR(50) NOT NULL CHECK (variant_synonym <> ""),'
                           'PRIMARY KEY (pharmgkb_id, variant_synonym),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES variants (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE variants_genes ('
                           'variant_pharmgkb_id VARCHAR(50),'
                           'gene_pharmgkb_id VARCHAR(50) NOT NULL CHECK (gene_pharmgkb_id <> ""),'
                           'PRIMARY KEY (variant_pharmgkb_id, gene_pharmgkb_id),'
                           'FOREIGN KEY (variant_pharmgkb_id) REFERENCES variants (pharmgkb_id) ON DELETE CASCADE,'
                           'FOREIGN KEY (gene_pharmgkb_id) REFERENCES genes (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(variants_path,
                              [
                                  {
                                      'index': 2,
                                      'separator': ',',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 10,
                                      'separator': ', ',
                                      'pattern': ''
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    cursor.execute('INSERT INTO variants VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                                   (row[0], row[1], row[4], row[5], row[6], row[7], row[8], row[9]))

                    for gene_id in row[2]:
                        if gene_id != '' and gene_id != "null":
                            try:
                                cursor.execute('INSERT INTO variants_genes VALUES (?, ?)',
                                               (row[0], gene_id))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into variants_genes (" + str(e) +
                                              "). Faulty statement wasn't performed. (Bad gene id " + row[0] + " / " +
                                              gene_id + ")")
                                error_count += 1

                    for variant_synonym in row[10]:
                        if variant_synonym != '' and variant_synonym != 'null':
                            try:
                                cursor.execute('INSERT INTO variants_synonyms VALUES (?, ?)',
                                               (row[0], variant_synonym))
                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into variant_synonym (" + str(e) +
                                              "). Faulty statement wasn't performed. (Bad variant synonym " + row[0]
                                              + " / " + variant_synonym + ")")
                                error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during variants import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing variants: " + str(e))
            print("A critical error occurred during variants import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()
