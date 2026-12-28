import os
import tempfile
import unittest

from parsers.TSVParser import TSVParser

__author__ = "Pierre Monnin"


class TSVParserTest(unittest.TestCase):
    def parse_field(self, raw_field, separator, known_values=None, pattern='No blank char'):
        """
        Writes a TSV file with one multivalued field (raw_field, as it appears in the file) and returns its parsed value
        """
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "test.tsv")
            with open(path, 'w', encoding='utf-8') as file:
                file.write("1\t" + raw_field + "\n")

            field_info = {'index': 1, 'separator': separator, 'pattern': pattern}
            if known_values is not None:
                field_info['known_values'] = known_values

            parser = TSVParser(path, [field_info])
            row = next(parser)
            parser.close()

        return row[1]

    def test_simple_list(self):
        self.assertEqual(["warfarin", "aspirin"], self.parse_field("warfarin, aspirin", ", "))

    def test_empty_field(self):
        self.assertEqual([""], self.parse_field("", ", ", {"warfarin"}))

    def test_empty_quoted_name(self):
        self.assertEqual([""], self.parse_field('""""""', ", "))

    def test_quoted_names_with_separator(self):
        self.assertEqual(["Ace Inhibitors, Plain", "warfarin"],
                         self.parse_field('"""Ace Inhibitors, Plain"", ""warfarin"""', ", "))

    def test_quoted_names_with_separator_and_known_values(self):
        self.assertEqual(["Ace Inhibitors, Plain", "warfarin"],
                         self.parse_field('"""Ace Inhibitors, Plain"", ""warfarin"""', ", ",
                                          {"Ace Inhibitors, Plain", "warfarin"}))

    def test_single_known_name_with_separator(self):
        self.assertEqual(["Ace Inhibitors, Plain"],
                         self.parse_field("Ace Inhibitors, Plain", ", ", {"Ace Inhibitors, Plain"}))

    def test_known_name_with_separator_in_list(self):
        self.assertEqual(["Neoplasms", "Leukemia, Myeloid, Acute", "Pain"],
                         self.parse_field("Neoplasms,Leukemia, Myeloid, Acute,Pain", ",",
                                          {"Neoplasms", "Leukemia, Myeloid, Acute", "Pain"}))

    def test_known_name_with_separator_without_blank(self):
        self.assertEqual(["3,4-methylenedioxymethamphetamine", "ethanol"],
                         self.parse_field("3,4-methylenedioxymethamphetamine,ethanol", ",",
                                          {"3,4-methylenedioxymethamphetamine", "ethanol"}))

    def test_longest_known_name_is_preferred(self):
        self.assertEqual(["Leukemia, Myeloid, Acute"],
                         self.parse_field("Leukemia, Myeloid, Acute", ",",
                                          {"Leukemia", "Leukemia, Myeloid", "Leukemia, Myeloid, Acute"}))

    def test_unknown_names_are_still_split(self):
        self.assertEqual(["warfarin", "aspirin"],
                         self.parse_field("warfarin, aspirin", ", ", {"Ace Inhibitors, Plain"}))

    def test_source_id_pattern(self):
        self.assertEqual(["Disease:Leukemia, Myeloid"],
                         self.parse_field("Disease:Leukemia, Myeloid", ", ", pattern='Source:ID'))


if __name__ == '__main__':
    unittest.main()
