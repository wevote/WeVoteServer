# wevote_functions/functions_name.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-
# Functions for parsing, formatting and recognizing people's names
from math import exp
import re
import string
from nameparser import HumanName
from nameparser.config import CONSTANTS
import wevote_functions.admin
from wevote_functions.functions import positive_value_exists

CONSTANTS.string_format = "{title} {first} {middle} \"{nickname}\" {last} {suffix}"

logger = wevote_functions.admin.get_logger(__name__)

LETTER_LIST = string.ascii_uppercase
MIDDLE_INITIAL_SUBSTRINGS = []
for letter in LETTER_LIST:
    letter_substring = " {letter}. ".format(letter=letter)
    MIDDLE_INITIAL_SUBSTRINGS.append(letter_substring)
    letter_substring = " {letter} ".format(letter=letter)
    MIDDLE_INITIAL_SUBSTRINGS.append(letter_substring)

MIDDLE_INITIAL_WITH_PERIOD_SUBSTRINGS = []
for letter in LETTER_LIST:
    letter_substring = " {letter}. ".format(letter=letter)
    MIDDLE_INITIAL_WITH_PERIOD_SUBSTRINGS.append(letter_substring)

MIDDLE_INITIAL_WITHOUT_PERIOD_SUBSTRINGS = []
for letter in LETTER_LIST:
    letter_substring = " {letter} ".format(letter=letter)
    MIDDLE_INITIAL_WITHOUT_PERIOD_SUBSTRINGS.append(letter_substring)


# precompile when this "functions" app is loaded
pattern_quotes = re.compile(r'"([A-Z]+)\s?""([A-Z]+)""\s?([A-Z]+)"')
pattern_nick_in_middle = re.compile(r'(.*?)(?:[`\'])([A-Z.]+)(?:[`\'])(.*?)$')
pattern_nick_in_middle_paren = re.compile(r'(.*?)(?:\()([A-Z]+)(?:\) )(.*?)$')
pattern_nick_in_middle_quotes = re.compile(r'(.*?)(?:[`\"])([A-Z.]+)(?:[`\"])(.*?)$')
pattern_nick_at_end = re.compile(r'(.*?)\s+(.*?)\s+\((.*?)\)$')


def display_full_name_with_correct_capitalization(full_name):
    """
    See documentation here: https://github.com/derek73/python-nameparser
    :param full_name:
    :return:
    """
    if full_name is not None and not callable(full_name):
        full_name = str(full_name)
        full_name.strip()
        try:
            # Special case for nicknames from Google civic ... "MARY ""MELL"" FLYNN"
            nick = pattern_quotes.search(full_name)
            if nick and len(nick.groups()) == 3:
                return_string = nick.group(1).title() + ' "' + nick.group(2).title() + '" ' + nick.group(3).title()
                return return_string.replace("  ", " ")
            # Special case for nicknames from Google civic ...
            # BEATRICE `BEA` E. GUNN PHILLIPS  ...  CARLOS 'CHUCK' TAYLOR   ...  CAROL 'C.J.' KEAVNEY
            nick2 = pattern_nick_in_middle.search(full_name)
            if nick2 and len(nick2.groups()) == 3:
                return_string = nick2.group(1).title() + ' "' + nick2.group(2).title() + '" ' + nick2.group(3).title()
                return return_string.replace("  ", " ")
            # Special case for nicknames from Google civic ...  LORRAINE (LORI) GEITTMANN
            nick3 = pattern_nick_in_middle_paren.search(full_name)
            if nick3 and len(nick3.groups()) == 3:
                return_string = nick3.group(1).title() + ' "' + nick3.group(2).title() + '" ' + nick3.group(3).title()
                return return_string.replace("  ", " ")
            # Special case for nicknames with correct nickname quotes ...  LORRAINE "LORI" GEITTMANN
            nick3 = pattern_nick_in_middle_quotes.search(full_name)
            if nick3 and len(nick3.groups()) == 3:
                return_string = nick3.group(1).title() + ' "' + nick3.group(2).title() + '" ' + nick3.group(3).title()
                return return_string.replace("  ", " ")

            # Special case for nicknames from Google civic ...  ISRAEL RODRIGUEZ (IROD)
            # This will not work for someone with a middle name, wouldn't know where to put the nickname
            nick4 = pattern_nick_at_end.search(full_name)
            if nick4 and len(nick4.groups()) == 3 and nick4.group(3) != "WITHDRAWN":
                return_string = nick4.group(1).title() + ' "' + nick4.group(3).title() + '" ' + nick4.group(2).title()
                return return_string.replace("  ", " ")
        except Exception as e:
            logger.error('Parsing/regex error in display_full_name_with_correct_capitalization: ', e)
        pattern = r'^([A-Z]\.[A-Z]\.).*?'
        cap = re.search(pattern, full_name)
        full_name_parsed = HumanName(full_name)
        full_name_parsed.capitalize()
        full_name_str = str(full_name_parsed)
        if cap is not None:             # Handle "A.J. BRADY" so it is not "A.j. Brady"
            full_name_str = full_name_str.replace(full_name_str[0:4], cap.group(), 1)

        if " del " in full_name_str:  # Handle "EVE FRANCES DEL CASTELLO" so it is not " => "Eve Frances del Castello"
            full_name_str = full_name_str.replace(' del ', ' Del ')

        full_name_str = full_name_str.replace("  ", " ")

        return full_name_str
    return ""


def extract_title_from_full_name(full_name):
    """
    See documentation here: https://github.com/derek73/python-nameparser
    :param full_name:
    :return:
    """
    if full_name is not None and not callable(full_name):
        full_name = str(full_name)
        full_name.strip()
        full_name_parsed = HumanName(full_name)
        title = full_name_parsed.title
        return title
    return ""


def extract_first_name_from_full_name(full_name):
    """
    See documentation here: https://github.com/derek73/python-nameparser
    :param full_name:
    :return:
    """
    if full_name is not None and not callable(full_name):
        full_name = str(full_name)
        full_name.strip()
        full_name_parsed = HumanName(full_name)
        first_name = full_name_parsed.first
        return first_name
    return ""


def extract_middle_name_from_full_name(full_name):
    """
    See documentation here: https://github.com/derek73/python-nameparser
    :param full_name:
    :return:
    """
    if full_name is not None and not callable(full_name):
        full_name = str(full_name)
        full_name.strip()
        full_name_parsed = HumanName(full_name)
        middle_name = full_name_parsed.middle
        return middle_name
    return ""


def extract_last_name_from_full_name(full_name):
    """
    See documentation here: https://github.com/derek73/python-nameparser
    :param full_name:
    :return:
    """
    if full_name is not None and not callable(full_name):
        full_name = str(full_name)
        full_name.strip()
        full_name_parsed = HumanName(full_name)
        last_name = full_name_parsed.last
        return last_name
    return ""


def extract_suffix_from_full_name(full_name):
    """
    See documentation here: https://github.com/derek73/python-nameparser
    :param full_name:
    :return:
    """
    if full_name is not None and not callable(full_name):
        full_name = str(full_name)
        full_name.strip()
        full_name_parsed = HumanName(full_name)
        suffix = full_name_parsed.suffix
        return suffix
    return ""


def extract_nickname_from_full_name(full_name):
    """
    See documentation here: https://github.com/derek73/python-nameparser
    :param full_name:
    :return:
    """
    if full_name is not None and not callable(full_name):
        full_name = str(full_name)
        full_name.strip()
        full_name_parsed = HumanName(full_name)
        nickname = full_name_parsed.nickname
        return nickname
    return ""


# Words that show up in office names, measure names, or other non-person ballot items.
# Checked against the parts of the string that nameparser did NOT treat as a title, so
# "Senator Alex Padilla" still scores as a person, while "State Senate District 5" does not.
NOT_A_PERSON_NAME_KEYWORDS = {
    'act', 'agency', 'amendment', 'assembly', 'assessor', 'at-large', 'attorney', 'auditor', 'authority',
    'ballot', 'board', 'bond', 'borough', 'charter', 'city', 'clerk', 'college', 'commission', 'commissioner',
    'committee', 'congress', 'congressional', 'controller', 'coroner', 'council', 'county', 'court', 'department',
    'deputy', 'director', 'district', 'division', 'education', 'election', 'fire', 'general', 'governor', 'house',
    'ini', 'init', 'initi', 'initia', 'initiat', 'initiati', 'initiativ', 'initiative',
    'judge', 'judicial', 'justice', 'legislature', 'lieutenant',
    'meas', 'measu', 'measur', 'measure',
    'member', 'mayor',
    'municipal', 'office', 'party', 'position', 'precinct', 'president',
    'prop', 'propo', 'propos', 'proposi', 'proposit', 'propositi', 'propositio', 'proposition',
    'public',
    'question', 'recall', 'recorder',
    'ref', 'refe', 'refer', 'refere', 'referen', 'referend', 'referendu', 'referendum',
    'rep', 'repr', 'repre', 'repres', 'represe', 'represen', 'represent', 'representa', 'representat',
    'representati', 'representativ', 'representative', 'representatives',
    'school', 'seat',
    'secretary', 'senate', 'senator', 'sheriff', 'state', 'superintendent', 'superior', 'supervisor',
    'supervisors', 'supreme', 'tax', 'township', 'treasurer', 'trustee', 'trustees', 'unified', 'united',
    'utility', 'village', 'ward', 'water',
    # Common measure subjects, which matter most when a single word is allowed to be a name
    'funding', 'hospital', 'housing', 'levy', 'library', 'parcel', 'park', 'parks', 'police', 'renewal',
    'road', 'roads', 'safety', 'sales', 'schools', 'sewer', 'streets', 'transit', 'transportation',
}
# Lowercase connector words that are common in office/measure names but rare in a person's name
NOT_A_PERSON_NAME_CONNECTOR_WORDS = {'and', 'for', 'in', 'of', 'on', 'the', 'to', '&'}
_first_name_gender_detector = None


def _get_first_name_gender_detector():
    # gender_guesser loads a ~40k name dictionary, so only build it once, and only when needed
    global _first_name_gender_detector
    if _first_name_gender_detector is None:
        import gender_guesser.detector as gender_guesser_detector
        _first_name_gender_detector = gender_guesser_detector.Detector(case_sensitive=False)
    return _first_name_gender_detector


def is_known_first_name(first_name):
    if not positive_value_exists(first_name):
        return False
    first_name = str(first_name).strip().strip('.').split('-')[0]
    if len(first_name) < 2:
        return False
    return _get_first_name_gender_detector().get_gender(first_name) != 'unknown'


def estimate_probability_text_is_a_person_name(text, require_two_plus_words=True):
    """
    Heuristic (not a trained model) estimate of how likely a free-text ballot item, like
    item_uncategorized_name, is a person's name as opposed to an office or measure name.
    Uses nameparser (https://github.com/derek73/python-nameparser) to split the text and
    gender_guesser's first-name dictionary to recognize first names.
    :param text:
    :param require_two_plus_words: If True, a single word ("Newsom", "Kamala") is never considered a person's
        name (always scores under 0.5). If False, a single word is scored as a possible first or last name.
    :return: float between 0.0 and 1.0
    """
    if text is None or callable(text):
        return 0.0
    text = ' '.join(str(text).split())
    if not text:
        return 0.0
    if any(character.isdigit() for character in text):
        # "Proposition 12", "District 5", "Measure 2026-A"
        return 0.02

    full_name_parsed = HumanName(text)
    name_without_title = ' '.join(part for part in [
        full_name_parsed.first, full_name_parsed.middle, full_name_parsed.last] if part)
    if not name_without_title:
        # Only a title, like "Governor" or "Judge"
        return 0.05

    words_lower = [word.strip('.,:;()"\'').lower() for word in name_without_title.split()]
    words_lower = [word for word in words_lower if word]
    if any(word in NOT_A_PERSON_NAME_CONNECTOR_WORDS for word in text.lower().split()):
        # "Mayor of Oakland", "Board of Supervisors"
        return 0.05

    is_single_word = len(words_lower) == 1
    if is_single_word and require_two_plus_words:
        return 0.1

    keyword_count = sum(1 for word in words_lower if word in NOT_A_PERSON_NAME_KEYWORDS)
    first_name_is_known = is_known_first_name(full_name_parsed.first)

    if is_single_word:
        # nameparser puts a lone word in "first", but it could just as easily be a last name ("Newsom"),
        #  which we have no dictionary for. So a lone word that isn't an office/measure word leans slightly
        #  toward a name, and a recognized first name leans further.
        single_word = words_lower[0]
        score = 1.1
        if keyword_count > 0:
            score -= 3.0
        if not all(character.isalpha() or character in "-'" for character in single_word):
            score -= 2.0  # "A&B", "Yes/No", etc.
        if first_name_is_known:
            score += 1.0
        if full_name_parsed.title or full_name_parsed.suffix:
            score += 0.5  # "Dr. Newsom", "Newsom Jr."
        return round(1.0 / (1.0 + exp(-(score - 1.0))), 3)

    score = 0.0
    if keyword_count > 0:
        # A last name can collide with a keyword ("Kevin Ward", "Mary Judge"), so a known first name softens it
        score -= 3.0 * keyword_count
        if first_name_is_known and len(words_lower) <= 3 and keyword_count == 1 \
                and words_lower[0] not in NOT_A_PERSON_NAME_KEYWORDS:
            score += 2.5
    if first_name_is_known:
        score += 2.0
    if full_name_parsed.first and full_name_parsed.last:
        score += 0.75
    if 2 <= len(words_lower) <= 4:
        score += 0.5
    else:
        score -= 1.5
    if full_name_parsed.title:
        score += 0.5
    if full_name_parsed.suffix or full_name_parsed.nickname:
        score += 1.0
    if full_name_parsed.middle and len(full_name_parsed.middle.strip('.')) == 1:
        score += 0.5  # Middle initial, like "John Q. Public"

    return round(1.0 / (1.0 + exp(-(score - 1.0))), 3)


def is_most_likely_a_person_name(text, require_two_plus_words=True):
    """
    :param text:
    :param require_two_plus_words: If True, a single word is never considered a person's name
    :return: True if there is a 50%+ chance (by our heuristic) that text is a person's name
    """
    return estimate_probability_text_is_a_person_name(text, require_two_plus_words=require_two_plus_words) >= 0.5


def add_period_to_middle_name_initial(name):
    modified_name = name.replace(' A ', ' A. ')
    modified_name = modified_name.replace(' B ', ' B. ')
    modified_name = modified_name.replace(' C ', ' C. ')
    modified_name = modified_name.replace(' D ', ' D. ')
    modified_name = modified_name.replace(' E ', ' E. ')
    modified_name = modified_name.replace(' F ', ' F. ')
    modified_name = modified_name.replace(' G ', ' G. ')
    modified_name = modified_name.replace(' H ', ' H. ')
    modified_name = modified_name.replace(' I ', ' I. ')
    modified_name = modified_name.replace(' J ', ' J. ')
    modified_name = modified_name.replace(' K ', ' K. ')
    modified_name = modified_name.replace(' L ', ' L. ')
    modified_name = modified_name.replace(' M ', ' M. ')
    modified_name = modified_name.replace(' N ', ' N. ')
    modified_name = modified_name.replace(' O ', ' O. ')
    modified_name = modified_name.replace(' P ', ' P. ')
    modified_name = modified_name.replace(' Q ', ' Q. ')
    modified_name = modified_name.replace(' R ', ' R. ')
    modified_name = modified_name.replace(' S ', ' S. ')
    modified_name = modified_name.replace(' T ', ' T. ')
    modified_name = modified_name.replace(' U ', ' U. ')
    modified_name = modified_name.replace(' V ', ' V. ')
    modified_name = modified_name.replace(' W ', ' W. ')
    modified_name = modified_name.replace(' X ', ' X. ')
    modified_name = modified_name.replace(' Y ', ' Y. ')
    modified_name = modified_name.replace(' Z ', ' Z. ')
    if len(name) != len(modified_name):
        name_changed = True
    else:
        name_changed = False
    results = {
        'status': "ADD_PERIOD_TO_MIDDLE_NAME_INITIAL ",
        'success': True,
        'incoming_name': name,
        'modified_name': modified_name,
        'name_changed': name_changed,
    }
    return results


def remove_middle_initial_from_name(name):
    modified_name = name
    uppercase_a_through_z = list(string.ascii_uppercase)
    for middle_initial in uppercase_a_through_z:
        modified_name = modified_name.replace(" {middle_initial} ".format(middle_initial=middle_initial), ' ')
        modified_name = modified_name.replace(" {middle_initial}. ".format(middle_initial=middle_initial), ' ')
    if len(name) != len(modified_name):
        name_changed = True
    else:
        name_changed = False
    results = {
        'status': "REMOVE_MIDDLE_INITIAL ",
        'success': True,
        'incoming_name': name,
        'modified_name': modified_name,
        'name_changed': name_changed,
    }
    return results


def remove_period_from_middle_name_initial(name):
    modified_name = name.replace(' A. ', ' A ')
    modified_name = modified_name.replace(' B. ', ' B ')
    modified_name = modified_name.replace(' C. ', ' C ')
    modified_name = modified_name.replace(' D. ', ' D ')
    modified_name = modified_name.replace(' E. ', ' E ')
    modified_name = modified_name.replace(' F. ', ' F ')
    modified_name = modified_name.replace(' G. ', ' G ')
    modified_name = modified_name.replace(' H. ', ' H ')
    modified_name = modified_name.replace(' I. ', ' I ')
    modified_name = modified_name.replace(' J. ', ' J ')
    modified_name = modified_name.replace(' K. ', ' K ')
    modified_name = modified_name.replace(' L. ', ' L ')
    modified_name = modified_name.replace(' M. ', ' M ')
    modified_name = modified_name.replace(' N. ', ' N ')
    modified_name = modified_name.replace(' O. ', ' O ')
    modified_name = modified_name.replace(' P. ', ' P ')
    modified_name = modified_name.replace(' Q. ', ' Q ')
    modified_name = modified_name.replace(' R. ', ' R ')
    modified_name = modified_name.replace(' S. ', ' S ')
    modified_name = modified_name.replace(' T. ', ' T ')
    modified_name = modified_name.replace(' U. ', ' U ')
    modified_name = modified_name.replace(' V. ', ' V ')
    modified_name = modified_name.replace(' W. ', ' W ')
    modified_name = modified_name.replace(' X. ', ' X ')
    modified_name = modified_name.replace(' Y. ', ' Y ')
    modified_name = modified_name.replace(' Z. ', ' Z ')
    if len(name) != len(modified_name):
        name_changed = True
    else:
        name_changed = False
    results = {
        'status': "REMOVE_PERIOD_FROM_MIDDLE_NAME_INITIAL ",
        'success': True,
        'incoming_name': name,
        'modified_name': modified_name,
        'name_changed': name_changed,
    }
    return results


def add_period_to_name_prefix_and_suffix(name):
    modified_name = name.replace(', JR', ' JR.')
    modified_name = modified_name.replace(' JR', ' JR.')
    modified_name = modified_name.replace(', Jr', ' Jr.')
    modified_name = modified_name.replace(' Jr', ' Jr.')
    modified_name = modified_name.replace(', SR', ' SR.')
    modified_name = modified_name.replace(' SR', ' SR.')
    modified_name = modified_name.replace(', Sr', ' Sr.')
    modified_name = modified_name.replace(' Sr', ' Sr.')
    if len(name) != len(modified_name):
        name_changed = True
    else:
        name_changed = False
    results = {
        'status': "ADD_PERIOD_TO_NAME_PREFIX_OR_SUFFIX ",
        'success': True,
        'incoming_name': name,
        'modified_name': modified_name,
        'name_changed': name_changed,
    }
    return results


def remove_period_from_name_prefix_and_suffix(name):
    modified_name = name.replace(', JR. ', '  JR')
    modified_name = modified_name.replace(' JR.', ' JR')
    modified_name = modified_name.replace(', Jr.', ' Jr')
    modified_name = modified_name.replace(' Jr.', ' Jr')
    modified_name = modified_name.replace(', SR.', ' SR')
    modified_name = modified_name.replace(' SR.', ' SR')
    modified_name = modified_name.replace(', Sr.', ' Sr')
    modified_name = modified_name.replace(' Sr.', ' Sr')
    if len(name) != len(modified_name):
        name_changed = True
    else:
        name_changed = False
    results = {
        'status': "REMOVE_PERIOD_FROM_NAME_PREFIX_OR_SUFFIX ",
        'success': True,
        'incoming_name': name,
        'modified_name': modified_name,
        'name_changed': name_changed,
    }
    return results
