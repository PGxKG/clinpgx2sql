import csv
import sys

from parsers.SourceIDNameReferenceParser import *
from parsers.NameIDReferenceParser import *
from parsers.SourceIDReferenceParser import SourceIDReferenceParser
from parsers.StartsNoBlankChar import StartsNoBlankChar

__author__ = "Pierre Monnin"



class TSVParser:
    """
        Custom TSV parser able to deal with multivalued fields with separator and (potential) quotes in their text
    """

    def __init__(self, file_path, multivalued_fields):
        """
            Constructor
            :param file_path: path of the file to parse
            :param multivalued_fields: arrays of dictionaries containing information about the multivalued fields
            that need post-processing:
                - index: index of the multivalued field
                - separator: separator used within the multivalued field
                - pattern: flag indicating whether the value must respect a pattern:
                           - '': no pattern to be respected
                           - 'Source:ID(name)' uses the SourceIDNameReferenceParser class
                           - 'Source:ID' uses the SourceIDReferenceParser class
                           - 'Name (ID)' uses the NameIDReferenceParser class
                           - 'No blank char' uses the StartsNoBlankChar class
                - known_values (optional): set of values that must not be split, even if they contain the separator
                  (e.g., 'Ace Inhibitors, Plain'). ClinPGx does not always quote such values
        """
        self.file = open(file_path, 'r', encoding='utf-8')
        csv.field_size_limit(sys.maxsize)
        self.reader = csv.reader(self.file, delimiter='\t', quotechar='"')
        self.multivalued_fields = multivalued_fields

    def __iter__(self):
        """
            Returns an iterator on the parsed TSV file
            This iterator is the TSVParser itself
            :return: the TSVParser itself as an iterator on the parsed TSV file
        """
        return self

    def __next__(self):
        """
            Reads the next line of the TSV file, parses it and returns it
            :return: the next line of the TSV file, parsed as an array, with multivalued fields post-processed as arrays
        """
        return_value = []
        # We avoid lines with only \n or \r\n which are empty records
        while not len(return_value):
            return_value = next(self.reader)

        # Split each multivalued field and post-process external reference pattern checks
        for field_info in self.multivalued_fields:
            if field_info['index'] < len(return_value):
                field = return_value[field_info['index']]
                field = field.split(field_info['separator'])

                # Regroup known values that have been split by error (with a separator in them)
                if field_info.get('known_values'):
                    field = TSVParser.__regroup_known_values(field, field_info['separator'],
                                                             field_info['known_values'])

                # Regroup inside-fields that have been split by error (with a separator in them)
                i = 0
                while i < len(field) - 1:
                    f1 = field[i]
                    if f1 != "" and f1[0] == '"' and f1[-1] != '"':
                        offset = 1
                        done = False

                        while not done:
                            if offset + i >= len(field) - 1:
                                done = True
                                offset = len(field) - 1 - i

                            else:
                                f2 = field[i + offset]

                                if f2 != '' and f2[0] != '"' and f2[-1] == '"':
                                    done = True

                                else:
                                    offset += 1

                        for j in range(0, offset):
                            field[i] += field_info['separator'] + field[i + 1]
                            field.pop(i + 1)

                    i += 1

                # Clean quotes in inside-fields
                for i in range(0, len(field)):
                    temp = field[i]

                    if len(temp) != 0:
                        while len(temp) > 1 and temp[0] == '"' and temp[-1] == '"':
                            temp = temp[1:-1]

                        field[i] = temp

                # Regroup inside-fields to ensure pattern checks if needed and if they have
                # been split by error (with a separator in them)
                if field_info['pattern'] != '':
                    i = 0

                    if field_info['pattern'] == 'Source:ID(name)':
                        parser = SourceIDNameReferenceParser
                    elif field_info['pattern'] == 'Source:ID':
                        parser = SourceIDReferenceParser
                    elif field_info['pattern'] == 'Name (ID)':
                        parser = NameIDReferenceParser
                    elif field_info['pattern'] == 'No blank char':
                        parser = StartsNoBlankChar
                    else:
                        raise ValueError('Unknown pattern: ' + field_info['pattern'])

                    while i < len(field):
                        f = field[i]

                        if not parser.match_pattern(f) or \
                                (i + 1 < len(field) and not parser.match_pattern(field[i + 1])):
                            offset = 0
                            best_offset = 0

                            while i + offset + 1 < len(field):
                                offset += 1
                                f += field_info['separator'] + field[i + offset]

                                if parser.match_pattern(f):
                                    # For ExternalReference and PharmGKBObjectReference, the longer, the better
                                    # For StarsNoBlankChar, the shorter, the better
                                    if best_offset == 0 or parser is not StartsNoBlankChar:
                                        best_offset = offset

                            for j in range(0, best_offset):
                                field[i] += field_info['separator'] + field[i + 1]
                                field.pop(i + 1)

                        i += 1

                return_value[field_info['index']] = field

        return return_value

    @staticmethod
    def __regroup_known_values(field, separator, known_values):
        """
            Regroups consecutive elements that form a known value once joined. The longest known value is preferred
            :param field: array of elements resulting from the split of a multivalued field
            :param separator: separator used to split the field
            :param known_values: set of known values
            :return: the array of elements with known values regrouped, other elements being left unchanged
        """
        return_value = []

        i = 0
        while i < len(field):
            end = len(field)
            while end > i + 1 and separator.join(field[i:end]) not in known_values:
                end -= 1

            return_value.append(separator.join(field[i:end]))
            i = end

        return return_value

    def close(self):
        """
            Closes the TSV file
        """
        self.file.close()
