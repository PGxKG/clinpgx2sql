import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class DrugsLabelsImporter(BaseImporter):
    def __import_drug_labels_by_gene(self, drug_labels_by_gene_path):
        print("Importing Drug Labels by gene")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS drug_labels_by_gene')

            cursor.execute('CREATE TABLE drug_labels_by_gene ('
                           'gene_pharmgkb_id VARCHAR (50),'
                           'label_pharmgkb_id VARCHAR (50),'
                           'PRIMARY KEY (gene_pharmgkb_id, label_pharmgkb_id),'
                           'FOREIGN KEY (gene_pharmgkb_id) REFERENCES genes (pharmgkb_id) ON DELETE CASCADE,'
                           'FOREIGN KEY (label_pharmgkb_id) REFERENCES drug_labels (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(drug_labels_by_gene_path,
                              [
                                  {
                                      'index': 2,
                                      'separator': ';',
                                      'pattern': ''
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    # Drug Labels by gene writing
                    for label in row[2]:
                        try:
                            cursor.execute('INSERT INTO drug_labels_by_gene VALUES (?, ?)', (row[0], str(label)))

                        except sqlite3.IntegrityError as e:
                            logging.error("An error occurred while importing data into drug_labels_by_gene "
                                          "(" + str(e) + "). Faulty statement wasn't performed. (" + row[0]
                                          + " / " + str(label) + ")")
                            error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Drug Labels import. "
                                         "See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing drug labels by gene: " + str(e))
            print("A critical error occurred during Drug Labels by Gene import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()

    def __import_drug_labels(self, drug_labels_path):
        print("Importing Drug Labels")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS drug_labels')
            cursor.execute('DROP TABLE IF EXISTS drug_labels_chemicals')
            cursor.execute('DROP TABLE IF EXISTS drug_labels_genes')
            cursor.execute('DROP TABLE IF EXISTS drug_labels_variants_haplotypes')

            cursor.execute('CREATE TABLE drug_labels ('
                           'pharmgkb_id VARCHAR (50) PRIMARY KEY,'
                           'name VARCHAR (500),'
                           'source VARCHAR (100),'
                           'biomarker_flag VARCHAR (100),'
                           'testing_level VARCHAR (50),'
                           'has_prescribing_info BOOLEAN,'
                           'has_dosing_info BOOLEAN,'
                           'has_alternate_drug BOOLEAN,'
                           'has_other_prescribing_guidance BOOLEAN,'
                           'cancer_genome BOOLEAN,'
                           'prescribing BOOLEAN,'
                           'latest_history_date DATE'
                           ')')

            cursor.execute('CREATE TABLE drug_labels_chemicals ('
                           'label_pharmgkb_id VARCHAR (50),'
                           'chemical VARCHAR (50),'
                           'PRIMARY KEY (label_pharmgkb_id, chemical),'
                           'FOREIGN KEY (label_pharmgkb_id) REFERENCES drug_labels (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE drug_labels_genes ('
                           'label_pharmgkb_id VARCHAR (50),'
                           'gene VARCHAR (50),'
                           'PRIMARY KEY (label_pharmgkb_id, gene),'
                           'FOREIGN KEY (label_pharmgkb_id) REFERENCES drug_labels (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE drug_labels_variants_haplotypes ('
                           'label_pharmgkb_id VARCHAR (50),'
                           'variants_haplotype VARCHAR (50),'
                           'PRIMARY KEY (label_pharmgkb_id, variants_haplotype),'
                           'FOREIGN KEY (label_pharmgkb_id) REFERENCES drug_labels (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(drug_labels_path,
                              [
                                  {
                                      'index': 11,
                                      'separator': '; ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 12,
                                      'separator': '; ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 13,
                                      'separator': '; ',
                                      'pattern': ''
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    # Drug Labels writing
                    cursor.execute('INSERT INTO drug_labels VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                   (row[0], row[1], row[2], row[3], row[4], row[5] == 'Prescribing Info',
                                    row[6] == 'Dosing Info', row[7] == 'Alternate Drug',
                                    row[8] == 'Other Prescribing Guidance', row[9] == 'Cancer Genome',
                                    row[10] == 'Prescribing', row[14]))

                    # Drug labels chemicals writing
                    for chemical in row[11]:
                        if chemical != '' and chemical != 'null':
                            try:
                                cursor.execute('INSERT INTO drug_labels_chemicals VALUES (?, ?)',
                                               (row[0], str(chemical)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into drug_labels_chemicals "
                                              "(" + str(e) + "). Faulty statement wasn't performed. (" + row[0]
                                              + " / " + str(chemical) + ")")
                                error_count += 1

                    # Drug labels genes writing
                    for gene in row[12]:
                        if gene != '' and gene != 'null':
                            try:
                                cursor.execute('INSERT INTO drug_labels_genes VALUES (?, ?)', (row[0], str(gene)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into drug_labels_genes "
                                              "(" + str(e) + "). Faulty statement wasn't performed. (" + row[0]
                                              + " / " + str(gene) + ")")
                                error_count += 1

                    # Drug labels variants / haplotypes writing
                    for variant_haplotype in row[13]:
                        if variant_haplotype != '' and variant_haplotype != 'null':
                            try:
                                cursor.execute('INSERT INTO drug_labels_variants_haplotypes VALUES (?, ?)',
                                               (row[0], str(variant_haplotype)))

                            except sqlite3.IntegrityError as e:
                                logging.error(
                                    "An error occurred while importing data into drug_labels_variants_haplotypes "
                                    "(" + str(e) + "). Faulty statement wasn't performed. (" + row[0]
                                    + " / " + str(variant_haplotype) + ")")
                                error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Drug Labels import. "
                                         "See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing drug labels: " + str(e))
            print("A critical error occurred during Drug Labels import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()

    def import_data(self, drug_labels_path, drug_labels_by_gene_path):
        self.__import_drug_labels(drug_labels_path)
        self.__import_drug_labels_by_gene(drug_labels_by_gene_path)
