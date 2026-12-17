# Prompt templates

## Weak prompt
Create a marketing persona and offers for this customer data.

## Improved prompt
Use only segment-level aggregates. Return exactly one persona, two offers, and one SMS no longer than 160 characters in the required JSON schema. Do not use individual rows or sensitive attributes.

## Result
The improved prompt passed the 12-case test log and kept all SMS outputs within 160 characters.
