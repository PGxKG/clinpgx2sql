import contextlib
import io
import os
import sqlite3
import tempfile
import unittest

from importers.ClinicalVariantsImporter import ClinicalVariantsImporter
from importers.VariantAnnotationsImporter import VariantAnnotationsImporter

__author__ = "Pierre Monnin"


class ImportersTest(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.directory = temporary_directory.name
        self.database = os.path.join(self.directory, "test.db")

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


if __name__ == '__main__':
    unittest.main()
