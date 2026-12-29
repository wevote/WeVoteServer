# office/controllers_crowdsourced.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-

from datetime import datetime
from config.environment_variable_functions import get_environment_variable
from office_held.models import OfficeHeldManager
from wevote_functions.functions import candidate_party_display, positive_value_exists, process_request_from_master, \
    convert_to_int


def generate_office_crowdsourced_dict_list_from_office_crowdsourced_object_list(
        office_crowdsourced_list=None,
        candidate_crowdsourced_dict_list=None,
):
    office_crowdsourced_dict_list = []
    status = ''
    success = True
    if not positive_value_exists(office_crowdsourced_list):
        office_crowdsourced_list = []
        status += "OFFICE_CROWDSOURCED_LIST_MISSING "
        success = False

    if not positive_value_exists(candidate_crowdsourced_dict_list):
        candidate_crowdsourced_dict_list = {}
        status += "CANDIDATE_CROWDSOURCED_DICT_LIST_MISSING "

    for office_crowdsourced in office_crowdsourced_list:
        results = generate_office_crowdsourced_dict_from_office_crowdsourced_object(
            office_crowdsourced,
            candidate_crowdsourced_dict_list,
        )
        status += results['status']
        if results['office_crowdsourced_dict_found']:
            office_crowdsourced_dict_list.append(results['office_crowdsourced_dict'])

    results = {
        'office_crowdsourced_dict_list':    office_crowdsourced_dict_list,
        'status':                   status,
        'success':                  success,
    }
    return results


def generate_office_crowdsourced_dict_from_office_crowdsourced_object(
        office_crowdsourced=None,
        candidate_crowdsourced_dict_list=None,
):
    candidate_list = []
    success = True
    status = ""
    if office_crowdsourced is None:  # positive_value_exists returns False for model objects
        status += "OFFICE_CROWDSOURCED_MISSING "
        return {
            'office_crowdsourced_dict':         {},
            'office_crowdsourced_dict_found':   False,
            'status':                           status,
            'success':                          success,
        }

    office_crowdsourced_id = office_crowdsourced.id
    if positive_value_exists(candidate_crowdsourced_dict_list):
        # candidate_crowdsourced_dict_list is a dict: key is office_crowdsourced_id, value is that office's candidate list
        candidate_list = candidate_crowdsourced_dict_list.get(office_crowdsourced_id, [])
    else:
        status += "CANDIDATE_CROWDSOURCED_DICT_LIST_MISSING "

    office_crowdsourced_dict = {
        'candidate_list':               candidate_list,
        'election_date_as_integer':     office_crowdsourced.election_date_as_integer,
        'google_civic_election_id':     office_crowdsourced.google_civic_election_id,
        'hide_from_others':             office_crowdsourced.hide_from_others,
        'is_draft':                     office_crowdsourced.is_draft,
        'is_matched_to_office':         office_crowdsourced.is_matched_to_office,
        'latitude':                     office_crowdsourced.latitude,
        'longitude':                    office_crowdsourced.longitude,
        'office_crowdsourced_id':       office_crowdsourced_id,
        'office_name':                  office_crowdsourced.office_name,
        'office_we_vote_id':            office_crowdsourced.office_we_vote_id,
        'state_code':                   office_crowdsourced.state_code,
        'text_for_map_search':          office_crowdsourced.text_for_map_search,
    }
    return {
        'office_crowdsourced_dict':         office_crowdsourced_dict,
        'office_crowdsourced_dict_found':   True,
        'status':                           status,
        'success':                          success,
    }

