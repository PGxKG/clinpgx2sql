import re

__author__ = "Pierre Monnin"


class NameIDReferenceParser:
    """
        Parser able to deal with references of the form "name (ID)"
    """

    parser = re.compile(r'^(.+) (\((.+)\))$')

    def __init__(self):
        pass

    @staticmethod
    def match_pattern(reference):
        """
        Indicates whether the reference matches the pattern of a "name (ID)" reference
        :param reference: string to check if it matches the pattern of a "name (ID)" reference
        :return: true if the reference matches the pattern of a "name (ID)" reference
        """
        return NameIDReferenceParser.parser.match(reference) is not None

    @staticmethod
    def parse_reference(reference):
        """
            Returns a dictionary representing the parsed reference
            :param reference: string representing a reference to parse
            :return: a dictionary representing the parsed reference with 2 fields
                     - name: is the reference name
                     - id: is the reference id
        """

        return_value = {'name': '', 'id': ''}

        result = NameIDReferenceParser.parser.match(reference)

        if result is not None and result.group(1) is not None and result.group(3) is not None:
            return_value['name'] = result.group(1)
            return_value['id'] = result.group(3)

        return return_value
