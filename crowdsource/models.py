# crowdsource/models.py
# Brought to you by We Vote. Be good.
# -*- coding: UTF-8 -*-
from datetime import datetime
import re

from django.db import models

import wevote_functions.admin

logger = wevote_functions.admin.get_logger(__name__)

NAME = 'NAME'
PHOTO = 'PHOTO'
KIND_OF_CROWDSOURCE_AUGMENTATION = (
    (NAME, 'Name correction'),
    (PHOTO, 'Photo correction'),
)

DUPLICATE = 'DUPLICATE'
LOCATION_NOT_CORRECT = 'LOCATION_NOT_CORRECT'
NAME_NOT_CORRECT = 'NAME_NOT_CORRECT'
NOT_REAL = 'NOT_REAL'
OTHER_FLAG = 'OTHER_FLAG'
PHOTO_NOT_CORRECT = 'PHOTO_NOT_CORRECT'
WRITE_IN = 'WRITE_IN'
KIND_OF_CROWDSOURCE_FLAG = (
    (DUPLICATE, 'Duplicate of existing candidate or office record'),
    (LOCATION_NOT_CORRECT, 'Location not correct'),
    (NAME_NOT_CORRECT, 'Name not correct'),
    (NOT_REAL, 'Not real candidate or office'),
    (OTHER_FLAG, 'Other reason'),
    (PHOTO_NOT_CORRECT, 'Photo not correct'),
    (WRITE_IN, 'Write-in candidate'),
)


class CrowdsourceAugmentation(models.Model):
    candidate_crowdsourced_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    kind_of_augmentation = models.CharField(
        max_length=24, choices=KIND_OF_CROWDSOURCE_AUGMENTATION, default=NAME)
    office_crowdsourced_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    politician_crowdsourced_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    state_code = models.CharField(max_length=2, null=True, db_index=True)

    # We store in the settings database values of many different kind of data types
    BOOLEAN = 'B'
    INTEGER = 'I'
    STRING = 'S'
    TEXT = 'T'
    VALUE_TYPE_CHOICES = (
        (STRING, 'String'),
        (TEXT, 'Text'),
        (INTEGER, 'Integer'),
        (BOOLEAN, 'Boolean'),
    )
    value_type = models.CharField(max_length=1, choices=VALUE_TYPE_CHOICES, default=STRING)

    voter_we_vote_id = models.CharField(max_length=255, default=None, null=True, db_index=True)

    # Only one of these fields is filled for each entry
    boolean_value = models.BooleanField(blank=True, default=None, null=True)
    integer_value = models.BigIntegerField(null=True, blank=True)
    string_value = models.CharField(max_length=255, null=True, blank=True)
    text_value = models.TextField(blank=True, null=True)


class CrowdsourceFlag(models.Model):
    """
    This model stores information about flags raised by users (or AI) about candidate or office records.
    """
    candidate_crowdsourced_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    # If the flag is about a proposed augmentation (like photos, campaign website, etc.)
    crowdsourced_augmentation_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    is_from_ai = models.BooleanField(blank=True, default=None, null=True)
    kind_of_flag = models.CharField(
        max_length=24, choices=KIND_OF_CROWDSOURCE_FLAG, default=NOT_REAL)
    office_crowdsourced_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    politician_crowdsourced_id = models.PositiveIntegerField(null=True, unique=False, db_index=True)
    state_code = models.CharField(max_length=2, null=True, db_index=True)
    text_comment = models.TextField(blank=True, null=True)
    voter_we_vote_id = models.CharField(max_length=255, default=None, null=True, db_index=True)
