import re

__author__ = "Pierre Monnin"


class SourceIDNameReferenceParser:
    """
    Parser able to deal with external vocabularies and cross-references of the form Source:ID(name)
    """

    parser = re.compile(r'^([^:]+):([^()]+)\((.+)\)$')

    def __init__(self):
        pass

    @staticmethod
    def match_pattern(reference):
        """
        Indicates whether the reference matches the pattern Source:ID(name)
        :param reference: string to check if it matches the pattern Source:ID(name)
        :return: true if the reference matches the pattern Source:ID(name)
        """
        return SourceIDNameReferenceParser.parser.match(reference) is not None

    @staticmethod
    def parse_reference(reference):
        """
        Returns a dictionary representing the parsed reference
        :param reference: string representing a reference to parse
        :return: a dictionary representing the parsed reference with 3 fields
                 - external source: is the external source identifier
                 - id: id used to represent the reference in the external source
                 - name: name used for this id in the external source
        """

        return_value = {'external source': '', 'id': '', 'name': ''}

        result = SourceIDNameReferenceParser.parser.match(reference)

        if result is not None:
            if result.group(1) is not None:
                return_value['external source'] = str(result.group(1))

            if result.group(2) is not None:
                return_value['id'] = str(result.group(2))

            if result.group(3) is not None:
                return_value['name'] = str(result.group(3))

        return return_value
