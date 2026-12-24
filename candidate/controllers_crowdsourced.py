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
        candidate_crowdsourced=None,
        candidate_to_office_link_list_from_multiple_candidates=[],
        election_dict={},
        google_civic_election_id='',
        office_dict={},
        office_id=0,
        office_name='',
        office_we_vote_id=''):
    candidate_crowdsourced_dict = {}
    candidate_manager = CandidateManager()
    status = ""
    success = True
    if not hasattr(candidate_crowdsourced, 'politician_we_vote_id'):
        results = {
            'candidate_crowdsourced_dict':   candidate_crowdsourced_dict,
            'status':           status,
            'success':          success,
        }
        return results

    # This should match voter_ballot_items_retrieve_for_one_election_for_api (voterBallotItemsRetrieve)
    date_last_updated = ''
    if positive_value_exists(candidate_crowdsourced.date_last_updated):
        date_last_updated = candidate_crowdsourced.date_last_updated.strftime(DATE_FORMAT_YMD_HMS)  # '%Y-%m-%d %H:%M:%S'
    date_today_as_integer = get_current_date_as_integer()
    try:
        election_is_upcoming = True if positive_value_exists(candidate_crowdsourced.candidate_ultimate_election_date) and \
                                       candidate_crowdsourced.candidate_ultimate_election_date >= date_today_as_integer else False
    except Exception as e:
        election_is_upcoming = False
        status += f"ERROR_DETERMINING_ELECTION_IS_UPCOMING: {e} "
    candidate_crowdsourced_dict = {
        'ballot_guide_official_statement':  candidate_crowdsourced.ballot_guide_official_statement,
        'ballot_item_display_name':         candidate_crowdsourced.display_candidate_name(),
        'ballotpedia_candidate_id':         candidate_crowdsourced.ballotpedia_candidate_id,
        'ballotpedia_candidate_summary':    candidate_crowdsourced.ballotpedia_candidate_summary,
        'ballotpedia_candidate_url':        candidate_crowdsourced.ballotpedia_candidate_url,
        'ballotpedia_person_id':            candidate_crowdsourced.ballotpedia_person_id,
        'candidate_contact_form_url':       candidate_crowdsourced.candidate_contact_form_url,
        'candidate_email':                  candidate_crowdsourced.candidate_email,
        'candidate_phone':                  candidate_crowdsourced.candidate_phone,
        'candidate_photo_url_large':        candidate_crowdsourced.we_vote_hosted_profile_image_url_large
        if positive_value_exists(candidate_crowdsourced.we_vote_hosted_profile_image_url_large)
        else candidate_crowdsourced.candidate_photo_url(),
        'candidate_photo_url_medium':       candidate_crowdsourced.we_vote_hosted_profile_image_url_medium,
        'candidate_photo_url_tiny':         candidate_crowdsourced.we_vote_hosted_profile_image_url_tiny,
        'candidate_url':                    candidate_crowdsourced.candidate_url,
        'candidate_ultimate_election_date': candidate_crowdsourced.candidate_ultimate_election_date,
        'contest_office_id':                office_id if positive_value_exists(office_id)
        else candidate_crowdsourced.contest_office_id,  # Deprecate
        'contest_office_name':              office_name if positive_value_exists(office_name)
        else candidate_crowdsourced.contest_office_name,
        'contest_office_we_vote_id':        office_we_vote_id if positive_value_exists(office_we_vote_id)
        else candidate_crowdsourced.contest_office_we_vote_id,
        'election_is_upcoming':             election_is_upcoming,
        'facebook_url':                     candidate_crowdsourced.facebook_url,
        'google_civic_election_id':         google_civic_election_id
        if positive_value_exists(google_civic_election_id) else candidate_crowdsourced.google_civic_election_id,
        'id':                               candidate_crowdsourced.id,
        'instagram_followers_count':        candidate_crowdsourced.instagram_followers_count,
        'instagram_handle':                 candidate_crowdsourced.instagram_handle,
        'is_battleground_race':             candidate_crowdsourced.is_battleground_race
        if positive_value_exists(candidate_crowdsourced.is_battleground_race) else False,
        'is_claimed_profile':               candidate_crowdsourced.is_claimed_profile
        if positive_value_exists(candidate_crowdsourced.is_claimed_profile) else False,
        'kind_of_ballot_item':              CANDIDATE,
        'last_updated':                     date_last_updated,
        'linked_campaignx_we_vote_id':      candidate_crowdsourced.linked_campaignx_we_vote_id,
        'maplight_id':                      candidate_crowdsourced.maplight_id,
        'ocd_division_id':                  candidate_crowdsourced.ocd_division_id,
        'order_on_ballot':                  candidate_crowdsourced.order_on_ballot,
        'party':                            candidate_crowdsourced.political_party_display(),
        'politician_id':                    candidate_crowdsourced.politician_id,
        'politician_we_vote_id':            candidate_crowdsourced.politician_we_vote_id,
        'profile_image_background_color':   candidate_crowdsourced.profile_image_background_color,
        'seo_friendly_path':                candidate_crowdsourced.seo_friendly_path,
        'state_code':                       candidate_crowdsourced.state_code,
        'supporters_count':                 candidate_crowdsourced.supporters_count,
        'opposers_count':                   candidate_crowdsourced.opposers_count,
        'twitter_url':                      candidate_crowdsourced.twitter_url,
        'twitter_handle':                   candidate_crowdsourced.fetch_twitter_handle(),
        'twitter_description':              candidate_crowdsourced.twitter_description
        if positive_value_exists(candidate_crowdsourced.twitter_description) and
        len(candidate_crowdsourced.twitter_description) > 1 else '',
        'twitter_followers_count':          candidate_crowdsourced.twitter_followers_count,
        'youtube_url':                      candidate_crowdsourced.youtube_url,
        'we_vote_id':                       candidate_crowdsourced.we_vote_id,
        'withdrawn_from_election':          candidate_crowdsourced.withdrawn_from_election,
    }

    results = {
        'candidate_crowdsourced_dict':   candidate_crowdsourced_dict,
        'status':           status,
        'success':          success,
    }
    return results


def generate_candidate_crowdsourced_dict_list_from_candidate_crowdsourced_object_list(
        candidate_crowdsourced_object_list=[],
        office_id=0,
        office_we_vote_id=''):
    candidate_crowdsourced_dict_list = []
    candidate_list_manager = CandidateListManager()
    candidate_we_vote_id_list = []
    election_dict = {}
    election_id_list = []
    google_civic_election_id = 0
    office_dict = {}
    office_list_manager = ContestOfficeListManager()
    office_we_vote_id_list = []
    status = ""
    success = True
    for candidate_crowdsourced_object in candidate_crowdsourced_object_list:
        if hasattr(candidate_crowdsourced_object, 'we_vote_id'):
            candidate_we_vote_id_list.append(candidate_crowdsourced_object.we_vote_id)

    if len(candidate_we_vote_id_list) == 0:
        status += 'NO_CANDIDATES_PROVIDED_TO_GENERATE_CANDIDATE_DICT_LIST '
        success = False
        results = {
            'candidate_crowdsourced_dict_list': candidate_crowdsourced_dict_list,
            'google_civic_election_id': google_civic_election_id,
            'office_id': office_id,
            'status': status,
            'success': success,
        }
        return results

    # Get all the objects we need for generate_candidate_crowdsourced_dict_from_candidate_crowdsourced_object with two db queries
    #  instead of multiple queries
    list_results = candidate_list_manager.retrieve_candidate_to_office_link_list(
        candidate_we_vote_id_list=candidate_we_vote_id_list,
        read_only=True)
    candidate_to_office_link_list = list_results['candidate_to_office_link_list']
    for candidate_to_office_link in candidate_to_office_link_list:
        election_id_integer = convert_to_int(candidate_to_office_link.google_civic_election_id)
        if candidate_to_office_link.contest_office_we_vote_id not in office_we_vote_id_list:
            office_we_vote_id_list.append(candidate_to_office_link.contest_office_we_vote_id)
        if election_id_integer not in election_id_list:
            election_id_list.append(election_id_integer)
    if len(office_we_vote_id_list) > 0:
        results = office_list_manager.retrieve_office_list(
            retrieve_from_this_office_we_vote_id_list=office_we_vote_id_list,
            return_list_of_objects=True)
        if results['office_list_found']:
            office_list = results['office_list_objects']
            for one_office in office_list:
                if positive_value_exists(one_office.we_vote_id):
                    office_dict[one_office.we_vote_id] = one_office
    if len(election_id_list) > 0:
        election_manager = ElectionManager()
        election_results = election_manager.retrieve_elections_by_google_civic_election_id_list(
            google_civic_election_id_list=election_id_list)
        election_list = election_results['election_list']
        for one_election in election_list:
            election_id_integer = convert_to_int(one_election.google_civic_election_id)
            election_dict[election_id_integer] = one_election

    for candidate_crowdsourced_object in candidate_crowdsourced_object_list:
        # Capture the office_we_vote_id and google_civic_election_id, so we can return
        if not positive_value_exists(office_id) and candidate_crowdsourced_object.contest_office_id:
            office_id = candidate_crowdsourced_object.contest_office_id
        if not positive_value_exists(google_civic_election_id) and candidate_crowdsourced_object.google_civic_election_id:
            google_civic_election_id = candidate_crowdsourced_object.google_civic_election_id
        results = generate_candidate_crowdsourced_dict_from_candidate_crowdsourced_object(
            candidate=candidate_crowdsourced_object,
            candidate_to_office_link_list_from_multiple_candidates=candidate_to_office_link_list,
            election_dict=election_dict,
            office_dict=office_dict,
            office_id=office_id,
            office_we_vote_id=office_we_vote_id
        )
        status += results['status']
        if results['success']:
            candidate_crowdsourced_dict_list.append(results['candidate_crowdsourced_dict'])

    results = {
        'candidate_crowdsourced_dict_list':      candidate_crowdsourced_dict_list,
        'google_civic_election_id': google_civic_election_id,
        'office_id':                office_id,
        'status':                   status,
        'success':                  success,
    }
    return results
