import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class AutomatedAnnotationsImporter(BaseImporter):
    def import_data(self, automated_annotations_path):
        print("Importing Automated Annotations")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS automated_annotations')
            cursor.execute('DROP TABLE IF EXISTS automated_annotations_genes')

            cursor.execute('CREATE TABLE automated_annotations ('
                           'annotation_id INTEGER PRIMARY KEY,'
                           'chemical_pharmgkb_id VARCHAR (50),'
                           'chemical_name VARCHAR (50),'
                           'chemical_in_text VARCHAR (100),'
                           'variation_id VARCHAR (50),'
                           'variation_name VARCHAR (50),'
                           'variation_type VARCHAR (50),'
                           'variation_in_text VARCHAR (100),'
                           'gene_symbols TEXT,' # Gene symbols are not split as they are not in the same order as gene IDs
                           'gene_in_text VARCHAR (100),'
                           'literature_id VARCHAR (50),'
                           'pmid VARCHAR(50),'
                           'literature_title VARCHAR (500),'
                           'publication_year INTEGER,'
                           'journal VARCHAR (100),'
                           'sentence VARCHAR (1000),'
                           'source VARCHAR (50)'
                           # No foreign keys on chemical ids and variation ids since they are noisy
                           ')')

            cursor.execute('CREATE TABLE automated_annotations_genes ('
                           'annotation_id INTEGER,'
                           'gene_pharmgkb_id VARCHAR (50),'
                           'PRIMARY KEY (annotation_id, gene_pharmgkb_id),'
                           'FOREIGN KEY (annotation_id) REFERENCES automated_annotations (annotation_id) ON DELETE CASCADE'
                           # No foreign keys on gene ids since they are noisy
                           ')')

            tsvin = TSVParser(automated_annotations_path,
                              [
                                  {
                                      'index': 7,
                                      'separator': ',',
                                      'pattern': ''
                                  },
                              ])

            row_count = 0
            error_count = 0
            for row in tsvin:
                if row_count != 0:
                    # Automated annotations writing
                    cursor.execute('INSERT INTO automated_annotations VALUES '
                                   '(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                   (row_count, row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[8], row[9],
                                    row[10], row[11], row[12], row[13], row[14], row[15], row[16]))

                    for gene_id in row[7]:
                        if gene_id != '' and gene_id != 'null':
                            try:
                                cursor.execute(
                                    'INSERT INTO automated_annotations_genes VALUES (?, ?)',
                                    (
                                        row_count,
                                        str(gene_id)
                                    )
                                )

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into automated_annotations_genes "
                                              "(" + str(e) + "). Faulty statement wasn't performed. (" + str(row_count)
                                              + " / " + gene_id + ")")
                                error_count += 1

                row_count += 1

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Automated Annotations import. "
                                         "See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing automated annotations: " + str(e))
            print("A critical error occurred during Automated Annotations import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()
