# apis_v1/documentation_source/voter_ballot_item_crowdsourced_search_doc.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-


def voter_ballot_item_crowdsourced_search_doc_template_values(url_root):
    """
    Show documentation about voterBallotItemCrowdsourcedSave
    """
    required_query_parameter_list = [
        {
            'name':         'api_key',
            'value':        'string (from post, cookie, or get (in that order))',  # boolean, integer, long, string
            'description':  'The unique key provided to any organization using the WeVoteServer APIs',
        },
        {
            'name':         'voter_device_id',
            'value':        'string',  # boolean, integer, long, string
            'description':  'An 88 character unique identifier linked to a voter record on the server',
        },
        {
            'name':         'simple_save',
            'value':        'boolean',  # boolean, integer, long, string
            'description':  'Just save the address without returning a ballot with the results.',
        },
    ]
    optional_query_parameter_list = [
        {
            'name':         'text_for_map_search',
            'value':        'string',  # boolean, integer, long, string
            'description':  'The address text a voter enters to identify the location tied to their ballot. '
                            '(Not mailing address.)',
        },
    ]

    potential_status_codes_list = [
        {
            'code':         'VALID_VOTER_DEVICE_ID_MISSING',
            'description':  'Cannot proceed. A valid voter_device_id parameter was not included.',
        },
        {
            'code':         'MISSING_VOTER_ID_OR_ADDRESS_TYPE',
            'description':  'Cannot proceed. Missing variables voter_id or address_type while trying to save.',
        },
        {
            'code':         'VOTER_ADDRESS_SAVED',
            'description':  'Successfully saved',
        },
        {
            'code':         'MULTIPLE_MATCHING_ADDRESSES_FOUND',
            'description':  'Could not save. Multiple entries already saved.',
        },
        {
            'code':         'MISSING_POST_VARIABLE-ADDRESS',
            'description':  'Could not save. POST variable \'address\' is required.',
        },
    ]

    try_now_link_variables_dict = {
        # 'organization_we_vote_id': 'wv85org1',
    }

    api_response = '{\n' \
                   '  "google_civic_election_id": integer,\n' \
                   '  "item_uncategorized_name": string,\n' \
                   '  "state_code": string,\n' \
                   '  "status": string,\n' \
                   '  "success": boolean,\n' \
                   '  "text_for_map_search": string,\n' \
                   '  "candidate_list": list\n' \
                   '   [\n' \
                   '     "ballot_item_display_name": string,\n' \
                   '     "voter_id": integer,\n' \
                   '     "google_civic_election_id": integer,\n' \
                   '     "google_ballot_placement": integer,\n' \
                   '     "local_ballot_order": integer,\n' \
                   '     "kind_of_ballot_item": string (OFFICE, MEASURE),\n' \
                   '     "id": integer,\n' \
                   '     "we_vote_id": string,\n' \
                   '   ],\n' \
                   '  "measure_list": list\n' \
                   '   [\n' \
                   '     "ballot_item_display_name": string,\n' \
                   '     "voter_id": integer,\n' \
                   '     "google_civic_election_id": integer,\n' \
                   '     "google_ballot_placement": integer,\n' \
                   '     "local_ballot_order": integer,\n' \
                   '     "kind_of_ballot_item": string (OFFICE, MEASURE),\n' \
                   '     "id": integer,\n' \
                   '     "we_vote_id": string,\n' \
                   '   ],\n' \
                   '  "office_list": list\n' \
                   '   [\n' \
                   '     "ballot_item_display_name": string,\n' \
                   '     "voter_id": integer,\n' \
                   '     "google_civic_election_id": integer,\n' \
                   '     "google_ballot_placement": integer,\n' \
                   '     "local_ballot_order": integer,\n' \
                   '     "kind_of_ballot_item": string (OFFICE, MEASURE),\n' \
                   '     "id": integer,\n' \
                   '     "we_vote_id": string,\n' \
                   '   ],\n' \
                   '  "possible_candidate_list": list\n' \
                   '   [\n' \
                   '     "candidate_we_vote_id": string,\n' \
                   '     "is_candidate": boolean,\n' \
                   '     "item_name": string,\n' \
                   '     "politician_we_vote_id": string,\n' \
                   '   ],\n' \
                   '}'

    template_values = {
        'api_name': 'voterBallotItemCrowdsourcedSave',
        'api_slug': 'voterBallotItemCrowdsourcedSave',
        'api_introduction':
            "Save or create a ballot item for the current voter. Then return the same results as we return with "
            "voterBallotItemsCrowdsourced.",
        'try_now_link': 'apis_v1:voterBallotItemCrowdsourcedSaveView',
        'try_now_link_variables_dict': try_now_link_variables_dict,
        'url_root': url_root,
        'get_or_post': 'GET',
        'required_query_parameter_list': required_query_parameter_list,
        'optional_query_parameter_list': optional_query_parameter_list,
        'api_response': api_response,
        'api_response_notes':
            "",
        'potential_status_codes_list': potential_status_codes_list,
    }
    return template_values
