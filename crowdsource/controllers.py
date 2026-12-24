# crowdsource/controllers.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-
from datetime import datetime
import pytz

from django.db.models import Q
from config.environment_variable_functions import get_environment_variable
from django.db.models.functions import Length
from django.utils.timezone import localtime, now

from import_export_batches.controllers_data_cleaning import full_deduplication_for_next_state
from candidate.controllers_crowdsourced import generate_candidate_crowdsourced_dict_list_from_candidate_crowdsourced_object_list
from candidate.models import CandidateCrowdsourced, CandidateListManager
from election.controllers import retrieve_upcoming_election_id_list
from measure.models import MeasureCrowdsourced, ContestMeasureListManager
from office.controllers_crowdsourced import generate_office_crowdsourced_dict_list_from_office_crowdsourced_object_list
from office.models import ContestOfficeListManager, OfficeCrowdsourced
from politician.models import Politician, PoliticianManager
from representative.models import Representative, RepresentativeManager
import wevote_functions.admin
from wevote_functions.functions import convert_to_int, positive_value_exists
from wevote_functions.functions_name import is_most_likely_a_person_name
from wevote_functions.functions_date import convert_date_to_date_as_integer, \
    convert_we_vote_date_string_to_date_as_integer, \
    generate_localized_datetime_from_obj, get_current_date_as_integer, get_current_year_as_integer
from wevote_settings.models import WeVoteSetting, WeVoteSettingsManager
from .models import CrowdsourceAugmentation, CrowdsourceFlag

logger = wevote_functions.admin.get_logger(__name__)


def voter_ballot_item_crowdsourced_save_for_api(
        candidate_crowdsourced_id=None,
        candidate_name=None,
        candidate_we_vote_id=None,
        google_civic_election_id=None,
        is_draft=None,
        is_instant_search=None,
        item_uncategorized_name=None,
        measure_crowdsourced_id=None,
        measure_name=None,
        measure_we_vote_id=None,
        office_crowdsourced_id=None,
        office_name=None,
        office_we_vote_id=None,
        political_party=None,
        state_code=None,
        text_for_map_search=None,
        voter_we_vote_id=None,
):
    ballot_item_list = []
    candidate_we_vote_id_list = []
    existing_candidate = None
    existing_candidate_found = False
    existing_measure = None
    existing_measure_found = False
    existing_office = None
    existing_office_found = False
    item_saved = False
    measure_we_vote_id_list = []
    office_we_vote_id_list = []
    status = ""
    success = True

    results_dict = {  # instead of error_results
        'ballot_item_list': [],
        'google_civic_election_id': google_civic_election_id,
        'is_draft': is_draft,
        'is_instant_search': is_instant_search,
        'item_uncategorized_name': item_uncategorized_name,
        'state_code': state_code,
        'status': status,
        'success': success,
        'text_for_map_search': text_for_map_search,
    }

    # If an office_we_vote_id comes in, add that to the list so we can retrieve those objects
    if candidate_we_vote_id:
        if candidate_we_vote_id not in candidate_we_vote_id_list:
            candidate_we_vote_id_list.append(candidate_we_vote_id)
    if measure_we_vote_id:
        if measure_we_vote_id not in measure_we_vote_id_list:
            measure_we_vote_id_list.append(measure_we_vote_id)
    if office_we_vote_id:
        if office_we_vote_id not in office_we_vote_id_list:
            office_we_vote_id_list.append(office_we_vote_id)

    queryset = CandidateCrowdsourced.objects.all()
    queryset = queryset.filter(is_draft=True)
    queryset = queryset.filter(voter_we_vote_id_created=voter_we_vote_id)
    candidate_crowdsourced_list = list(queryset)

    queryset = MeasureCrowdsourced.objects.all()
    queryset = queryset.filter(is_draft=True)
    queryset = queryset.filter(voter_we_vote_id_created=voter_we_vote_id)
    measure_crowdsourced_list = list(queryset)

    queryset = OfficeCrowdsourced.objects.all()
    queryset = queryset.filter(is_draft=True)
    queryset = queryset.filter(voter_we_vote_id_created=voter_we_vote_id)
    office_crowdsourced_list = list(queryset)

    # Collect the we_vote_id values so we can augment the API response with more data
    for candidate_crowdsourced in candidate_crowdsourced_list:
        candidate_we_vote_id_list.append(candidate_crowdsourced.candidate_we_vote_id)
    for measure_crowdsourced in measure_crowdsourced_list:
        measure_we_vote_id_list.append(measure_crowdsourced.measure_we_vote_id)
    for office_crowdsourced in office_crowdsourced_list:
        office_we_vote_id_list.append(office_crowdsourced.office_we_vote_id)

    # Retrieve all CandidateCampaign objects
    candidate_list_manager = CandidateListManager()
    candidate_results = candidate_list_manager.retrieve_candidate_list(
        candidate_we_vote_id_list=candidate_we_vote_id_list)
    candidate_list = candidate_results['candidate_list']
    # If candidate_list create a dict with the key being the we_vote_id and the value being the CandidateCampaign object
    candidate_objects_dict = {}
    for candidate in candidate_list:
        candidate_objects_dict[candidate.we_vote_id] = candidate

    # Retrieve all ContestMeasure objects
    measure_list_manager = ContestMeasureListManager()
    measure_results = measure_list_manager.retrieve_measure_list(
        measure_we_vote_id_list=measure_we_vote_id_list)
    measure_list = measure_results['measure_list_objects']
    # If measure_list create a dict with the key being the we_vote_id and the value being the CandidateCampaign object
    measure_objects_dict = {}
    for measure in measure_list:
        measure_objects_dict[measure.we_vote_id] = measure

    # Retrieve all ContestOffices
    office_list_manager = ContestOfficeListManager()
    office_results = office_list_manager.retrieve_office_list(
        retrieve_from_this_office_we_vote_id_list=office_we_vote_id_list)
    office_list = office_results['office_list_objects']
    # If office_list create a dict with the key being the we_vote_id and the value being the CandidateCampaign object
    office_objects_dict = {}
    for office in office_list:
        office_objects_dict[office.we_vote_id] = office

    # ###############################################################
    # Process incoming variables to save
    create_office_crowdsourced = False
    existing_office_retrieve_failed = False
    office_already_exists = False
    office_parent_found = False
    if positive_value_exists(office_we_vote_id):
        # If here, most likely we are saving:
        # a CandidateCrowdsourced and OfficesCrowdsourcedForLocation
        # Or OfficesFollowedByVoter
        # Return CandidateCrowdsourced which are organized under existing ContestOffice
        # if results['success']:
        #   office_parent_found = True
        # else:
        #     existing_office_retrieve_failed = True
        pass
    elif positive_value_exists(office_name):
        create_office_crowdsourced = True
        pass

    if create_office_crowdsourced:
        office_parent_found = True
        pass

    create_candidate_crowdsourced = False
    if office_parent_found:
        if positive_value_exists(candidate_we_vote_id):
            # If here, most likely we are saving:
            # CandidateCrowdsourced
            # if not results['success']:
            #     existing_candidate_retrieve_failed = True
            pass
        elif positive_value_exists(candidate_name):
            create_candidate_crowdsourced = True
            pass
    else:
        status += "CANNOT_CREATE_CANDIDATE_CROWDSOURCED_OFFICE_PARENT_NOT_FOUND "

    if create_candidate_crowdsourced:
        item_saved = True
        pass

    # ###############################################################
    # Now prepare the crowdsourced ballot items for the API return
    candidate_crowdsourced_dict_list = []
    if len(office_crowdsourced_list) > 0:
        candidate_results = generate_candidate_crowdsourced_dict_list_from_candidate_crowdsourced_object_list(
            office_crowdsourced_list, candidate_crowdsourced_list)
        candidate_crowdsourced_dict_list = candidate_results['candidate_crowdsourced_dict_list']
        status += candidate_results['status']

    office_crowdsourced_dict_list = []
    if len(office_crowdsourced_list) > 0:
        office_results = generate_office_crowdsourced_dict_list_from_office_crowdsourced_object_list(
            office_crowdsourced_list, candidate_crowdsourced_dict_list)
        office_crowdsourced_dict_list = office_results['office_crowdsourced_dict_list']
        status += office_results['status']

    # If the new crowdsourced ballot item is successfully saved, don't pass back the incoming variables,
    #  but instead return the ballot_item_list of draft items
    if item_saved:
        status += "CROWDSOURCED_BALLOT_ITEM_SAVED "
        results_dict['google_civic_election_id'] = google_civic_election_id
        # results_dict['is_draft'] = False
        # results_dict['is_instant_search'] = False
        # results_dict['text_for_map_search'] = ''

    results_dict['ballot_item_list'] = office_crowdsourced_dict_list
    results_dict['status'] = status
    return results_dict


def voter_ballot_item_crowdsourced_search_for_api(
        # candidate_crowdsourced_id=None,
        candidate_name=None,
        # candidate_we_vote_id=None,
        google_civic_election_id=None,
        item_uncategorized_name=None,
        measure_name=None,
        # measure_we_vote_id=None,
        # office_crowdsourced_id=None,
        office_name=None,
        # office_we_vote_id=None,
        political_party=None,
        state_code=None,
        text_for_map_search=None,
        voter_we_vote_id=None,
):
    candidate_list = []
    candidate_search_name = None
    contest_office_list = []
    item_is_most_likely_a_person_name = False
    measure_list = []
    measure_search_name = None
    office_search_name = None
    status = ""
    success = True

    results_dict = {  # instead of error_results
        'candidate_name': candidate_name,
        'google_civic_election_id': google_civic_election_id,
        'item_uncategorized_name': item_uncategorized_name,
        'measure_name': measure_name,
        'office_name': office_name,
        'possible_candidate_list': [],
        'possible_measure_list': [],
        'possible_office_list': [],
        'state_code': state_code,
        'status': status,
        'success': success,
        'text_for_map_search': text_for_map_search,
    }

    if positive_value_exists(candidate_name):
        candidate_search_name = candidate_name
    if positive_value_exists(office_name):
        office_search_name = office_name
    elif positive_value_exists(measure_name):
        measure_search_name = measure_name
    elif positive_value_exists(item_uncategorized_name):
        if positive_value_exists(item_uncategorized_name):
            item_is_most_likely_a_person_name = is_most_likely_a_person_name(item_uncategorized_name, False)
        if item_is_most_likely_a_person_name:
            candidate_search_name = item_uncategorized_name
        else:
            measure_search_name = item_uncategorized_name
            office_search_name = item_uncategorized_name

    if positive_value_exists(google_civic_election_id):
        # Search candidates who were in one election
        google_civic_election_id_list = [google_civic_election_id]
    else:
        google_civic_election_id_list = retrieve_upcoming_election_id_list(
            state_code,
            require_include_in_list_for_voters=False)

    status += "MOST_LIKELY_PERSON: " + str(item_is_most_likely_a_person_name) + " "
    if positive_value_exists(candidate_search_name):
        # Start with search for elected positions they've already held
        representative_manager = RepresentativeManager()
        results = representative_manager.retrieve_representatives_from_non_unique_identifiers(
            state_code=state_code,
            representative_name=item_uncategorized_name,
        )
        status += results['status']
        if results['success']:
            representative_list = results['representative_list']
            results_dict['representative_list'] = representative_list

        candidate_list_manager = CandidateListManager()
        results = candidate_list_manager.search_candidates_in_specific_elections(
            search_string=candidate_search_name,
            state_code=state_code,
            google_civic_election_id_list=google_civic_election_id_list,
        )
        status += results['status']
        if results['success']:
            candidate_list = results['candidate_list']

    if positive_value_exists(measure_search_name):
        # Look for measure in upcoming election
        # Retrieve all ContestMeasure objects
        measure_list_manager = ContestMeasureListManager()
        measure_results = measure_list_manager.search_measures_in_specific_elections(
            google_civic_election_id_list=google_civic_election_id_list,
            search_string=measure_search_name,
            state_code=state_code,
        )
        if measure_results['measure_list_found']:
            measure_list = measure_results['measure_list']

    if positive_value_exists(office_search_name):
        # Look for office in upcoming election
        contest_office_list_manager = ContestOfficeListManager()
        results = contest_office_list_manager.retrieve_contest_offices_from_non_unique_identifiers(
            contest_office_name=office_search_name,
            google_civic_election_id=google_civic_election_id,
            incoming_state_code=state_code,
        )
        if results['contest_office_list_found']:
            contest_office_list = results['contest_office_list']

        # Look for OfficeHeld entry
        pass

    if candidate_list:
        # Loop through candidate_list and make a list of dicts with the name of the candidate and party
        possible_candidate_list = []
        for candidate in candidate_list:
            possible_candidate_list.append({
                'candidate_name': candidate.candidate_name,
                'candidate_we_vote_id': candidate.we_vote_id,
                'is_candidate': True,
                'item_name': candidate.candidate_name,
                'office_name': '',
                'office_we_vote_id': '',
                'political_party': candidate.party,
                'politician_we_vote_id': candidate.politician_we_vote_id,
            })

        results_dict['possible_candidate_list'] = possible_candidate_list

    if measure_list:
        possible_measure_list = []
        for measure in measure_list:
            possible_measure_list.append({
                'is_measure': True,
                'item_name': measure.measure_title,
                'measure_name': measure.measure_title,
                'measure_we_vote_id': measure.we_vote_id,
            })
        results_dict['possible_measure_list'] = possible_measure_list

    if contest_office_list:
        possible_office_list = []
        for office in contest_office_list:
            possible_office_list.append({
                'is_office': True,
                'item_name': office.office_name,
                'office_name': office.office_name,
                'office_we_vote_id': office.we_vote_id,
            })
        results_dict['possible_office_list'] = possible_office_list

    results_dict['status'] = status
    return results_dict
