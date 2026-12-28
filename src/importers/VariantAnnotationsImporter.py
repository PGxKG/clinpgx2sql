import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class VariantAnnotationsImporter(BaseImporter):
    def import_data(self, study_parameters_path, var_pheno_ann_path, var_drug_ann_path, var_fa_ann_path):
        self.__import_var_pheno_annotations(var_pheno_ann_path)
        self.__import_var_drug_annotations(var_drug_ann_path)
        self.__import_var_fa_annotations(var_fa_ann_path)
        self.__import_study_parameters(study_parameters_path)

    def __import_study_parameters(self, study_parameters_path):
        print("Importing Study Parameters")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS study_parameters')
            cursor.execute('DROP TABLE IF EXISTS study_types')

            cursor.execute('CREATE TABLE study_parameters ('
                           'study_parameters_id INTEGER,'
                           'variant_annotation_id INTEGER,'
                           'study_cases INTEGER,'
                           'study_controls INTEGER,'
                           'characteristics TEXT,'
                           'characteristics_type TEXT,'
                           'frequency_in_cases NUMERIC,'
                           'allele_of_frequency_in_cases TEXT,'
                           'frequency_in_controls NUMERIC,'
                           'allele_of_frequency_in_controls TEXT,'
                           'p_value TEXT,'
                           'ratio_stat_type TEXT,'
                           'ratio_stat NUMERIC,'
                           'confidence_interval_start NUMERIC,'
                           'confidence_interval_stop NUMERIC,'
                           'biogeographical_groups TEXT,'
                           'PRIMARY KEY (study_parameters_id),'
                           'CONSTRAINT characteristics_type CHECK (characteristics_type IN (\'Disease\', \'Drug\', '
                           '\'Age Group\', \'Gender\', \'Study Cohort\', \'Unknown\', \'\')),'
                           'CONSTRAINT ratio_stat_type CHECK (ratio_stat_type IN (\'OR\', \'RR\', \'HR\', '
                           '\'Unknown\', \'\'))'
                           ')')

            cursor.execute('CREATE TABLE study_types ('
                           'study_parameters_id INTEGER,'
                           'study_type TEXT NOT NULL CHECK (study_type <> \'\'),'
                           'PRIMARY KEY (study_parameters_id, study_type),'
                           'FOREIGN KEY (study_parameters_id) REFERENCES study_parameters (study_parameters_id) ON '
                           'DELETE CASCADE,'
                           'CONSTRAINT study_type CHECK (study_type IN (\'cohort\', \'case/control\', \'case series\', '
                           '\'cross-sectional\', \'clinical trial\', \'meta-analysis\', \'GWAS\', \'replication\', '
                           '\'prospective\', \'retrospective\', \'linkage\', \'trios\', \'cross sectional\'))'
                           ')')

            tsvin = TSVParser(study_parameters_path,
                              [
                                  {
                                      'index': 2,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    # Study parameters writing
                    try:
                        cursor.execute('INSERT INTO study_parameters VALUES '
                                       '(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                       (
                                           row[0],
                                           row[1],
                                           row[3],
                                           row[4],
                                           row[5],
                                           row[6],
                                           row[7],
                                           row[8],
                                           row[9],
                                           row[10],
                                           row[11],
                                           row[12],
                                           row[13],
                                           row[14],
                                           row[15],
                                           row[16]
                                       ))

                        # Study types writing
                        for study_type in row[2]:
                            if study_type != '':
                                try:
                                    cursor.execute('INSERT INTO study_types VALUES (?, ?)', (row[0], study_type))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into study_types (" + str(e)+
                                                  "). Faulty statement wasn't performed. (Bad study type " +
                                                  str(row[0]) + " / " + study_type + ")")
                                    error_count += 1

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into study_parameters (" + str(e) +
                                      "). Faulty statement wasn't performed. (" + str(row[0]) + ")")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Study Parameters import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing study parameters: " + str(e))
            print("A critical error occurred during Study Parameters import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()

    def __import_var_pheno_annotations(self, var_pheno_ann_path):
        print("Importing Variant Phenotype Annotations")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS var_pheno_annotations')
            cursor.execute('DROP TABLE IF EXISTS var_pheno_annotations_variants_haplotypes')
            cursor.execute('DROP TABLE IF EXISTS var_pheno_annotations_genes')
            cursor.execute('DROP TABLE IF EXISTS var_pheno_annotations_drugs')
            cursor.execute('DROP TABLE IF EXISTS var_pheno_annotations_pheno_categories')
            cursor.execute('DROP TABLE IF EXISTS var_pheno_annotations_phenotypes')
            cursor.execute('DROP TABLE IF EXISTS var_pheno_annotations_population_phenotypes_diseases')

            cursor.execute('CREATE TABLE var_pheno_annotations ('
                           'annotation_id INTEGER,'
                           'pmid TEXT,'
                           'significance TEXT,'
                           'notes TEXT,'
                           'sentence TEXT,'
                           'alleles TEXT,'
                           'specialty_population TEXT,'
                           'metabolizer_types TEXT,'
                           'is_plural TEXT,'
                           'is_associated TEXT,'
                           'effect_direction TEXT,'
                           'side_effect_efficacy_other TEXT,'
                           'multiple_phenotypes TEXT,'
                           'when_treated_exposed_assayed TEXT,'
                           'multiple_drugs TEXT,'
                           'population_types TEXT,'
                           'multiple_population_phenotypes TEXT,'
                           'comparison_alleles_genotypes TEXT,'
                           'comparison_metabolizer_types TEXT,'
                           'PRIMARY KEY (annotation_id),'
                           'CONSTRAINT significance CHECK (significance IN ("yes", "no", "not stated"))'
                           ')')

            cursor.execute('CREATE TABLE var_pheno_annotations_variants_haplotypes ('
                           'annotation_id INTEGER,'
                           'variant_haplotype TEXT NOT NULL CHECK (variant_haplotype <> ""),'
                           'PRIMARY KEY (annotation_id, variant_haplotype),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_pheno_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_pheno_annotations_genes ('
                           'annotation_id INTEGER,'
                           'gene TEXT,'
                           'PRIMARY KEY (annotation_id, gene),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_pheno_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_pheno_annotations_drugs ('
                           'annotation_id INTEGER,'
                           'drug TEXT,'
                           'PRIMARY KEY (annotation_id, drug),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_pheno_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_pheno_annotations_pheno_categories ('
                           'annotation_id INTEGER,'
                           'phenotype_category TEXT,'
                           'PRIMARY KEY (annotation_id, phenotype_category),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_pheno_annotations (annotation_id) ON DELETE '
                           'CASCADE,'
                           'CONSTRAINT phenotype_category CHECK (phenotype_category IN ("Efficacy", "Toxicity", '
                           '"Metabolism/PK", "Other", "Dosage", "PD"))'
                           ')')

            cursor.execute('CREATE TABLE var_pheno_annotations_phenotypes ('
                           'annotation_id INTEGER,'
                           'phenotype_type TEXT,'
                           'phenotype TEXT,'
                           'PRIMARY KEY (annotation_id, phenotype_type, phenotype),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_pheno_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_pheno_annotations_population_phenotypes_diseases ('
                           'annotation_id INTEGER,'
                           'population_phenotype_type TEXT,'
                           'population_phenotype TEXT,'
                           'PRIMARY KEY (annotation_id, population_phenotype_type, population_phenotype),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_pheno_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            tsvin = TSVParser(var_pheno_ann_path,
                              [
                                  {
                                      'index': 1,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 2,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 3,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 5,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 16,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'Source:ID'
                                  },
                                  {
                                      'index': 21,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'Source:ID'
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    try:
                        # Variant phenotype annotations writing
                        cursor.execute('INSERT INTO var_pheno_annotations VALUES '
                                       '(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                       (
                                           row[0],
                                           row[4],
                                           row[6],
                                           row[7],
                                           row[8],
                                           row[9],
                                           row[10],
                                           row[11],
                                           row[12],
                                           row[13],
                                           row[14],
                                           row[15],
                                           row[17],
                                           row[18],
                                           row[19],
                                           row[20],
                                           row[22],
                                           row[23],
                                           row[24]
                                       ))

                        # Variant phenotype annotations associated variants writing
                        for variant in row[1]:
                            if variant != '':
                                try:
                                    cursor.execute('INSERT INTO var_pheno_annotations_variants_haplotypes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       variant
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_pheno_annotations_variants_haplotypes (" + str(e) +
                                                  "). Faulty statement wasn't performed. (" + str(row[0]) + " / " +
                                                  variant + ")")
                                    error_count += 1

                        # Variant phenotype annotations associated genes writing
                        for gene in row[2]:
                            if gene != '':
                                try:
                                    cursor.execute('INSERT INTO var_pheno_annotations_genes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       gene
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into " +
                                                  "var_pheno_annotations_genes (" + str(e) + "). Faulty statement " +
                                                  "wasn't performed. (Bad gene reference " + str(row[0]) + " / " +
                                                  gene + ")")
                                    error_count += 1

                        # Variant phenotype annotations associated drugs writing
                        for drug in row[3]:
                            if drug != '':
                                try:
                                    cursor.execute('INSERT INTO var_pheno_annotations_drugs VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       drug
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into " +
                                                  "var_pheno_annotations_drugs (" + str(e) + "). Faulty statement " +
                                                  "wasn't performed. (Bad chemical reference " + str(row[0]) + " / " +
                                                  drug + ")")
                                    error_count += 1

                        # Variant phenotype annotations associated phenotype categories writing
                        for phenotype_category in row[5]:
                            if phenotype_category != '':
                                try:
                                    cursor.execute('INSERT INTO var_pheno_annotations_pheno_categories VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       phenotype_category
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_pheno_annotations_pheno_categories (" + str(e) +
                                                  "). Faulty statement wasn't performed. (" + str(row[0]) + " / "
                                                  + phenotype_category + ")")
                                    error_count += 1

                        # Variant phenotype annotations associated phenotypes writing
                        for phenotype in row[16]:
                            if phenotype != '':
                                parsed_phenotype = SourceIDReferenceParser.parse_reference(phenotype)

                                try:
                                    cursor.execute(
                                        'INSERT INTO var_pheno_annotations_phenotypes VALUES (?, ?, ?)',
                                        (
                                            row[0],
                                            parsed_phenotype['external source'],
                                            parsed_phenotype['id']
                                        ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_pheno_annotations_phenotypes (" + str(e) +
                                                  "). Faulty statement wasn't performed. (" + str(row[0]) + " / "
                                                  + phenotype + ")")
                                    error_count += 1

                        # Variant phenotype annotations associated population phenotypes writing
                        for population_phenotype in row[21]:
                            if population_phenotype != '':
                                parsed_population_phenotype = (
                                    SourceIDReferenceParser.parse_reference(population_phenotype))

                                try:
                                    cursor.execute(
                                        'INSERT INTO var_pheno_annotations_population_phenotypes_diseases '
                                        'VALUES (?, ?, ?)',
                                        (
                                            row[0],
                                            parsed_population_phenotype['external source'],
                                            parsed_population_phenotype['id']
                                        )
                                    )

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_pheno_annotations_population_phenotypes_diseases (" + str(e) +
                                                  "). Faulty statement wasn't performed. (" + str(row[0]) + " / "
                                                  + population_phenotype + ")")
                                    error_count += 1

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into var_pheno_annotations (" + str(e) +
                                      "). Faulty statement wasn't performed.")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Variant Phenotype Annotations import. See logfile " +
                      "for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing variant phenotype annotations: " + str(e))
            print("A critical error occurred during Variant Phenotype Annotations import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()

    def __import_var_drug_annotations(self, var_drug_ann_path):
        print("Importing Variant Drug Annotations")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS var_drug_annotations')
            cursor.execute('DROP TABLE IF EXISTS var_drug_annotations_variants_haplotypes')
            cursor.execute('DROP TABLE IF EXISTS var_drug_annotations_genes')
            cursor.execute('DROP TABLE IF EXISTS var_drug_annotations_drugs')
            cursor.execute('DROP TABLE IF EXISTS var_drug_annotations_pheno_categories')
            cursor.execute('DROP TABLE IF EXISTS var_drug_annotations_population_phenotypes_diseases')

            cursor.execute('CREATE TABLE var_drug_annotations ('
                           'annotation_id INTEGER,'
                           'pmid TEXT,'
                           'significance TEXT,'
                           'notes TEXT,'
                           'sentence TEXT,'
                           'alleles TEXT,'
                           'specialty_population TEXT,'
                           'metabolizer_types TEXT,'
                           'is_plural TEXT,'
                           'is_associated TEXT,'
                           'effect_direction TEXT,'
                           'pd_pk_terms TEXT,'
                           'multiple_drugs TEXT,'
                           'population_types TEXT,'
                           'multiple_population_phenotypes TEXT,'
                           'comparison_alleles_genotypes TEXT,'
                           'comparison_metabolizer_types TEXT,'
                           'PRIMARY KEY (annotation_id),'
                           'CONSTRAINT significance CHECK (significance IN ("yes", "no", "not stated"))'
                           ')')

            cursor.execute('CREATE TABLE var_drug_annotations_variants_haplotypes ('
                           'annotation_id INTEGER,'
                           'variant_haplotype TEXT NOT NULL CHECK (variant_haplotype <> ""),'
                           'PRIMARY KEY (annotation_id, variant_haplotype),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_drug_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_drug_annotations_genes ('
                           'annotation_id INTEGER,'
                           'gene TEXT,'
                           'PRIMARY KEY (annotation_id, gene),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_drug_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_drug_annotations_drugs ('
                           'annotation_id INTEGER,'
                           'drug TEXT,'
                           'PRIMARY KEY (annotation_id, drug),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_drug_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_drug_annotations_pheno_categories ('
                           'annotation_id INTEGER,'
                           'phenotype_category TEXT,'
                           'PRIMARY KEY (annotation_id, phenotype_category),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_drug_annotations (annotation_id) ON DELETE '
                           'CASCADE,'
                           'CONSTRAINT phenotype_category CHECK (phenotype_category IN ("Efficacy", "Toxicity", '
                           '"Metabolism/PK", "PD", "Other", "Dosage"))'
                           ')')

            cursor.execute('CREATE TABLE var_drug_annotations_population_phenotypes_diseases ('
                           'annotation_id INTEGER,'
                           'population_phenotype_type TEXT,'
                           'population_phenotype TEXT,'
                           'PRIMARY KEY (annotation_id, population_phenotype_type, population_phenotype),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_drug_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            tsvin = TSVParser(var_drug_ann_path,
                              [
                                  {
                                      'index': 1,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 2,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 3,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 5,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 18,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'Source:ID'
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    try:
                        # Variant drug annotations writing
                        cursor.execute('INSERT INTO var_drug_annotations VALUES '
                                       '(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                       (
                                           row[0],
                                           row[4],
                                           row[6],
                                           str(row[7]),
                                           str(row[8]),
                                           row[9],
                                           row[10],
                                           row[11],
                                           row[12],
                                           row[13],
                                           row[14],
                                           row[15],
                                           row[16],
                                           row[17],
                                           row[19],
                                           row[20],
                                           row[21]
                                       ))

                        # Variant drug annotations associated variants / haplotypes writing
                        for variant in row[1]:
                            if variant != '':
                                try:
                                    cursor.execute('INSERT INTO var_drug_annotations_variants_haplotypes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       variant
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_drug_annotations_variants_haplotypes (" + str(e) + "). Faulty " +
                                                  "statement wasn't performed. (" + str(row[0]) + " / " + variant +
                                                  ")")
                                    error_count += 1

                        # Variant drug annotations associated genes writing
                        for gene in row[2]:
                            if gene != '':
                                try:
                                    cursor.execute('INSERT INTO var_drug_annotations_genes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       gene
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into " +
                                                  "var_drug_annotations_genes (" + str(e) + "). Faulty statement " +
                                                  "wasn't performed. (Bad gene reference " + str(row[0]) + " / " + gene +
                                                  ")")
                                    error_count += 1

                        # Variant drug annotations associated drugs writing
                        for drug in row[3]:
                            if drug != '':
                                try:
                                    cursor.execute('INSERT INTO var_drug_annotations_drugs VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       drug
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into " +
                                                  "var_drug_annotations_drugs (" + str(e) + "). Faulty statement " +
                                                  "wasn't performed. (Bad chemical reference " + str(row[0]) + " / " +
                                                  drug + ")")
                                    error_count += 1

                        # Variant drug annotations associated phenotype categories writing
                        for pheno_category in row[5]:
                            if pheno_category != '':
                                try:
                                    cursor.execute('INSERT INTO var_drug_annotations_pheno_categories VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       pheno_category
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_drug_annotations_pheno_categories (" + str(e) +
                                                  "). Faulty statement wasn't performed. (" + str(row[0]) + " / " +
                                                  pheno_category + ")")
                                    error_count += 1

                        # Variant drug annotations associated population phenotypes writing
                        for population_phenotype in row[18]:
                            if population_phenotype != '':
                                parsed_population_phenotype = (
                                    SourceIDReferenceParser.parse_reference(population_phenotype))

                                try:
                                    cursor.execute(
                                        'INSERT INTO var_drug_annotations_population_phenotypes_diseases '
                                        'VALUES (?, ?, ?)',
                                        (
                                            row[0],
                                            parsed_population_phenotype['external source'],
                                            parsed_population_phenotype['id']
                                        )
                                    )

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_drug_annotations_population_phenotypes_diseases (" + str(e) +
                                                  "). Faulty statement wasn't performed. (" + str(row[0]) + " / "
                                                  + population_phenotype + ")")
                                    error_count += 1


                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into var_drug_annotations (" + str(e) +
                                      "). Faulty statement wasn't performed. (" + str(row[0]) + ")")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Variant Drug Annotations import. See logfile for " +
                      "details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing variant drug annotations: " + str(e))
            print("A critical error occurred during Variant Drug Annotations import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()

    def __import_var_fa_annotations(self, var_fa_ann_path):
        print("Importing Variant FA Annotations")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS var_fa_annotations')
            cursor.execute('DROP TABLE IF EXISTS var_fa_annotations_variants_haplotypes')
            cursor.execute('DROP TABLE IF EXISTS var_fa_annotations_genes')
            cursor.execute('DROP TABLE IF EXISTS var_fa_annotations_drugs')
            cursor.execute('DROP TABLE IF EXISTS var_fa_annotations_pheno_categories')

            cursor.execute('CREATE TABLE var_fa_annotations ('
                           'annotation_id INTEGER,'
                           'pmid TEXT,'
                           'significance TEXT,'
                           'notes TEXT,'
                           'sentence TEXT,'
                           'alleles TEXT,'
                           'specialty_population TEXT,'
                           'assay_type TEXT,'
                           'metabolizer_types TEXT,'
                           'is_plural TEXT,'
                           'is_associated TEXT,'
                           'effect_direction TEXT,'
                           'functional_terms TEXT,'
                           'gene_gene_product TEXT,'
                           'when_treated_exposed_assayed TEXT,'
                           'multiple_drugs TEXT,'
                           'cell_type TEXT,'
                           'comparison_alleles_genotypes TEXT,'
                           'comparison_metabolizer_types TEXT,'
                           'PRIMARY KEY (annotation_id),'
                           'CONSTRAINT significance CHECK (significance IN ("yes", "no", "not stated"))'
                           ')')

            cursor.execute('CREATE TABLE var_fa_annotations_variants_haplotypes ('
                           'annotation_id INTEGER,'
                           'variant_haplotype TEXT NOT NULL CHECK (variant_haplotype <> ""),'
                           'PRIMARY KEY (annotation_id, variant_haplotype),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_fa_annotations (annotation_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_fa_annotations_genes ('
                           'annotation_id INTEGER,'
                           'gene TEXT,'
                           'PRIMARY KEY (annotation_id, gene),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_fa_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_fa_annotations_drugs ('
                           'annotation_id INTEGER,'
                           'drug TEXT,'
                           'PRIMARY KEY (annotation_id, drug),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_fa_annotations (annotation_id) ON DELETE '
                           'CASCADE'
                           ')')

            cursor.execute('CREATE TABLE var_fa_annotations_pheno_categories ('
                           'annotation_id INTEGER,'
                           'phenotype_category TEXT,'
                           'PRIMARY KEY (annotation_id, phenotype_category),'
                           'FOREIGN KEY (annotation_id) REFERENCES var_fa_annotations (annotation_id) ON DELETE '
                           'CASCADE,'
                           'CONSTRAINT phenotype_category CHECK (phenotype_category IN ("Efficacy", "Toxicity", '
                           '"Metabolism/PK", "PD", "Other", "Dosage"))'
                           ')')

            tsvin = TSVParser(var_fa_ann_path,
                              [
                                  {
                                      'index': 1,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 2,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 3,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  },
                                  {
                                      'index': 5,
                                      'separator': ', ',
                                      'quote_mandatory': False,
                                      'pattern': 'No blank char'
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    try:
                        # Variant functional analysis annotations writing
                        cursor.execute('INSERT INTO var_fa_annotations VALUES '
                                       '(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                       (
                                           row[0],
                                           row[4],
                                           row[6],
                                           str(row[7]),
                                           str(row[8]),
                                           row[9],
                                           row[10],
                                           row[11],
                                           row[12],
                                           row[13],
                                           row[14],
                                           row[15],
                                           row[16],
                                           row[17],
                                           row[18],
                                           row[19],
                                           row[20],
                                           row[21],
                                           row[22]
                                       ))

                        # Variant functional analysis annotations associated variants / haplotypes writing
                        for variant in row[1]:
                            if variant != '':
                                try:
                                    cursor.execute('INSERT INTO var_fa_annotations_variants_haplotypes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       variant
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_fa_annotations_variants_haplotypes (" + str(e) + "). Faulty " +
                                                  "statement wasn't performed. (" + str(row[0]) + " / " + variant + ")")
                                    error_count += 1

                        # Variant functional analysis annotations associated genes writing
                        for gene in row[2]:
                            if gene != '':
                                try:
                                    cursor.execute('INSERT INTO var_fa_annotations_genes VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       gene
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into " +
                                                  "var_fa_annotations_genes (" + str(e) + "). Faulty statement wasn't " +
                                                  "performed. (Bad gene " + str(row[0]) + " / " + gene + ")")
                                    error_count += 1

                        # Variant functional analysis annotations associated drugs writing
                        for drug in row[3]:
                            if drug != '':
                                try:
                                    cursor.execute('INSERT INTO var_fa_annotations_drugs VALUES (?, ?)',
                                                   (
                                                       row[0],
                                                       drug
                                                   ))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into " +
                                                  "var_fa_annotations_drugs (" + str(e) +
                                                  "). Faulty statement wasn't performed. (Bad drug " +
                                                  str(row[0]) + " / " + drug + ")")
                                    error_count += 1

                        # Variant functional analysis annotations associated phenotype categories writing
                        for pheno_category in row[5]:
                            if pheno_category != '':
                                try:
                                    cursor.execute('INSERT INTO var_fa_annotations_pheno_categories VALUES (?, ?)',
                                                   (row[0], pheno_category))

                                except sqlite3.IntegrityError as e:
                                    logging.error("An error occurred while importing data into "
                                                  "var_fa_annotations_pheno_categories (" + str(e) +
                                                  "). Faulty statement wasn't performed. (" + str(row[0]) + " / "
                                                  + pheno_category + ")")
                                    error_count += 1

                    except sqlite3.IntegrityError as e:
                        logging.error("An error occurred while importing data into var_fa_annotations (" + str(e) +
                                      "). Faulty statement wasn't performed. (" + str(row[0]) + ")")
                        error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Variant FA Annotations import. See logfile for " +
                      "details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing variant functional analysis annotations: " + str(e))
            print("A critical error occurred during Variant FA Annotations import. See logfile for details.")

        self.db_connection.commit()
        cursor.close()
