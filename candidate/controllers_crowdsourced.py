# candidate/controllers_crowdsourced.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-
import datetime as the_other_datetime
import json
import urllib.request
from socket import timeout

from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.utils.timezone import now
from django.contrib.postgres.search import TrigramSimilarity
import wevote_functions.admin
from apis_v1.views.views_extension import process_pdf_to_html
from ballot.models import CANDIDATE
from config.environment_variable_functions import get_environment_variable
from election.models import ElectionManager
from exception.models import handle_exception
from image.controllers import retrieve_all_images_for_one_candidate, cache_master_and_resized_image, \
    IMAGE_SOURCE_BALLOTPEDIA, \
    LINKEDIN, TWITTER, WIKIPEDIA, FACEBOOK
from import_export_vote_smart.controllers import retrieve_and_match_candidate_from_vote_smart, \
    retrieve_candidate_photo_from_vote_smart
from office.models import ContestOfficeListManager, ContestOfficeManager
from organization.models import ORGANIZATION_WEBSITES_TO_EXCLUDE_FROM_SCRAPER
from politician.models import Politician, PoliticianManager
from position.controllers import move_positions_to_another_candidate, update_all_position_details_from_candidate
from twitter.models import TwitterUserManager
from wevote_functions.functions import convert_to_int, convert_to_political_party_constant, \
    extract_instagram_handle_from_text_string, extract_twitter_handle_from_text_string, extract_website_from_url, \
    is_url_valid, normalize_facebook_for_comparison, normalize_sms_phone_number_for_voter_update, \
    positive_value_exists, process_request_from_master
from wevote_functions.functions_name import add_period_to_middle_name_initial, add_period_to_name_prefix_and_suffix, \
    MIDDLE_INITIAL_WITH_PERIOD_SUBSTRINGS, MIDDLE_INITIAL_WITHOUT_PERIOD_SUBSTRINGS, \
    remove_period_from_middle_name_initial, remove_period_from_name_prefix_and_suffix
from wevote_functions.functions_date import convert_date_to_we_vote_date_string, \
    convert_we_vote_date_string_to_date_as_integer, get_current_date_as_integer, get_current_year_as_integer, \
    DATE_FORMAT_YMD_HMS, DATE_FORMAT_YMD
from wevote_functions.utils import staticUserAgent
from wevote_functions.validate_email import validate_email
from .models import CandidateListManager, CandidateCampaign, CandidateManager, \
    CANDIDATE_UNIQUE_ATTRIBUTES_TO_BE_CLEARED, CANDIDATE_UNIQUE_IDENTIFIERS, \
    PROFILE_IMAGE_TYPE_BALLOTPEDIA, PROFILE_IMAGE_TYPE_FACEBOOK, PROFILE_IMAGE_TYPE_LINKEDIN, \
    PROFILE_IMAGE_TYPE_UNKNOWN, PROFILE_IMAGE_TYPE_WIKIPEDIA

logger = wevote_functions.admin.get_logger(__name__)


def generate_candidate_crowdsourced_dict_from_candidate_crowdsourced_object(
        candidate_crowdsourced):
    candidate_crowdsourced_dict = {}
    status = ""
    success = True
    if not hasattr(candidate_crowdsourced, 'politician_we_vote_id'):
        results = {
            'candidate_crowdsourced_dict':   candidate_crowdsourced_dict,
            'status':           status,
            'success':          success,
        }
        return results

    candidate_crowdsourced_dict = {
        'candidate_crowdsourced_id':        candidate_crowdsourced.id,
        'candidate_name':                   candidate_crowdsourced.candidate_name,
        'candidate_we_vote_id':             candidate_crowdsourced.candidate_we_vote_id,
        'hide_from_others':                 candidate_crowdsourced.hide_from_others,
        'is_draft':                         candidate_crowdsourced.is_draft
        if positive_value_exists(candidate_crowdsourced.is_draft) else False,
        'is_matched_to_candidate':          candidate_crowdsourced.is_matched_to_candidate
        if positive_value_exists(candidate_crowdsourced.is_matched_to_candidate) else False,
        'is_not_real_candidate':            candidate_crowdsourced.is_not_real_candidate
        if positive_value_exists(candidate_crowdsourced.is_not_real_candidate) else False,
        'political_party':                  candidate_crowdsourced.political_party_display(),
        'politician_we_vote_id':            candidate_crowdsourced.politician_we_vote_id,
        'state_code':                       candidate_crowdsourced.state_code,
        'ultimate_election_date':           candidate_crowdsourced.ultimate_election_date,
        'voter_latitude':                   candidate_crowdsourced.voter_latitude,
        'voter_longitude':                  candidate_crowdsourced.voter_longitude,
        'voter_we_vote_id_created':         candidate_crowdsourced.voter_we_vote_id_created,
    }
    if positive_value_exists(candidate_crowdsourced.candidate_we_vote_id):
        # Augment with candidate information?
        pass

    results = {
        'candidate_crowdsourced_dict':   candidate_crowdsourced_dict,
        'status':           status,
        'success':          success,
    }
    return results


def generate_candidate_crowdsourced_list_dict_from_candidate_crowdsourced_object_list(
        office_crowdsourced_object_list=None,
        candidate_crowdsourced_object_list=None,
        candidate_to_office_link_object_list=None):
    # Put candidate_crowdsourced objects into a dict with candidate_crowdsourced_id as key and candidate_crowdsourced_object as value
    candidate_crowdsourced_dict = {}
    candidate_crowdsourced_list_dict_by_office_crowdsourced_id = {}
    status = ""
    success = True

    if office_crowdsourced_object_list is None:
        office_crowdsourced_object_list = []
    if candidate_crowdsourced_object_list is None:
        candidate_crowdsourced_object_list = []
    if candidate_to_office_link_object_list is None:
        candidate_to_office_link_object_list = []

    for candidate_crowdsourced_object in candidate_crowdsourced_object_list:
        candidate_crowdsourced_dict[candidate_crowdsourced_object.id] = candidate_crowdsourced_object

    for office_crowdsourced in office_crowdsourced_object_list:
        # Reset for each office, so candidates from one office don't show up under another
        candidate_crowdsourced_id_list = []
        candidate_crowdsourced_list_for_this_office = []
        for candidate_to_office_link in candidate_to_office_link_object_list:
            if office_crowdsourced.id == candidate_to_office_link.office_crowdsourced_id:
                candidate_crowdsourced_id_list.append(candidate_to_office_link.candidate_crowdsourced_id)
        for candidate_crowdsourced_id in candidate_crowdsourced_id_list:
            if candidate_crowdsourced_id in candidate_crowdsourced_dict:
                candidate_crowdsourced = candidate_crowdsourced_dict[candidate_crowdsourced_id]
                candidate_results = \
                    generate_candidate_crowdsourced_dict_from_candidate_crowdsourced_object(candidate_crowdsourced)
                status += candidate_results['status']
                if candidate_results['success']:
                    candidate_crowdsourced_list_for_this_office.append(
                        candidate_results['candidate_crowdsourced_dict'])
        candidate_crowdsourced_list_dict_by_office_crowdsourced_id[office_crowdsourced.id] = \
            candidate_crowdsourced_list_for_this_office

    results = {
        'candidate_crowdsourced_dict_list': candidate_crowdsourced_list_dict_by_office_crowdsourced_id,
        'status':                   status,
        'success':                  success,
    }
    return results
