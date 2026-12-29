# apis_v1/views/views_voter_crowdsourced.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-

import json

from django.http import HttpResponse

import wevote_functions.admin
from ballot.controllers import voter_ballot_items_retrieve_for_api
from config.environment_variable_functions import get_environment_variable
from crowdsource.controllers import voter_ballot_item_crowdsourced_save_for_api, \
    voter_ballot_item_crowdsourced_search_for_api
from voter.models import fetch_voter_we_vote_id_from_voter_device_link
from wevote_functions.functions import convert_to_int, generate_random_string, \
    get_maximum_number_to_retrieve_from_request, \
    get_voter_device_id, is_voter_device_id_valid, positive_value_exists, normalize_sms_phone_number_for_voter_update
from wevote_functions.functions_name import extract_first_name_from_full_name, extract_last_name_from_full_name
from wevote_functions.functions_date import DATE_FORMAT_YMD_HMS

logger = wevote_functions.admin.get_logger(__name__)

WE_VOTE_SERVER_ROOT_URL = get_environment_variable("WE_VOTE_SERVER_ROOT_URL")
MANAGEMENT_API_KEY = get_environment_variable("MANAGEMENT_API_KEY", no_exception=True)


def voter_ballot_item_crowdsourced_save_view(request):  # voterBallotItemCrowdsourcedSave
    """
    Allow any signed-in voter to save a single new/draft ballot item. (i.e., Crowdsourced)
    :param request:
    :return:
    """
    voter_device_id = get_voter_device_id(request)  # We standardize how we take in the voter_device_id
    voter_we_vote_id = fetch_voter_we_vote_id_from_voter_device_link(voter_device_id)
    if not positive_value_exists(voter_we_vote_id):
        status = 'FAILED voter_ballot_item_crowdsourced_save_view VOTER_WE_VOTE_ID_COULD_NOT_BE_FETCHED'
        json_data = {
            'status': status,
            'success': False,
        }
        return HttpResponse(json.dumps(json_data), content_type='application/json')

    candidate_crowdsourced_id = convert_to_int(request.GET.get('candidate_crowdsourced_id', 0))
    candidate_name = request.GET.get('candidate_name', '')
    candidate_we_vote_id = request.GET.get('candidate_we_vote_id', '')
    delete_item = positive_value_exists(request.GET.get('delete_item', False))
    google_civic_election_id = convert_to_int(request.GET.get('google_civic_election_id', 0))
    is_draft = positive_value_exists(request.GET.get('is_draft', True))
    is_instant_search = positive_value_exists(request.GET.get('is_instant_search', False))
    item_uncategorized_name = request.GET.get('item_uncategorized_name', '')
    measure_we_vote_id = request.GET.get('measure_we_vote_id', '')
    office_crowdsourced_id = convert_to_int(request.GET.get('office_crowdsourced_id', 0))
    office_name = request.GET.get('office_name', '')
    office_we_vote_id = request.GET.get('office_we_vote_id', '')
    political_party = request.GET.get('political_party', '')
    state_code = request.GET.get('state_code', '')
    text_for_map_search = request.GET.get('text_for_map_search', '')

    json_data = voter_ballot_item_crowdsourced_save_for_api(
        candidate_crowdsourced_id=candidate_crowdsourced_id,
        candidate_name=candidate_name,
        candidate_we_vote_id=candidate_we_vote_id,
        delete_item=delete_item,
        google_civic_election_id=google_civic_election_id,
        is_draft=is_draft,
        is_instant_search=is_instant_search,
        item_uncategorized_name=item_uncategorized_name,
        measure_we_vote_id=measure_we_vote_id,
        office_crowdsourced_id=office_crowdsourced_id,
        office_name=office_name,
        office_we_vote_id=office_we_vote_id,
        political_party=political_party,
        state_code=state_code,
        text_for_map_search=text_for_map_search,
        voter_we_vote_id=voter_we_vote_id,
    )

    return HttpResponse(json.dumps(json_data), content_type='application/json')


def voter_ballot_item_crowdsourced_search_view(request):  # voterBallotItemCrowdsourcedSearch
    """
    When a voter is preparing to save a single new/draft ballot item, (i.e., Crowdsourced)
    this API helps see what data already exists for a ballot item.
    :param request:
    :return:
    """
    voter_device_id = get_voter_device_id(request)  # We standardize how we take in the voter_device_id
    voter_we_vote_id = fetch_voter_we_vote_id_from_voter_device_link(voter_device_id)
    if not positive_value_exists(voter_we_vote_id):
        status = 'FAILED voter_ballot_item_crowdsourced_search_view VOTER_WE_VOTE_ID_COULD_NOT_BE_FETCHED'
        json_data = {
            'status': status,
            'success': False,
        }
        return HttpResponse(json.dumps(json_data), content_type='application/json')

    # candidate_crowdsourced_id = convert_to_int(request.GET.get('candidate_crowdsourced_id', 0))
    candidate_name = request.GET.get('candidate_name', '')
    candidate_we_vote_id = request.GET.get('candidate_we_vote_id', '')
    google_civic_election_id = convert_to_int(request.GET.get('google_civic_election_id', 0))
    item_uncategorized_name = request.GET.get('item_uncategorized_name', '')
    measure_name = request.GET.get('measure_name', '')
    measure_we_vote_id = request.GET.get('measure_we_vote_id', '')
    # office_crowdsourced_id = convert_to_int(request.GET.get('office_crowdsourced_id', 0))
    office_name = request.GET.get('office_name', '')
    office_we_vote_id = request.GET.get('office_we_vote_id', '')
    political_party = request.GET.get('political_party', '')
    state_code = request.GET.get('state_code', '')
    text_for_map_search = request.GET.get('text_for_map_search', '')

    json_data = voter_ballot_item_crowdsourced_search_for_api(
        # candidate_crowdsourced_id=candidate_crowdsourced_id,
        candidate_name=candidate_name,
        # candidate_we_vote_id=candidate_we_vote_id,
        google_civic_election_id=google_civic_election_id,
        item_uncategorized_name=item_uncategorized_name,
        measure_name=measure_name,
        # measure_we_vote_id=measure_we_vote_id,
        # office_crowdsourced_id=office_crowdsourced_id,
        office_name=office_name,
        # office_we_vote_id=office_we_vote_id,
        political_party=political_party,
        state_code=state_code,
        text_for_map_search=text_for_map_search,
        voter_we_vote_id=voter_we_vote_id,
    )

    return HttpResponse(json.dumps(json_data), content_type='application/json')


def voter_ballot_items_crowdsourced_view(request):  # voterBallotItemsCrowdsourced
    """
    Items that have been added (crowdsourced) by other voters and visible to a specific location.
    This API doesn't include items followed by one voter, those are in voterBallotItemsFollowed.
    :param request:
    :return:
    """
    voter_device_id = get_voter_device_id(request)  # We standardize how we take in the voter_device_id
    # If passed in, we want to look at
    google_civic_election_id = convert_to_int(request.GET.get('google_civic_election_id', 0))
    ballot_returned_we_vote_id = request.GET.get('ballot_returned_we_vote_id', '')
    ballot_location_shortcut = request.GET.get('ballot_location_shortcut', '')

    use_test_election = positive_value_exists(request.GET.get('use_test_election', False))

    if use_test_election:
        google_civic_election_id = 2000  # The Google Civic test election

    json_data = voter_ballot_items_retrieve_for_api(voter_device_id, google_civic_election_id,
                                                    ballot_returned_we_vote_id, ballot_location_shortcut)

    return HttpResponse(json.dumps(json_data), content_type='application/json')


def voter_ballot_items_followed_view(request):  # voterBallotItemsFollowed
    """
    Items that have been followed by one voter.
    :param request:
    :return:
    """
    voter_device_id = get_voter_device_id(request)  # We standardize how we take in the voter_device_id
    # If passed in, we want to look at
    google_civic_election_id = convert_to_int(request.GET.get('google_civic_election_id', 0))
    ballot_returned_we_vote_id = request.GET.get('ballot_returned_we_vote_id', '')
    ballot_location_shortcut = request.GET.get('ballot_location_shortcut', '')

    use_test_election = positive_value_exists(request.GET.get('use_test_election', False))

    if use_test_election:
        google_civic_election_id = 2000  # The Google Civic test election

    json_data = voter_ballot_items_retrieve_for_api(voter_device_id, google_civic_election_id,
                                                    ballot_returned_we_vote_id, ballot_location_shortcut)

    return HttpResponse(json.dumps(json_data), content_type='application/json')


def voter_flag_save_view(request):  # voterFlagSave
    """

    :param request:
    :return:
    """
    voter_device_id = get_voter_device_id(request)  # We standardize how we take in the voter_device_id
    # If passed in, we want to look at
    google_civic_election_id = convert_to_int(request.GET.get('google_civic_election_id', 0))
    ballot_returned_we_vote_id = request.GET.get('ballot_returned_we_vote_id', '')
    ballot_location_shortcut = request.GET.get('ballot_location_shortcut', '')

    use_test_election = positive_value_exists(request.GET.get('use_test_election', False))

    if use_test_election:
        google_civic_election_id = 2000  # The Google Civic test election

    json_data = voter_ballot_items_retrieve_for_api(voter_device_id, google_civic_election_id,
                                                    ballot_returned_we_vote_id, ballot_location_shortcut)

    return HttpResponse(json.dumps(json_data), content_type='application/json')
