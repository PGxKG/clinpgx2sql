import logging

from importers.BaseImporter import *
from parsers.TSVParser import *

__author__ = "Pierre Monnin"


class GenesImporter(BaseImporter):
    def import_data(self, genes_path):
        print("Importing Genes")

        cursor = self.db_connection.cursor()

        try:
            cursor.execute('DROP TABLE IF EXISTS genes')
            cursor.execute('DROP TABLE IF EXISTS genes_alternate_names')
            cursor.execute('DROP TABLE IF EXISTS genes_alternate_symbols')
            cursor.execute('DROP TABLE IF EXISTS genes_cross_references')

            cursor.execute('CREATE TABLE genes ('
                           'pharmgkb_id VARCHAR (50),'
                           'name VARCHAR (50),'
                           'symbol VARCHAR (50),'
                           'is_vip BOOLEAN,'
                           'has_variant_annotation BOOLEAN,'
                           'has_cpic_dosing_guidelines BOOLEAN,'
                           'chromosome VARCHAR (10),'
                           'chromosomal_start_grch37 INTEGER,'
                           'chromosomal_stop_grch37 INTEGER,'
                           'chromosomal_start_grch38 INTEGER,'
                           'chromosomal_stop_grch38 INTEGER,'
                           'PRIMARY KEY (pharmgkb_id)'
                           ')')

            cursor.execute('CREATE TABLE genes_alternate_names ('
                           'pharmgkb_id VARCHAR (50),'
                           'alternate_name VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, alternate_name),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES genes (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE genes_alternate_symbols ('
                           'pharmgkb_id VARCHAR (50),'
                           'alternate_symbol VARCHAR (50),'
                           'PRIMARY KEY (pharmgkb_id, alternate_symbol),'
                           'FOREIGN KEY (pharmgkb_id) REFERENCES genes (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            cursor.execute('CREATE TABLE genes_cross_references ('
                           'pharmgkb_id VARCHAR (50),'
                           'cross_reference_source VARCHAR (50) NOT NULL CHECK (cross_reference_source <> ""),'
                           'cross_reference_id VARCHAR (50) NOT NULL CHECK (cross_reference_id <> ""),'
                           'PRIMARY KEY (pharmgkb_id, cross_reference_source, cross_reference_id), '
                           'FOREIGN KEY (pharmgkb_id) REFERENCES genes (pharmgkb_id) ON DELETE CASCADE'
                           ')')

            tsvin = TSVParser(genes_path,
                              [
                                  {
                                      'index': 6,
                                      'separator': ', ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 7,
                                      'separator': ', ',
                                      'pattern': ''
                                  },
                                  {
                                      'index': 10,
                                      'separator': ', ',
                                      'pattern': 'Source:ID'
                                  }
                              ])

            first_row = True
            error_count = 0
            for row in tsvin:
                if not first_row:
                    # Gene writing
                    cursor.execute('INSERT INTO genes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (
                        row[0], row[4], row[5], row[8] == 'Yes', row[9] == 'Yes', row[11] == 'Yes', row[12], row[13],
                        row[14], row[15], row[16]
                    ))

                    # Alternate names writing
                    for alternate_name in row[6]:
                        if alternate_name != '' and alternate_name != 'null':
                            try:
                                cursor.execute('INSERT INTO genes_alternate_names VALUES (?, ?)',
                                               (row[0], alternate_name))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into genes_names (" + str(e) +
                                              "). Faulty statement wasn't performed. (" + row[0] + " / " +
                                              alternate_name + ")")
                                error_count += 1

                    for alternate_symbol in row[7]:
                        if alternate_symbol != '' and alternate_symbol != 'null':
                            try:
                                cursor.execute('INSERT INTO genes_alternate_symbols VALUES (?, ?)',
                                               (row[0], alternate_symbol))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into genes_symbols (" + str(e) +
                                              "). Faulty statement wasn't performed. (" + row[0] + " / " +
                                              alternate_symbol + ")")
                                error_count += 1

                    # Cross-references writing
                    for cross_reference in row[10]:
                        if cross_reference != '' and cross_reference != 'null':
                            parsed_cr = SourceIDReferenceParser.parse_reference(cross_reference)

                            try:
                                cursor.execute('INSERT INTO genes_cross_references VALUES (?, ?, ?)', (row[0],
                                               parsed_cr['external source'], parsed_cr['id']))

                            except sqlite3.IntegrityError as e:
                                logging.error("An error occurred while importing data into genes_cross_references ("
                                              + str(e) + "). Faulty statement wasn't performed. (Bad cross-reference: "
                                              + row[0] + " / " + cross_reference + ")")
                                error_count += 1

                else:
                    first_row = False

            cursor.execute('CREATE INDEX genes_cross_references_sources_ids ON genes_cross_references ('
                           'cross_reference_source, '
                           'cross_reference_id'
                           ')')

            tsvin.close()

            if error_count != 0:
                print(str(error_count) + " errors occurred during Genes import. See logfile for details.")

        except sqlite3.Error as e:
            logging.critical("An error occurred while importing genes: " + str(e))
            print("A critical error occurred during Genes import. See logfile for details.")
            raise

        self.db_connection.commit()
        cursor.close()

