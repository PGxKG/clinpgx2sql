import re

__author__ = "Pierre Monnin"


class SourceIDReferenceParser:
    """
    Parser able to deal with external vocabularies and cross-references of the form Source:ID
    """

    parser = re.compile(r'^([^:]+):(.+)$')

    def __init__(self):
        pass

    @staticmethod
    def match_pattern(reference):
        """
        Indicates whether the reference matches the pattern Source:ID
        :param reference: string to check if it matches the pattern Source:ID
        :return: true if the reference matches the pattern Source:ID
        """
        return SourceIDReferenceParser.parser.match(reference) is not None

    @staticmethod
    def parse_reference(reference):
        """
        Returns a dictionary representing the parsed reference
        :param reference: string representing a reference to parse
        :return: a dictionary representing the parsed reference with 2 fields
                 - external source: is the external source identifier
                 - id: id used to represent the reference in the external source
        """

        return_value = {'external source': '', 'id': ''}

        result = SourceIDReferenceParser.parser.match(reference)

        if result is not None:
            if result.group(1) is not None:
                return_value['external source'] = str(result.group(1))

            if result.group(2) is not None:
                return_value['id'] = str(result.group(2))

        return return_value
