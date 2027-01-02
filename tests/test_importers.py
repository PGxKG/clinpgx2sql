import contextlib
import io
import json
import logging
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from importers.AutomatedAnnotationsImporter import AutomatedAnnotationsImporter
from importers.ChemicalsImporter import ChemicalsImporter
from importers.ClinicalVariantsImporter import ClinicalVariantsImporter
from importers.DrugsImporter import DrugsImporter
from importers.VariantAnnotationsImporter import VariantAnnotationsImporter

__author__ = "Pierre Monnin"

MAIN_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "main.py")


class ImportersTest(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.directory = temporary_directory.name
        self.database = os.path.join(self.directory, "test.db")

        # Expected errors are not displayed when running the tests
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)

    def write_tsv(self, name, rows):
        path = os.path.join(self.directory, name)
        with open(path, 'w', encoding='utf-8') as file:
            for row in rows:
                file.write("\t".join(row) + "\n")
        return path

    def create_name_tables(self):
        connection = sqlite3.connect(self.database)
        for table, names in [("chemicals", ["Ace Inhibitors, Plain", "warfarin"]),
                             ("drugs", ["3,4-methylenedioxymethamphetamine"]),
                             ("phenotypes", ["Leukemia, Myeloid, Acute", "Neoplasms"])]:
            connection.execute("CREATE TABLE " + table + " (name TEXT)")
            connection.executemany("INSERT INTO " + table + " VALUES (?)", [(name,) for name in names])
        connection.commit()
        connection.close()

    def query(self, statement):
        connection = sqlite3.connect(self.database)
        result = connection.execute(statement).fetchall()
        connection.close()
        return result

    def run_import(self, importer_class, *paths):
        importer = importer_class(self.database)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                importer.import_data(*paths)
        finally:
            importer.close()

    def test_clinical_variants_names_with_commas(self):
        self.create_name_tables()
        path = self.write_tsv("clinicalVariants.tsv", [
            ["variant", "gene", "type", "level of evidence", "chemicals", "phenotypes"],
            ["rs1", "G1", "Efficacy", "3", "3,4-methylenedioxymethamphetamine", "Leukemia, Myeloid, Acute,Neoplasms"]
        ])

        self.run_import(ClinicalVariantsImporter, path)

        self.assertEqual([("3,4-methylenedioxymethamphetamine",)],
                         self.query("SELECT chemical FROM clinical_variants_chemicals"))
        self.assertEqual([("Leukemia, Myeloid, Acute",), ("Neoplasms",)],
                         self.query("SELECT phenotype FROM clinical_variants_phenotypes ORDER BY phenotype"))

    def test_variant_annotations_names_with_commas(self):
        self.create_name_tables()

        paths = [self.write_tsv("study_parameters.tsv", [["header"] * 17])]
        for table, columns in [("var_pheno_ann", 25), ("var_drug_ann", 22), ("var_fa_ann", 23)]:
            row = [""] * columns
            row[0] = "1"
            row[3] = "Ace Inhibitors, Plain"
            row[6] = "yes"
            paths.append(self.write_tsv(table + ".tsv", [["header"] * columns, row]))

        self.run_import(VariantAnnotationsImporter, *paths)

        for table in ["var_pheno_annotations_drugs", "var_drug_annotations_drugs", "var_fa_annotations_drugs"]:
            with self.subTest(table=table):
                self.assertEqual([("Ace Inhibitors, Plain",)], self.query("SELECT drug FROM " + table))

    def test_empty_values_are_not_imported_as_no(self):
        rows = [["header"] * 26]
        for identifier, vip_count, dosing_info, prescribing_info in [("PA1", "2", "Label Has Dosing Info", "Yes"),
                                                                     ("PA2", "0", "", "No"),
                                                                     ("PA3", "n/a", "", "")]:
            row = [""] * 26
            row[0], row[14], row[19], row[24] = identifier, vip_count, dosing_info, prescribing_info
            rows.append(row)
        path = self.write_tsv("drugs.tsv", rows)

        for importer_class, table in [(DrugsImporter, "drugs"), (ChemicalsImporter, "chemicals")]:
            with self.subTest(table=table):
                self.run_import(importer_class, path)
                self.assertEqual([(2, 1, 1), (0, None, 0), (None, None, None)],
                                 self.query("SELECT vip_count, label_has_dosing_info, fda_label_has_prescribing_info "
                                            "FROM " + table + " ORDER BY pharmgkb_id"))

    def test_automated_annotations_duplicate_gene(self):
        row = [""] * 17
        row[7] = "PA1,PA1"
        path = self.write_tsv("automated_annotations.tsv", [["header"] * 17, row])

        self.run_import(AutomatedAnnotationsImporter, path)

        self.assertEqual([("PA1",)], self.query("SELECT gene_pharmgkb_id FROM automated_annotations_genes"))

    def test_critical_error_is_raised(self):
        # The chemicals, drugs and phenotypes tables have not been imported
        path = self.write_tsv("clinicalVariants.tsv", [["header"] * 6])

        with self.assertRaises(sqlite3.Error):
            self.run_import(ClinicalVariantsImporter, path)

    def test_main_exits_with_error_on_critical_error(self):
        with open(self.database, 'w', encoding='utf-8') as file:
            file.write("This file is not a SQLite database. " * 100)

        # All paths lead to the same file as the first importer must stop the program
        self.write_tsv("empty.tsv", [["header"]])
        with open(os.path.join(os.path.dirname(MAIN_PATH), "..", "data", "conf.json.example"), encoding='utf-8') as file:
            configuration = {field: "empty.tsv" for field in json.load(file)}
        configuration_path = os.path.join(self.directory, "conf.json")
        with open(configuration_path, 'w', encoding='utf-8') as file:
            json.dump(configuration, file)

        logfile = os.path.join(self.directory, "test.log")
        result = subprocess.run([sys.executable, MAIN_PATH, "--basedir", self.directory, "--configuration",
                                 configuration_path, "--database", self.database, "--logfile", logfile],
                                capture_output=True, text=True)

        self.assertEqual(1, result.returncode)
        self.assertIn("Import aborted", result.stderr)
        self.assertNotIn("Importing Chemicals", result.stdout)
        with open(logfile, encoding='utf-8') as file:
            self.assertIn("[CRITICAL]", file.read())


if __name__ == '__main__':
    unittest.main()
