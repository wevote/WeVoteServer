# measure/controllers_crowdsourced.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-

from datetime import datetime
from config.environment_variable_functions import get_environment_variable
from wevote_functions.functions import candidate_party_display, positive_value_exists, process_request_from_master, \
    convert_to_int


def generate_measure_crowdsourced_dict_list_from_measure_crowdsourced_object_list(measure_crowdsourced_list=[]):
    measure_crowdsourced_dict_list = []
    status = ""
    success = True
    for measure_crowdsourced in measure_crowdsourced_list:
        one_measure_dict = generate_measure_crowdsourced_dict_from_measure_crowdsourced_object(measure_crowdsourced)
        measure_crowdsourced_dict_list.append(one_measure_dict)

    results = {
        'measure_crowdsourced_dict_list':    measure_crowdsourced_dict_list,
        'status':                   status,
        'success':                  success,
    }
    return results


def generate_measure_crowdsourced_dict_from_measure_crowdsourced_object(measure_crowdsourced, measure_explanation=None):
    if isinstance(measure_crowdsourced, dict):
        get_field = lambda name: measure_crowdsourced.get(name, '')
        primary_party = candidate_party_display(get_field('primary_party'))
    else:
        get_field = lambda name: getattr(measure_crowdsourced, name, '')
        primary_party = measure_crowdsourced.political_party_display()

    video_url_horizontal = measure_explanation.video_url_horizontal if measure_explanation else ''
    video_url_vertical = measure_explanation.video_url_vertical if measure_explanation else ''
    measure_explanation_text = measure_explanation.measure_explanation if measure_explanation else ''

    one_measure_dict = {
        'district_id':                  get_field('district_id'),
        'district_name':                get_field('district_name'),
        'ocd_division_id':              get_field('ocd_division_id'),
        'measure_explanation_text':      measure_explanation_text,
        'measure_explanation_we_vote_id': get_field('measure_explanation_we_vote_id'),
        'measure_held_description':      get_field('measure_held_description'),
        'measure_held_facebook_url':     get_field('measure_held_facebook_url'),
        'measure_held_id':               get_field('id'),
        'measure_held_name':             get_field('measure_held_name'),
        'measure_held_twitter_handle':   get_field('measure_held_twitter_handle'),
        'measure_held_url':              get_field('measure_held_url'),
        'measure_held_we_vote_id':       get_field('we_vote_id') or get_field('measure_held_we_vote_id'),
        'primary_party':                primary_party,
        'race_measure_level':            get_field('race_measure_level'),
        'state_code':                   get_field('state_code'),
        'video_url_horizontal':         video_url_horizontal,
        'video_url_vertical':           video_url_vertical,
        'vote_usa_measure_id':           get_field('vote_usa_measure_id'),
        'we_vote_id':                   get_field('we_vote_id'),
    }
    return one_measure_dict
