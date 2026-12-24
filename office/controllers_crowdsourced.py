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
        candidate_crowdsourced_dict_list = []
        status += "CANDIDATE_CROWDSOURCED_DICT_LIST_MISSING "

    for office_crowdsourced in office_crowdsourced_list:
        one_office_dict = generate_office_crowdsourced_dict_from_office_crowdsourced_object(
            office_crowdsourced,
            candidate_crowdsourced_dict_list,
        )
        office_crowdsourced_dict_list.append(one_office_dict)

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
    if not positive_value_exists(office_crowdsourced):
        status += "OFFICE_CROWDSOURCED_MISSING "
        return {
            'office_crowdsourced_dict':         {},
            'office_crowdsourced_dict_found':   False,
            'status':                           status,
            'success':                          success,
        }

    office_crowdsourced_id = office_crowdsourced.id
    if positive_value_exists(candidate_crowdsourced_dict_list):
        # Put into a list all dicts in candidate_crowdsourced_dict_list which have office_crowdsourced_id that matches
        candidate_list = [candidate_dict for candidate_dict in candidate_crowdsourced_dict_list
                          if candidate_dict['office_crowdsourced_id'] == office_crowdsourced_id]
    else:
        status += "CANDIDATE_CROWDSOURCED_DICT_LIST_MISSING "

    # election_date_as_integer = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    # hide_from_others = models.BooleanField(default=False)
    # is_draft = models.BooleanField(default=True)
    # is_matched_to_office = models.BooleanField(default=False)
    # google_civic_election_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    # # The lat/long manually chosen by voter submitting this office
    # latitude = models.FloatField(default=None, null=True)
    # longitude = models.FloatField(default=None, null=True)
    # office_name = models.TextField(null=False, blank=False)
    # # Which ContestOffice has this been matched to?
    # office_we_vote_id = models.CharField(max_length=255, default=None, null=True, db_index=True)
    # state_code = models.CharField(max_length=2, null=True, db_index=True)
    # text_for_map_search = models.TextField(null=False, blank=False)
    # voter_latitude = models.FloatField(default=None, null=True)
    # voter_longitude = models.FloatField(default=None, null=True)
    # voter_we_vote_id_created = models.CharField(max_length=255, default=None, null=True, db_index=True)
    office_crowdsourced_dict = {
        'candidate_list':               candidate_list,
        'district_name':                get_field('district_name'),
        'ocd_division_id':              get_field('ocd_division_id'),
        'office_explanation_text':      office_explanation_text,
        'office_explanation_we_vote_id': get_field('office_explanation_we_vote_id'),
        'office_held_description':      get_field('office_held_description'),
        'office_held_facebook_url':     get_field('office_held_facebook_url'),
        'office_held_id':               get_field('id'),
        'office_held_name':             get_field('office_held_name'),
        'office_held_twitter_handle':   get_field('office_held_twitter_handle'),
        'office_held_url':              get_field('office_held_url'),
        'office_held_we_vote_id':       get_field('we_vote_id') or get_field('office_held_we_vote_id'),
        'primary_party':                primary_party,
        'race_office_level':            get_field('race_office_level'),
        'state_code':                   get_field('state_code'),
        'video_url_horizontal':         video_url_horizontal,
        'video_url_vertical':           video_url_vertical,
        'vote_usa_office_id':           get_field('vote_usa_office_id'),
        'we_vote_id':                   get_field('we_vote_id'),
    }
    return {
        'office_crowdsourced_dict':         office_crowdsourced_dict,
        'office_crowdsourced_dict_found':   False,
        'status':                           status,
        'success':                          success,
    }

