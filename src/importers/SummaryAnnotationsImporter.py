import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class SummaryAnnotationsImporter(BaseImporter):
    def import_data(self, clin_ann_path, clin_ann_alleles, clin_ann_evidence, clin_ann_history):
        self.__import_summary_ann(clin_ann_path)
        self.__import_summary_ann_alleles(clin_ann_alleles)
        self.__import_summary_ann_evidence(clin_ann_evidence)
        self.__import_summary_ann_history(clin_ann_history)

    def __import_summary_ann(self, clin_ann_path):
        print("Importing Summary Annotations")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS summary_annotations')
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_variants_haplotypes')
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_genes')
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_pheno_categories')
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_drugs')
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_phenotypes')

            cursor.execute('CREATE TABLE summary_annotations ('
                           'summary_annotation_id INTEGER,'
                           'evidence_level VARCHAR(2) CHECK (evidence_level IN (\'3\', '
                           '\'4\', \'1A\', \'1B\', \'2A\', \'2B\')),'
                           'level_override TEXT,'
                           'level_modifiers TEXT,'
                           'score REAL,'
                           'pmid_count INTEGER,'
                           'evidence_count INTEGER,'
                           'latest_history_date DATE,'
                           'url TEXT,'
                           'specialty_population TEXT,'
                           'PRIMARY KEY (summary_annotation_id)'
                           ')')

            cursor.execute('CREATE TABLE summary_annotations_variants_haplotypes ('
                           'summary_annotation_id INTEGER,'
                           'variant_haplotype TEXT,'
                           'PRIMARY KEY (summary_annotation_id, variant_haplotype),'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id) '
                           'ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE summary_annotations_genes ('
                           'summary_annotation_id INTEGER,'
                           'gene TEXT,'
                           'PRIMARY KEY (summary_annotation_id, gene),'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id)'
                           ' ON DELETE CASCADE)')

            cursor.execute('CREATE TABLE summary_annotations_pheno_categories ('
                           'summary_annotation_id INTEGER,'
                           'phenotype_category TEXT,'
                           'PRIMARY KEY (summary_annotation_id, phenotype_category),'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id) '
                           'ON DELETE CASCADE,'
                           'CONSTRAINT phenotype_category CHECK (phenotype_category IN ("Efficacy", "Toxicity", '
                           '"Metabolism/PK", "PD", "Other", "Dosage"))'
                           ')')

            cursor.execute('CREATE TABLE summary_annotations_drugs ('
                           'summary_annotation_id INTEGER,'
                           'drug TEXT,'
                           'PRIMARY KEY (summary_annotation_id, drug),'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id) '
                           'ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE summary_annotations_phenotypes ('
                           'summary_annotation_id INTEGER,'
                           'phenotype TEXT,'
                           'PRIMARY KEY (summary_annotation_id, phenotype),'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id) '
                           'ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(clin_ann_path, [
                {
                    'index': 1,
                    'separator': ', ',
                    'quote_mandatory': False,
                    'pattern': 'No blank char'
                },
                {
                    'index': 2,
                    'separator': ';',
                    'quote_mandatory': False,
                    'pattern': 'No blank char'
                },
                {
                    'index': 7,
                    'separator': ';',
                    'quote_mandatory': False,
                    'pattern': 'No blank char'
                },
                {
                    'index': 10,
                    'separator': ';',
                    'quote_mandatory': False,
                    'pattern': 'No blank char'
                },
                {
                    'index': 11,
                    'separator': ';',
                    'quote_mandatory': False,
                    'pattern': 'No blank char'
                },
            ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    try:
                        # Summary annotations writing
                        cursor.execute('INSERT INTO summary_annotations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                       (
                                           row[0],
                                           row[3],
                                           row[4],
                                           row[5],
                                           row[6],
                                           row[8],
                                           row[9],
                                           row[12],
                                           row[13],
                                           row[14]
                                       ))

                        # Summary annotations associated variants / haplotypes writing
                        for variant_haplotype in row[1]:
                            if variant_haplotype != '':
                                try:
                                    cursor.execute('INSERT INTO summary_annotations_variants_haplotypes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       variant_haplotype
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "summary_annotations_variants_haplotypes (" + str(e) + "). "
                                                  "Faulty statement wasn't performed. "
                                                  "(" + str(row[0]) + " / " + variant_haplotype + ")")
                                    error_count += 1

                        # Summary annotations associated genes writing
                        for gene in row[2]:
                            if gene != '':
                                try:
                                    cursor.execute('INSERT INTO summary_annotations_genes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       gene
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "summary_annotations_genes (" + str(e) + "). Faulty statement " +
                                                  "wasn't performed. (" + str(row[0]) + " / " + gene + ")")
                                    error_count += 1

                        # Summary annotations associated phenotype categories writing
                        for phenotype_category in row[7]:
                            if phenotype_category != '':
                                try:
                                    cursor.execute('INSERT INTO summary_annotations_pheno_categories VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       phenotype_category
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "summary_annotations_pheno_categories (" + str(e) + "). Faulty "
                                                  "statement wasn't performed. (" + str(row[0]) + " / "
                                                  + phenotype_category + ")")
                                    error_count += 1

                        # Summary annotations associated drugs writing
                        for drug in row[10]:
                            if drug != '':
                                try:
                                    cursor.execute('INSERT INTO summary_annotations_drugs VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       drug
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "summary_annotations_drugs (" + str(e) + "). Faulty statement " +
                                                  "wasn't performed. (" + str(row[0]) + " / " + drug + ")")
                                    error_count += 1

                        # Summary annotations associated phenotypes writing
                        for phenotype in row[11]:
                            if phenotype != '':
                                try:
                                    cursor.execute('INSERT INTO summary_annotations_phenotypes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       phenotype
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "summary_annotations_phenotypes (" + str(e) + "). Faulty statement " +
                                                  "wasn't performed. (" + str(row[0]) + " / " + phenotype + ")")
                                    error_count += 1

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into summary_annotations (" + str(e) +
                                      "). Faulty statement wasn't performed. (" + str(row[0]) + ")")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Summary Annotations import. See logfile for " +
                      "details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing summary annotations: " + str(e))
            print("A critical error occurred during Summary Annotations import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()


    def __import_summary_ann_alleles(self, clin_ann_alleles_path):
        print("Importing Summary Annotations Alleles")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_alleles')

            cursor.execute('CREATE TABLE summary_annotations_alleles ('
                           'summary_annotation_id INTEGER,'
                           'genotype_allele TEXT,'
                           'annotation_text TEXT,'
                           'allele_function TEXT,'
                           'PRIMARY KEY (summary_annotation_id, genotype_allele),'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id) '
                           'ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(clin_ann_alleles_path, [])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    try:
                        # Summary annotations alleles writing
                        cursor.execute('INSERT INTO summary_annotations_alleles VALUES (?, ?, ?, ?)',
                                       (row[0], row[1], row[2], row[3]))

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into summary_annotations_alleles " +
                                      "(" + str(e) + "). " +
                                      "Faulty statement was not performed. (" + str(row[0]) + ")")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Summary Annotations Alleles import. See logfile for " +
                      "details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing summary annotations alleles: " + str(e))
            print("A critical error occurred during Summary Annotations Alleles import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()

    def __import_summary_ann_evidence(self, clin_ann_evidence_path):
        print("Importing Summary Annotations Evidence")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_evidence')

            cursor.execute('CREATE TABLE summary_annotations_evidence ('
                           'summary_annotation_id INTEGER,'
                           'evidence_id INTEGER,'
                           'evidence_type TEXT,'
                           'evidence_url TEXT,'
                           'pmid INTEGER,'
                           'summary TEXT,'
                           'score REAL,'
                           'PRIMARY KEY (summary_annotation_id, evidence_id),'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id) '
                           'ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(clin_ann_evidence_path, [])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    try:
                        # Summary annotations evidence writing
                        cursor.execute('INSERT INTO summary_annotations_evidence VALUES (?, ?, ?, ?, ?, ?, ?)',
                                       (row[0], row[1], row[2], row[3], row[4], row[5], row[6]))

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into summary_annotations_evidence " +
                                      "(" + str(e) + "). " +
                                      "Faulty statement was not performed. (" + str(row[0]) + ")")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Summary Annotations Evidence import. See logfile for " +
                      "details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing summary annotations evidence: " + str(e))
            print("A critical error occurred during Summary Annotations Evidence import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()

    def __import_summary_ann_history(self, clin_ann_history_path):
        print("Importing Summary Annotations History")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS summary_annotations_history')

            cursor.execute('CREATE TABLE summary_annotations_history ('
                           'summary_annotation_id INTEGER,'
                           'date DATE,'
                           'type TEXT,'
                           'comment TEXT,'
                           'FOREIGN KEY (summary_annotation_id) REFERENCES summary_annotations (summary_annotation_id) '
                           'ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(clin_ann_history_path, [])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    # Summary annotations history writing
                    try:
                        cursor.execute('INSERT INTO summary_annotations_history VALUES (?, ?, ?, ?)',
                                       (row[0], row[1], row[2], row[3]))

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into summary_annotations_history " +
                                      "(" + str(e) + "). " +
                                      "Faulty statement was not performed. (" + str(row[0]) + ")")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Summary Annotations History import. See logfile for " +
                      "details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing summary annotations history: " + str(e))
            print("A critical error occurred during Summary Annotations History import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()
