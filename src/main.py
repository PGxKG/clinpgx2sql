import argparse
import json
import sqlite3
import sys

from importers.AutomatedAnnotationsImporter import AutomatedAnnotationsImporter
from importers.ChemicalsImporter import *
from importers.SummaryAnnotationsImporter import SummaryAnnotationsImporter
from importers.ClinicalVariantsImporter import ClinicalVariantsImporter
from importers.DrugLabelsImporter import DrugsLabelsImporter
from importers.DrugsImporter import *
from importers.GenesImporter import *
from importers.OccurrencesImporter import OccurrencesImporter
from importers.PhenotypesImporter import *
from importers.RelationshipsImporter import *
from importers.VariantAnnotationsImporter import *
from importers.VariantsImporter import *

__author__ = "Pierre Monnin"


def main():
    # Parsing command line parameters and necessary configuration
    parser = argparse.ArgumentParser(prog="clinpgx2sql", description="Transform the ClinPGx TSV files into a SQL database")
    parser.add_argument("--basedir", help="Base directory for the paths in the JSON configuration file", required=True)
    parser.add_argument("--configuration", help="JSON file containing the paths to the input files from ClinPGx",
                        required=True)
    parser.add_argument("--database", help="Path to the output SQLite database", required=True)
    parser.add_argument("--logfile", help="Path to the output logfile", required=True)
    args = parser.parse_args()

    with open(args.configuration, 'r') as configuration_file:
        input_file_paths = json.load(configuration_file)

    expected_fields = [
        "automated_annotations_path",
        "chemicals_path",
        "summary_annotations_alleles_path",
        "summary_annotations_evidence_path",
        "summary_annotations_history_path",
        "summary_annotations_path",
        "clinical_variants_path",
        "drug_labels_by_gene_path",
        "drug_labels_path",
        "drugs_path",
        "genes_path",
        "occurrences_path",
        "phenotypes_path",
        "relationships_path",
        "study_parameters_path",
        "variants_drugs_annotations_path",
        "variants_fa_annotations_path",
        "variants_phenotypes_annotations_path",
        "variants_path",
    ]
    missing_fields = []
    for field in expected_fields:
        if field not in input_file_paths:
            missing_fields.append(field)

    if len(missing_fields) != 0:
        raise KeyError("Missing fields in JSON configuration file: " + str(missing_fields))

    if args.basedir[-1] != "/":
        basedir = args.basedir + "/"
    else:
        basedir = args.basedir

    # Logging configuration
    logging.basicConfig(filename=args.logfile, level=logging.INFO, format="[%(levelname)s] %(message)s")

    relationships_importer = RelationshipsImporter(args.database)
    relationships_importer.import_data(basedir + input_file_paths["relationships_path"])
    relationships_importer.close()

    chemicals_importer = ChemicalsImporter(args.database)
    chemicals_importer.import_data(basedir + input_file_paths["chemicals_path"])
    chemicals_importer.close()

    drugs_importer = DrugsImporter(args.database)
    drugs_importer.import_data(basedir + input_file_paths["drugs_path"])
    drugs_importer.close()

    phenotypes_importer = PhenotypesImporter(args.database)
    phenotypes_importer.import_data(basedir + input_file_paths["phenotypes_path"])
    phenotypes_importer.close()

    genes_importer = GenesImporter(args.database)
    genes_importer.import_data(basedir + input_file_paths["genes_path"])
    genes_importer.close()

    variants_importer = VariantsImporter(args.database)
    variants_importer.import_data(basedir + input_file_paths["variants_path"])
    variants_importer.close()

    automated_annotations_importer = AutomatedAnnotationsImporter(args.database)
    automated_annotations_importer.import_data(basedir + input_file_paths["automated_annotations_path"])
    automated_annotations_importer.close()

    drug_labels_importer = DrugsLabelsImporter(args.database)
    drug_labels_importer.import_data(basedir + input_file_paths["drug_labels_path"],
                                     basedir + input_file_paths["drug_labels_by_gene_path"])
    drug_labels_importer.close()

    occurrences_importer = OccurrencesImporter(args.database)
    occurrences_importer.import_data(basedir + input_file_paths["occurrences_path"])
    occurrences_importer.close()

    clinical_variants_importer = ClinicalVariantsImporter(args.database)
    clinical_variants_importer.import_data(basedir + input_file_paths["clinical_variants_path"])
    clinical_variants_importer.close()

    variant_annotations_importer = VariantAnnotationsImporter(args.database)
    variant_annotations_importer.import_data(basedir + input_file_paths["study_parameters_path"],
                                             basedir + input_file_paths["variants_phenotypes_annotations_path"],
                                             basedir + input_file_paths["variants_drugs_annotations_path"],
                                             basedir + input_file_paths["variants_fa_annotations_path"])
    variant_annotations_importer.close()

    clinical_annotations_importer = SummaryAnnotationsImporter(args.database)
    clinical_annotations_importer.import_data(
        basedir + input_file_paths["summary_annotations_path"],
        basedir + input_file_paths["summary_annotations_alleles_path"],
        basedir + input_file_paths["summary_annotations_evidence_path"],
        basedir + input_file_paths["summary_annotations_history_path"]
    )
    clinical_annotations_importer.close()


if __name__ == '__main__':
    try:
        main()
    except sqlite3.Error as e:
        print("Import aborted, the output database is incomplete: " + str(e), file=sys.stderr)
        sys.exit(1)
