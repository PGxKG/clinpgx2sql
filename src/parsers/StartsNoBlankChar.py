import re

__author__ = "Pierre Monnin"


class StartsNoBlankChar:
    """
        Parser able to enforce split of elements such that sub-elements do not start with a blank character
    """

    parser = re.compile(r'^\S.*$')

    def __init__(self):
        pass

    @staticmethod
    def match_pattern(reference):
        """
        Indicates whether reference match the pattern of an external reference
        :param reference: string to check if it matches the pattern of an external reference
        :return: true if reference matches the pattern of an external reference
        """
        return StartsNoBlankChar.parser.match(reference) is not None
