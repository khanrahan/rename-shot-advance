"""Model Module.

This module decides which segments get a new shot name and how they are
numbered. It has no Qt or Flame imports, so it can be tested outside Flame.
"""

import datetime as dt
from collections.abc import Iterable, Sequence

from rename_shot_advance_token_store_output import TokenStoreOutput

# The Add Token menu of Rename Shot in Flame, in the same order, plus the
# tokens of TOKENS_SCRIPT
TOKENS = {
    'Source Name': '<source name>',
    'Segment Index': '<segment>',
    'Segment Name': '<segment name>',
    'Shot Name': '<shot name>',
    'Background Index': '<background segment>',
    'Background Name': '<background name>',
    'Background Shot Name': '<background shot name>',
    'Marker Name': '<marker name>',
    'Marker Comment': '<marker comment>',
    'Custom Index': '<index##@1+1>',
    'Track': '<track>',
    'Track Name': '<track name>',
    'Record Frame': '<record frame>',
    'Source Frame': '<source frame>',
    'Event Number': '<event number>',
    'Tape/Reel/Source': '<tape>',
    'Resolution': '<resolution>',
    'Width': '<width>',
    'Height': '<height>',
    'Depth': '<depth>',
    'Colour Space': '<colour space>',
    'Source Version Name': '<source version name>',
    'Source Version ID': '<source version>',
    'Clip Name': '<name>',
    'Date': '<date>',
    'Time': '<time>',
    'Year (YYYY)': '<YYYY>',
    'Year (YY)': '<YY>',
    'Month': '<MM>',
    'Day': '<DD>',
    'Hour': '<hh>',
    'Hour (12hr)': '<HH>',
    'am/pm': '<pp>',
    'AM/PM': '<PP>',
    'Minute': '<mm>',
    'Second': '<ss>',
    'Workstation': '<workstation>',
    'User Nickname': '<user nickname>',
    'User': '<user>',
    'Project Nickname': '<project nickname>',
    'Project': '<project>',
    'Workspace': '<workspace>',
    'Application': '<application>',
    'Application Version': '<application_version>',
    'Application Major Version': '<application_major_version>',
    'Application Full Version': '<application_full_version>',
}

# Tokens the script replaces before Flame gets the pattern. Flame numbers every
# segment as the first, and does not have the others.
TOKENS_SCRIPT = ('HH', 'PP', 'index', 'pp')

# How Flame writes some of its tokens, in tokens of the token store
TOKENS_PREVIEW = {
    '<date>': '<YYYY>_<MM>_<DD>',
    '<time>': '<hh>h<mm>',
}


def indices_to_rename(shot_names: Iterable[str], skip_existing: bool) -> list[int]:
    """Return the position of each segment that gets a new shot name.

    Args:
        shot_names: Current shot name of every segment, empty if it has none.
        skip_existing: Whether to leave out segments that have a shot name.

    Returns:
        Positions counting from 0, in the same order as shot_names.
    """
    return [
        index for index, shot_name in enumerate(shot_names)
        if not (skip_existing and shot_name.strip())]


def pattern_prepared(pattern: str, index: int, now: dt.datetime) -> str:
    """Replace only the tokens in a pattern that Flame cannot.

    Flame replaces every other token itself. It is given one segment at a
    time, so it would number them all as the first.

    Args:
        pattern: Shot name pattern, e.g. 'sh<index###@10+10>_<track>'.
        index: Position among the segments being renamed, counting from 0.
        now: Moment used for the time tokens.

    Returns:
        The pattern with its TOKENS_SCRIPT replaced and the others intact.
    """
    return TokenStoreOutput(
        include=TOKENS_SCRIPT, index=index, now=now).resolve(pattern)


def pattern_previewed(pattern: str) -> str:
    """Rewrite a pattern so the token store resolves it the way Flame does."""
    for token, replacement in TOKENS_PREVIEW.items():
        pattern = pattern.replace(token, replacement)
    return pattern


def number_at(spans: Sequence[tuple[int, int]], frame: int) -> str:
    """Return the number of the segment at a frame of a track.

    Args:
        spans: First frame and end frame of each segment on the track, in
            order. The end frame is the first one after the segment.
        frame: Frame to look at.

    Returns:
        Number of the segment, counting from 1, or an empty string if there
        is no segment there.
    """
    for number, (start, end) in enumerate(spans, start=1):
        if start <= frame < end:
            return str(number)
    return ''
