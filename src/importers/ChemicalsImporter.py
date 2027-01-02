import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class ChemicalsImporter(BaseImporter):
    def import_data(self, chemicals_path):
        print("Importing Chemicals")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS chemicals')
            cursor.execute('DROP TABLE IF EXISTS chemicals_types')
            cursor.execute('DROP TABLE IF EXISTS chemicals_generic_names')
            cursor.execute('DROP TABLE IF EXISTS chemicals_trade_names')
            cursor.execute('DROP TABLE IF EXISTS chemicals_brand_mixtures')
            cursor.execute('DROP TABLE IF EXISTS chemicals_cross_references')
            cursor.execute('DROP TABLE IF EXISTS chemicals_external_vocabularies')
            cursor.execute('DROP TABLE IF EXISTS chemicals_dosing_guideline_sources')

            cursor.execute('CREATE TABLE chemicals ('
                           'pharmgkb_id VARCHAR (50),'
                           'name VARCHAR (50),'
                           'smiles VARCHAR (100),'
                           'inchi VARCHAR (100),'
                           'dosing_guidelines BOOLEAN,'
                           'clinical_annotation_count INTEGER,'
                           'variant_annotation_count INTEGER,'
                           'pathway_count INTEGER,'
                           'vip_count INTEGER,'
                           'top_clinical_annotation_level VARCHAR(2) CHECK (top_clinical_annotation_level IN (\'3\', '
                           '\'4\', \'1A\', \'1B\', \'2A\', \'2B\', \'\')),'
                           'top_fda_label_testing_level VARCHAR(50),'
                           'top_any_drug_label_testing_level VARCHAR(50),'
                           'label_has_dosing_info BOOLEAN,'
                           'top_cpic_pairs_level VARCHAR(50) CHECK (top_cpic_pairs_level IN (\'A\', \'A/B\', \'B\', '
                           '\'B/C\', \'C\', \'C/D\', \'D\', \'\')),'
                           'fda_label_has_prescribing_info BOOLEAN,'
                           'in_fda_pgx_association_sections VARCHAR(50),'
                           'PRIMARY KEY (pharmgkb_id)'
                           ')')

            cursor.execute('CREATE TABLE chemicals_types ('
                           'pharmgkb_id VARCHAR (50),'
                           'type VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, type),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES chemicals (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE chemicals_generic_names ('
                           'pharmgkb_id VARCHAR (50),'
                           'generic_name VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, generic_name),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES chemicals (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE chemicals_trade_names ('
                           'pharmgkb_id VARCHAR (50),'
                           'trade_name VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, trade_name),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES chemicals (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE chemicals_brand_mixtures ('
                           'pharmgkb_id VARCHAR (50),'
                           'brand_mixture VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, brand_mixture),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES chemicals (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE chemicals_cross_references ('
                           'pharmgkb_id VARCHAR (50),'
                           'cross_reference_source VARCHAR (50) NOT NULL CHECK (cross_reference_source <> ""),'
                           'cross_reference_id VARCHAR (50) NOT NULL CHECK (cross_reference_id <> ""),'
                           'PRIMARY KEY (pharmgkb_id, cross_reference_source, cross_reference_id), '
                           'FOREIGN KEY (pharmgkb_id) REFERENCES chemicals (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE chemicals_external_vocabularies ('
                           'pharmgkb_id VARCHAR (50),'
                           'vocabulary_source VARCHAR (50) NOT NULL CHECK (vocabulary_source <> ""),'
                           'vocabulary_id VARCHAR (50) NOT NULL CHECK (vocabulary_id <> ""),'
                           'PRIMARY KEY (pharmgkb_id, vocabulary_source, vocabulary_id),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES chemicals (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE chemicals_dosing_guideline_sources ('
                           'pharmgkb_id VARCHAR (50),'
                           'dosing_guideline_source VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, dosing_guideline_source),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES chemicals (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(chemicals_path,
                              [
                                  {
                                      'index': 2,
                                      'separator': ', ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 3,
                                      'separator': ', ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 4,
                                      'separator': ', ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 5,
                                      'separator': ', ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 6,
                                      'separator': ', ',
                                      'pattern': 'Source:ID'
                                  },
                                  {
                                      'index': 10,
                                      'separator': ', ',
                                      'pattern': 'Source:ID'
                                  },
                                  {
                                      'index': 15,
                                      'separator': ', ',
                                      'pattern': ''
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    # Chemicals writing
                    cursor.execute(
                        'INSERT INTO chemicals VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                        (
                            row[0],
                            row[1],
                            row[7],
                            row[8],
                            row[9] == 'Yes',
                            row[11],
                            row[12],
                            row[13],
                            None if row[14] == "n/a" else int(row[14]),
                            row[16],
                            row[17],
                            row[18],
                            True if row[19] == 'Label Has Dosing Info' else None,
                            row[23],
                            {'Yes': True, 'No': False}.get(row[24]),
                            row[25]
                        )
                    )

                    # Chemicals types writing
                    for drug_type in row[5]:
                        if drug_type != '':
                            cursor.execute('INSERT INTO chemicals_types VALUES (?, ?)', (row[0], drug_type))

                    # Chemicals generic names writing
                    for drug_generic_name in row[2]:
                        if drug_generic_name != '' and drug_generic_name != 'null':
                            try:
                                cursor.execute('INSERT INTO chemicals_generic_names VALUES (?, ?)', (row[0],
                                               str(drug_generic_name)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into chemicals_generic_names (" +
                                              str(e) + "). Faulty statement wasn't performed. (" + row[0] + " / " +
                                              drug_generic_name + ")")
                                error_count += 1

                    # Chemicals trade names writing
                    for drug_trade_name in row[3]:
                        if drug_trade_name != '' and drug_trade_name != 'null':
                            try:
                                cursor.execute('INSERT INTO chemicals_trade_names VALUES (?, ?)', (row[0],
                                               str(drug_trade_name)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into chemicals_trade_names (" +
                                              str(e) + "). Faulty statement wasn't performed. (" + row[0] + " / " +
                                              drug_trade_name + ")")
                                error_count += 1

                    # Chemicals brand mixtures writing
                    for drug_brand_mixture in row[4]:
                        if drug_brand_mixture != '' and drug_brand_mixture != 'null':
                            try:
                                cursor.execute('INSERT INTO chemicals_brand_mixtures VALUES (?, ?)', (row[0],
                                               str(drug_brand_mixture)))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into chemicals_brand_mixtures (" +
                                              str(e) + "). Faulty statement wasn't performed. (" + row[0] + " / " +
                                              drug_brand_mixture + ")")
                                error_count += 1

                    # Chemicals cross-references writing
                    for drug_cross_reference in row[6]:
                        if drug_cross_reference != '' and drug_cross_reference != 'null':
                            parsed_cr = SourceIDReferenceParser.parse_reference(drug_cross_reference)

                            try:
                                cursor.execute('INSERT INTO chemicals_cross_references VALUES (?, ?, ?)', (row[0],
                                               parsed_cr['external source'], parsed_cr['id']))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into chemicals_cross_references ("
                                              + str(e) + "). Faulty statement wasn't performed. (Bad cross-reference " +
                                              row[0] + " / " + drug_cross_reference + ")")
                                error_count += 1

                    # Chemicals external vocabularies writing
                    for external_vocabulary_ref in row[10]:
                        if external_vocabulary_ref != '' and external_vocabulary_ref != 'null':
                            parsed_ev = SourceIDReferenceParser.parse_reference(external_vocabulary_ref)

                            try:
                                cursor.execute('INSERT INTO chemicals_external_vocabularies VALUES (?, ?, ?)', (row[0],
                                               parsed_ev['external source'], parsed_ev['id']))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into " +
                                              "chemicals_external_vocabularies (" + str(e) + "). Faulty statement "
                                              + "wasn't performed. (Bad external reference " + row[0] + " / " +
                                              external_vocabulary_ref + ")")
                                error_count += 1

                    # Dosing guideline sources writing
                    for dosing_guideline_source in row[15]:
                        if dosing_guideline_source != '' and dosing_guideline_source != 'null':
                            try:
                                cursor.execute('INSERT INTO chemicals_dosing_guideline_sources VALUES (?, ?)',
                                               (row[0], dosing_guideline_source))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into " +
                                              "chemicals_dosing_guideline_sources (" + str(e) + "). Faulty statement "
                                              + "wasn't performed. (Bad dosing guideline source " + row[0] + " / " +
                                              dosing_guideline_source + ")")
                                error_count += 1

                else:
                    first_row = False

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Chemicals import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing chemicals: " + str(e))
            print("A critical error occurred during Chemicals import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()
