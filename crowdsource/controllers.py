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
from candidate.controllers_crowdsourced import generate_candidate_crowdsourced_list_dict_from_candidate_crowdsourced_object_list
from candidate.models import CandidateCrowdsourced, CandidateListManager, CandidateToOfficeLinkCrowdsourced
from election.controllers import retrieve_upcoming_election_id_list
from measure.models import MeasureCrowdsourced, ContestMeasureListManager
from office.controllers_crowdsourced import generate_office_crowdsourced_dict_list_from_office_crowdsourced_object_list
from office.models import ContestOfficeListManager, OfficeCrowdsourced
from politician.models import Politician, PoliticianManager
from representative.models import Representative, RepresentativeManager
import wevote_functions.admin
from wevote_functions.functions import convert_to_int, positive_value_exists
from wevote_functions.functions_name import is_most_likely_a_measure_name, is_most_likely_an_office_name, \
    is_most_likely_a_person_name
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
        delete_item=None,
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
    missing_required_variable = False
    office_we_vote_id_list = []
    status = ""
    success = True

    results_dict = {  # instead of error_results
        'ballot_item_list': [],
        'delete_item': delete_item,
        'google_civic_election_id': google_civic_election_id,
        'is_draft': is_draft,
        'is_instant_search': is_instant_search,
        'item_uncategorized_name': item_uncategorized_name,
        'state_code': state_code,
        'status': status,
        'success': success,
        'text_for_map_search': text_for_map_search,
    }
    incoming_candidate_data = candidate_crowdsourced_id or candidate_name or candidate_we_vote_id
    incoming_office_data = office_crowdsourced_id or office_name or office_we_vote_id
    incoming_candidate_office_data = incoming_candidate_data and incoming_office_data
    incoming_measure_data = measure_crowdsourced_id or measure_name or measure_we_vote_id

    if not incoming_candidate_office_data and not incoming_measure_data:
        missing_required_variable = True
        status += "MISSING_CANDIDATE_OFFICE_AND_MEASURE_DATA "

    if not positive_value_exists(google_civic_election_id):
        missing_required_variable = True
        status += "MISSING_ELECTION "

    if not positive_value_exists(state_code):
        missing_required_variable = True
        status += "MISSING_STATE_CODE "

    if incoming_candidate_office_data and not missing_required_variable:
        # If an office_we_vote_id comes in, add that to the list so we can retrieve those objects
        if positive_value_exists(candidate_we_vote_id):
            if candidate_we_vote_id not in candidate_we_vote_id_list:
                candidate_we_vote_id_list.append(candidate_we_vote_id)
        if office_we_vote_id:
            if office_we_vote_id not in office_we_vote_id_list:
                office_we_vote_id_list.append(office_we_vote_id)

    if incoming_measure_data and not missing_required_variable:
        if positive_value_exists(measure_we_vote_id):
            if measure_we_vote_id not in measure_we_vote_id_list:
                measure_we_vote_id_list.append(measure_we_vote_id)

    # Delete items still in draft
    if positive_value_exists(delete_item):
        if positive_value_exists(candidate_crowdsourced_id):
            crowdsourced_list = CandidateCrowdsourced.objects.all()
            crowdsourced_list = crowdsourced_list.filter(is_draft=True)
            crowdsourced_list = crowdsourced_list.filter(voter_we_vote_id_created=voter_we_vote_id)
            crowdsourced_list = crowdsourced_list.filter(id=candidate_crowdsourced_id)
            deleted_count, _ = crowdsourced_list.delete()
            candidate_deleted = deleted_count > 0
            if candidate_deleted:
                status += "CANDIDATE_DELETE_SUCCESSFUL "
                # Now delete the link(s)
                link_list = CandidateToOfficeLinkCrowdsourced.objects.all()
                link_list = link_list.filter(candidate_crowdsourced_id=candidate_crowdsourced_id)
                link_deleted_count, _ = link_list.delete()
                candidate_to_office_link_deleted = link_deleted_count > 0
                if candidate_to_office_link_deleted:
                    status += "CANDIDATE_TO_OFFICE_LINK_DELETE_FROM_CANDIDATE_SUCCESSFUL "
                else:
                    status += "CANDIDATE_TO_OFFICE_LINK_FROM_CANDIDATE_NOT_FOUND "
                # We don't want to link the OfficeCrowdsourced entries this candidate was linked to
            else:
                status += "CANDIDATE_DELETE_FAILED "
        if positive_value_exists(measure_crowdsourced_id):
            crowdsourced_list = MeasureCrowdsourced.objects.all()
            crowdsourced_list = crowdsourced_list.filter(is_draft=True)
            crowdsourced_list = crowdsourced_list.filter(voter_we_vote_id_created=voter_we_vote_id)
            crowdsourced_list = crowdsourced_list.filter(id=measure_crowdsourced_id)
            deleted_count, _ = crowdsourced_list.delete()
            measure_deleted = deleted_count > 0
            if measure_deleted:
                status += "MEASURE_DELETE_SUCCESSFUL "
            else:
                status += "MEASURE_DELETE_FAILED "
        if positive_value_exists(office_crowdsourced_id):
            crowdsourced_list = OfficeCrowdsourced.objects.all()
            crowdsourced_list = crowdsourced_list.filter(is_draft=True)
            crowdsourced_list = crowdsourced_list.filter(voter_we_vote_id_created=voter_we_vote_id)
            crowdsourced_list = crowdsourced_list.filter(id=office_crowdsourced_id)
            deleted_count, _ = crowdsourced_list.delete()
            office_deleted = deleted_count > 0
            if office_deleted:
                status += "OFFICE_DELETE_SUCCESSFUL "
                # Find the candidate_crowdsourced_id values linked to this office so can delete those candidate entries
                link_queryset = CandidateToOfficeLinkCrowdsourced.objects.all()
                link_queryset = link_queryset.filter(office_crowdsourced_id=office_crowdsourced_id)
                linked_candidate_crowdsourced_id_list = \
                    list(link_queryset.values_list('candidate_crowdsourced_id', flat=True))

                # Now delete the link(s)
                link_deleted_count, _ = link_queryset.delete()
                candidate_to_office_link_deleted = link_deleted_count > 0
                if candidate_to_office_link_deleted:
                    status += "CANDIDATE_TO_OFFICE_LINK_DELETE_FROM_OFFICE_SUCCESSFUL "
                else:
                    status += "CANDIDATE_TO_OFFICE_LINK_FROM_OFFICE_NOT_FOUND "

                # Now delete this voter's draft candidates, except any still linked to another office
                still_linked_id_list = list(CandidateToOfficeLinkCrowdsourced.objects.filter(
                    candidate_crowdsourced_id__in=linked_candidate_crowdsourced_id_list,
                ).values_list('candidate_crowdsourced_id', flat=True))
                candidate_queryset = CandidateCrowdsourced.objects.all()
                candidate_queryset = candidate_queryset.filter(is_draft=True)
                candidate_queryset = candidate_queryset.filter(voter_we_vote_id_created=voter_we_vote_id)
                candidate_queryset = candidate_queryset.filter(id__in=linked_candidate_crowdsourced_id_list)
                candidate_queryset = candidate_queryset.exclude(id__in=still_linked_id_list)
                linked_candidate_deleted_count, _ = candidate_queryset.delete()
                linked_candidate_deleted = linked_candidate_deleted_count > 0
                if linked_candidate_deleted:
                    status += "CANDIDATES_LINKED_TO_OFFICE_DELETED: " + str(linked_candidate_deleted_count) + " "
            else:
                status += "OFFICE_DELETE_FAILED "

    # Do we need to retrieve these here, or can we move this to the end?
    queryset = OfficeCrowdsourced.objects.all()
    queryset = queryset.filter(is_draft=True)
    queryset = queryset.filter(voter_we_vote_id_created=voter_we_vote_id)
    office_crowdsourced_list = list(queryset)
    office_crowdsourced_id_list = [office_crowdsourced.id for office_crowdsourced in office_crowdsourced_list]

    queryset = CandidateCrowdsourced.objects.all()
    queryset = queryset.filter(is_draft=True)
    queryset = queryset.filter(voter_we_vote_id_created=voter_we_vote_id)
    candidate_crowdsourced_list = list(queryset)
    candidate_crowdsourced_id_list = [candidate_crowdsourced.id for candidate_crowdsourced in candidate_crowdsourced_list]

    queryset = CandidateToOfficeLinkCrowdsourced.objects.all()
    queryset = queryset.filter(
        Q(candidate_crowdsourced_id__in=candidate_crowdsourced_id_list) |
        Q(office_crowdsourced_id__in=office_crowdsourced_id_list)
    )
    candidate_to_office_link_list = list(queryset)

    queryset = MeasureCrowdsourced.objects.all()
    queryset = queryset.filter(is_draft=True)
    queryset = queryset.filter(voter_we_vote_id_created=voter_we_vote_id)
    measure_crowdsourced_list = list(queryset)

    # Collect the we_vote_id values so we can augment the API response with more data
    for candidate_crowdsourced in candidate_crowdsourced_list:
        candidate_we_vote_id_list.append(candidate_crowdsourced.candidate_we_vote_id)
    for measure_crowdsourced in measure_crowdsourced_list:
        measure_we_vote_id_list.append(measure_crowdsourced.measure_we_vote_id)
    for office_crowdsourced in office_crowdsourced_list:
        office_we_vote_id_list.append(office_crowdsourced.office_we_vote_id)

    if incoming_candidate_office_data and not missing_required_variable:
        # Retrieve all CandidateCampaign objects
        candidate_list_manager = CandidateListManager()
        candidate_results = candidate_list_manager.retrieve_candidate_list(
            candidate_we_vote_id_list=candidate_we_vote_id_list)
        candidate_list = candidate_results['candidate_list']
        # If candidate_list create a dict with the key being the we_vote_id and the value being the CandidateCampaign object
        candidate_objects_dict = {}
        for candidate in candidate_list:
            candidate_objects_dict[candidate.we_vote_id] = candidate

        # Retrieve all ContestOffices
        office_list_manager = ContestOfficeListManager()
        office_results = office_list_manager.retrieve_office_list(
            retrieve_from_this_office_we_vote_id_list=office_we_vote_id_list)
        office_list = office_results['office_list_objects']
        # If office_list create a dict with the key being the we_vote_id and the value being the CandidateCampaign object
        office_objects_dict = {}
        for office in office_list:
            office_objects_dict[office.we_vote_id] = office

    if incoming_measure_data and not missing_required_variable:
        # Retrieve all ContestMeasure objects
        measure_list_manager = ContestMeasureListManager()
        measure_results = measure_list_manager.retrieve_measure_list(
            measure_we_vote_id_list=measure_we_vote_id_list)
        measure_list = measure_results['measure_list_objects']
        # If measure_list create a dict with the key being the we_vote_id and the value being the CandidateCampaign object
        measure_objects_dict = {}
        for measure in measure_list:
            measure_objects_dict[measure.we_vote_id] = measure

    # ###############################################################
    # Process incoming variables to save (skipped for delete requests, so we don't re-create what was just deleted)
    if incoming_candidate_office_data and not missing_required_variable \
            and not positive_value_exists(delete_item):
        create_candidate_to_office_link = False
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
        elif positive_value_exists(office_crowdsourced_id):
            edit_office_crowdsourced = True
            office_parent_found = True  # Temp -- should check that we get value from database
        elif positive_value_exists(office_name):
            try:
                office_crowdsourced = OfficeCrowdsourced.objects.create(
                    google_civic_election_id=google_civic_election_id,
                    is_draft=True,
                    office_name=office_name,
                    state_code=state_code,
                    voter_we_vote_id_created=voter_we_vote_id,
                )
                office_crowdsourced_id = office_crowdsourced.id
                office_crowdsourced_list.append(office_crowdsourced)
                office_parent_found = True
                item_saved = True
                status += "OFFICE_CROWDSOURCED_CREATED "
            except Exception as e:
                missing_required_variable = True
                status += "OFFICE_CROWDSOURCED_CREATE_FAILED: " + str(e) + " "
                success = False

        create_candidate_crowdsourced = False
        if office_parent_found:
            if positive_value_exists(candidate_we_vote_id):
                # If here, most likely we are saving:
                # CandidateCrowdsourced
                # if not results['success']:
                #     existing_candidate_retrieve_failed = True
                pass
            elif positive_value_exists(candidate_crowdsourced_id):
                edit_candidate_crowdsourced = True
                try:
                    # Confirm the candidate_crowdsourced exists
                    candidate_crowdsourced = CandidateCrowdsourced.objects.get(id=candidate_crowdsourced_id)
                    if positive_value_exists(office_crowdsourced_id):
                        create_candidate_to_office_link = True
                except Exception as e:
                    candidate_crowdsourced = None
                    missing_required_variable = True
                    status += "CANDIDATE_CROWDSOURCED_NOT_FOUND: " + str(e) + " "
            elif positive_value_exists(candidate_name):
                try:
                    candidate_crowdsourced = CandidateCrowdsourced.objects.create(
                        is_draft=True,
                        candidate_name=candidate_name,
                        political_party=political_party,
                        state_code=state_code,
                        voter_we_vote_id_created=voter_we_vote_id,
                    )
                    candidate_crowdsourced_id = candidate_crowdsourced.id
                    candidate_crowdsourced_list.append(candidate_crowdsourced)
                    create_candidate_to_office_link = True
                    item_saved = True
                    status += "CANDIDATE_CROWDSOURCED_CREATED "
                except Exception as e:
                    missing_required_variable = True
                    status += "CANDIDATE_CROWDSOURCED_CREATE_FAILED: " + str(e) + " "
                    success = False
        else:
            status += "CANNOT_CREATE_CANDIDATE_CROWDSOURCED_OFFICE_PARENT_NOT_FOUND "

        if create_candidate_to_office_link:
            try:
                candidate_to_office_link = CandidateToOfficeLinkCrowdsourced.objects.create(
                    candidate_crowdsourced_id=candidate_crowdsourced_id,
                    google_civic_election_id=google_civic_election_id,
                    office_crowdsourced_id=office_crowdsourced_id,
                    state_code=state_code,
                )
                candidate_to_office_link_list.append(candidate_to_office_link)
                item_saved = True
                status += "CANDIDATE_CROWDSOURCED_CREATED "
            except Exception as e:
                missing_required_variable = True
                status += "CANDIDATE_CROWDSOURCED_CREATE_FAILED: " + str(e) + " "
                success = False
            pass

    # ###############################################################
    # Now prepare the crowdsourced ballot items for the API return
    candidate_crowdsourced_dict_list = []
    if len(office_crowdsourced_list) > 0:
        candidate_results = generate_candidate_crowdsourced_list_dict_from_candidate_crowdsourced_object_list(
            office_crowdsourced_list, candidate_crowdsourced_list, candidate_to_office_link_list)
        candidate_crowdsourced_dict_list = candidate_results['candidate_crowdsourced_dict_list']
        status += candidate_results['status']

    office_crowdsourced_dict_list = []
    if len(office_crowdsourced_list) > 0:
        office_results = generate_office_crowdsourced_dict_list_from_office_crowdsourced_object_list(
            office_crowdsourced_list, candidate_crowdsourced_dict_list)
        office_crowdsourced_dict_list = office_results['office_crowdsourced_dict_list']
        status += office_results['status']

    measure_crowdsourced_dict_list = []
    # if len(measure_crowdsourced_list) > 0:
    #     measure_results = generate_measure_crowdsourced_dict_list_from_measure_crowdsourced_object_list(
    #         measure_crowdsourced_list, candidate_crowdsourced_dict_list)
    #     measure_crowdsourced_dict_list = measure_results['measure_crowdsourced_dict_list']
    #     status += measure_results['status']

    # If the new crowdsourced ballot item is successfully saved... TODO
    if item_saved and not missing_required_variable:
        status += "CROWDSOURCED_BALLOT_ITEM_SAVED "
        # results_dict['google_civic_election_id'] = google_civic_election_id

    results_dict['ballot_item_list'] = office_crowdsourced_dict_list
    results_dict['status'] = status
    results_dict['success'] = success
    return results_dict


def voter_ballot_item_crowdsourced_search_for_api(
        candidate_crowdsourced_id=None,
        candidate_name=None,
        # candidate_we_vote_id=None,
        google_civic_election_id=None,
        item_uncategorized_name=None,
        measure_crowdsourced_id=None,
        measure_name=None,
        # measure_we_vote_id=None,
        office_crowdsourced_id=None,
        office_name=None,
        # office_we_vote_id=None,
        political_party=None,
        state_code=None,
        text_for_map_search=None,
        voter_we_vote_id=None,
):
    candidate_crowdsourced_list = []
    candidate_list = []
    candidate_search_name = None
    contest_office_list = []
    is_most_likely_measure = False
    is_most_likely_office = False
    is_most_likely_person = False
    measure_list = []
    measure_search_name = None
    office_crowdsourced_list = []
    office_search_name = None
    politician_list = []
    politicians_dict = {}
    status = ""
    success = True

    results_dict = {  # instead of error_results
        'candidate_crowdsourced_id': candidate_crowdsourced_id,
        'candidate_name': candidate_name,
        'google_civic_election_id': google_civic_election_id,
        'is_most_likely_person': False,
        'is_most_likely_measure': False,
        'is_most_likely_office': False,
        'item_uncategorized_name': item_uncategorized_name,
        'measure_crowdsourced_id': measure_crowdsourced_id,
        'measure_name': measure_name,
        'office_crowdsourced_id': office_crowdsourced_id,
        'office_name': office_name,
        'possible_candidate_list': [],
        'possible_measure_list': [],
        'possible_office_list': [],
        'state_code': state_code,
        'status': status,
        'success': success,
        'text_for_map_search': text_for_map_search,
    }
    if positive_value_exists(item_uncategorized_name):
        is_most_likely_person = is_most_likely_a_person_name(item_uncategorized_name, False)
        is_most_likely_measure = is_most_likely_a_measure_name(item_uncategorized_name)
        is_most_likely_office = is_most_likely_an_office_name(item_uncategorized_name)

    if positive_value_exists(candidate_name):
        candidate_search_name = candidate_name
    if positive_value_exists(office_name):
        office_search_name = office_name
    elif positive_value_exists(measure_name):
        measure_search_name = measure_name
    elif positive_value_exists(item_uncategorized_name):
        if is_most_likely_person:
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

    status += "IS_PERSON: " + str(is_most_likely_person) + " "
    if positive_value_exists(candidate_search_name):
        # Backstop with national search for similar politicians
        politician_manager = PoliticianManager()
        results = politician_manager.retrieve_politicians_from_non_unique_identifiers(
            politician_name=candidate_search_name,
        )
        status += results['status']
        if results['success']:
            politician_list = results['politician_list']
            # results_dict['politician_list'] = politician_list
            politicians_dict = {politician.we_vote_id: politician for politician in politician_list}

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

        # Look for CandidateCrowdsourced entries
        # Include incoming office_crowdsourced_id in some way?
        queryset = CandidateCrowdsourced.objects.all()
        queryset = queryset.filter(state_code__iexact=state_code)
        queryset = queryset.filter(candidate_name__iexact=candidate_search_name)
        candidate_crowdsourced_list = list(queryset)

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

        # Look for OfficeCrowdsourced entries
        # Include incoming office_crowdsourced_id in some way?
        queryset = OfficeCrowdsourced.objects.all()
        queryset = queryset.filter(google_civic_election_id=google_civic_election_id)
        queryset = queryset.filter(state_code__iexact=state_code)
        queryset = queryset.filter(office_name__iexact=office_search_name)
        office_crowdsourced_list = list(queryset)

    possible_candidate_list = []
    politician_ids_already_shown_list = []
    if candidate_list:
        # Loop through candidate_list and make a list of dicts with the name of the candidate and party
        for candidate in candidate_list:
            if positive_value_exists(candidate.politician_we_vote_id):
                if candidate.politician_we_vote_id not in politician_ids_already_shown_list:
                    politician_ids_already_shown_list.append(candidate.politician_we_vote_id)
            possible_candidate_list.append({
                'candidate_crowdsourced_id': 0,
                'candidate_name':           candidate.candidate_name,
                'candidate_we_vote_id':     candidate.we_vote_id,
                'is_candidate':             True,
                'item_name':                candidate.candidate_name,
                'office_crowdsourced_id':   0,
                'office_name':              '',
                'office_we_vote_id':        '',
                'political_party':          candidate.party,
                'politician_we_vote_id':    candidate.politician_we_vote_id,
                'state_code':               candidate.state_code,
            })
    if politician_list and len(politician_list) > 0:
        for politician in politician_list:
            if politician.we_vote_id not in politician_ids_already_shown_list:
                possible_candidate_list.append({
                    'candidate_crowdsourced_id': 0,
                    'candidate_name':           politician.politician_name,
                    'candidate_we_vote_id':     '',
                    'is_candidate':             False,
                    'is_politician':            True,
                    'item_name':                politician.politician_name,
                    'office_crowdsourced_id':   0,
                    'office_name':              '',
                    'office_we_vote_id':        '',
                    'political_party':          politician.political_party,
                    'politician_we_vote_id':    politician.we_vote_id,
                    'state_code':               politician.state_code,
                })
    candidate_crowdsourced_list_created_by_this_voter = []
    if candidate_crowdsourced_list:
        for candidate_crowdsourced in candidate_crowdsourced_list:
            if candidate_crowdsourced.voter_we_vote_id_created == voter_we_vote_id:
                candidate_crowdsourced_list_created_by_this_voter.append(candidate_crowdsourced.id)
        for candidate_crowdsourced in candidate_crowdsourced_list:
            possible_candidate_list.append({
                'candidate_crowdsourced_id': candidate_crowdsourced.id,
                'candidate_name': candidate_crowdsourced.candidate_name,
                'candidate_we_vote_id': '',
                'created_by_this_voter':
                    candidate_crowdsourced.id in candidate_crowdsourced_list_created_by_this_voter,
                'is_candidate': False,
                'is_politician_to_add':     True,
                'item_name': candidate_crowdsourced.candidate_name,
                'office_crowdsourced_id':   office_crowdsourced_id,
                'office_name':              '',
                'office_we_vote_id':        '',
                'political_party':          '',
                'politician_we_vote_id':    '',
                'state_code':               state_code,
            })
    if positive_value_exists(candidate_search_name) and is_most_likely_person and \
            not len(candidate_crowdsourced_list_created_by_this_voter) > 0:
        possible_candidate_list.append({
            'candidate_crowdsourced_id': candidate_crowdsourced_id,
            'candidate_name':           candidate_search_name,
            'candidate_we_vote_id':     '',
            'is_candidate':             False,
            'is_politician':            False,
            'is_politician_to_add':     True,
            'item_name':                candidate_search_name,
            'office_crowdsourced_id':   office_crowdsourced_id,
            'office_name':              '',
            'office_we_vote_id':        '',
            'political_party':          '',
            'politician_we_vote_id':    '',
            'state_code':               state_code,
        })

    results_dict['possible_candidate_list'] = possible_candidate_list

    possible_measure_list = []
    if measure_list:
        for measure in measure_list:
            possible_measure_list.append({
                'is_measure': True,
                'item_name': measure.measure_title,
                'measure_crowdsourced_id': 0,
                'measure_name': measure.measure_title,
                'measure_we_vote_id': measure.we_vote_id,
            })
    if positive_value_exists(measure_search_name) and is_most_likely_measure:
        possible_measure_list.append({
            'is_measure': True,
            'item_name': measure_search_name,
            'measure_crowdsourced_id': measure_crowdsourced_id,
            'measure_name': measure_search_name,
            'measure_we_vote_id': '',
        })
    results_dict['possible_measure_list'] = possible_measure_list

    possible_office_list = []
    if contest_office_list:
        for office in contest_office_list:
            possible_office_list.append({
                'is_office': True,
                'item_name': office.office_name,
                'office_name': office.office_name,
                'office_we_vote_id': office.we_vote_id,
            })
    office_crowdsourced_list_created_by_this_voter = []
    if office_crowdsourced_list:
        for office_crowdsourced in office_crowdsourced_list:
            if office_crowdsourced.voter_we_vote_id_created == voter_we_vote_id:
                office_crowdsourced_list_created_by_this_voter.append(office_crowdsourced.id)
        for office_crowdsourced in office_crowdsourced_list:
            possible_office_list.append({
                'created_by_this_voter':
                    office_crowdsourced.id in office_crowdsourced_list_created_by_this_voter,
                'is_office': True,
                'item_name': office_crowdsourced.office_name,
                'office_crowdsourced_id': office_crowdsourced.id,
                'office_name': office_crowdsourced.office_name,
                'office_we_vote_id': '',
            })
    if positive_value_exists(office_search_name) and is_most_likely_office and \
            not len(office_crowdsourced_list_created_by_this_voter) > 0:
        possible_office_list.append({
            'is_office': False,
            'is_office_to_add': True,
            'item_name': office_search_name,
            'office_crowdsourced_id': office_crowdsourced_id,
            'office_name': office_search_name,
            'office_we_vote_id': '',
        })
    results_dict['possible_office_list'] = possible_office_list

    # Adjust these based on lists retrieved
    results_dict['is_most_likely_measure'] = is_most_likely_measure
    results_dict['is_most_likely_office'] = is_most_likely_office
    results_dict['is_most_likely_person'] = is_most_likely_person
    results_dict['status'] = status
    return results_dict
