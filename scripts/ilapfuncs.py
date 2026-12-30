# common standard imports
import codecs
import csv
import atexit
import hashlib
import io
import inspect
import json
import ntpath
import os
import re  # pylint: disable=unused-import
import shutil
import sqlite3
import sys

from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
import scripts.artifact_report as artifact_report
from scripts.context import Context
from scripts.utf16_halves import HALVES, storable

# new location for modules imported for backward compatibility
# existing functions that are moved should leave a commented out def line
from leapp_functions.app.platform import (  # pylint: disable=unused-import
    ILLEGAL_FILENAME_CHARS,
    format_illegal_filename_chars,
    illegal_chars_in_filename,
    sanitize_file_name,
    sanitize_file_path,
    short_path,
    validate_filename,
)
from leapp_functions.app.output import (  # pylint: disable=unused-import
    get_output_folder_base,
    resolve_output_folder_name,
    validate_output_folder_available,
)
from leapp_functions.app.artifact_result import ArtifactResult
from leapp_functions.app.screen_log import ScreenLogWriter

_console_write = sys.stdout.write

# common third party imports
import pytz
import simplekml
from scripts import blackboxprotobuf
from PIL import Image, ImageDraw
import heicreader
from scripts.filetype import get_signature_bytes, guess_mime, guess_extension
from functools import wraps

from html import escape as _html_escape
from scripts.html_safe import esc, is_linked_media, safe_local_path
from scripts.lavafuncs import lava_process_artifact, lava_insert_sqlite_data, lava_iter_artifact_rows, lava_update_record_count, \
    lava_get_media_item, \
    lava_insert_sqlite_media_item, lava_insert_sqlite_media_references, lava_get_media_references, \
    lava_get_full_media_info, bind_dates_as_text, _python_text, \
    lava_blank_invalid_media_refs

os.path.basename = lru_cache(maxsize=None)(os.path.basename)

identifiers = {}
icons = {}

class OutputParameters:
    '''Defines the parameters that are common for '''
    # static parameters
    nl = '\n'
    screen_output_file_path = ''

    def __init__(self, output_folder, custom_folder_name=None):
        self.output_folder_base = get_output_folder_base(output_folder, custom_folder_name)
        self.data_folder = os.path.join(self.output_folder_base, 'data')
        self.media_folder = os.path.join(self.output_folder_base, 'media')
        self.html_media_folder = os.path.join(self.output_folder_base, '_HTML', 'media')
        OutputParameters.screen_output_file_path = os.path.join(
            self.output_folder_base, '_HTML', '_Script_Logs', 'Screen_Output.html')
        OutputParameters.screen_output_file_path_devinfo = os.path.join(
            self.output_folder_base, '_HTML', '_Script_Logs', 'DeviceInfo.html')

        os.makedirs(os.path.join(self.output_folder_base, '_HTML', '_Script_Logs'))
        os.makedirs(self.data_folder)
        os.makedirs(self.media_folder, exist_ok=True)
        os.makedirs(self.html_media_folder, exist_ok=True)
        
class GuiWindow:
    '''This only exists to hold window handle if script is run from GUI'''
    window_handle = None  # static variable
    # Set to a queue.Queue by the GUI while a run is on a worker thread, and back to None
    # when it finishes. Tk is not thread-safe: while this is set, nothing below may touch a
    # widget, so progress and log lines are handed to the GUI's poller instead.
    message_queue = None
    # stop_requested is set by the GUI: crunch_artifacts reads it before each artifact, as a
    # thread cannot be interrupted safely. stopped says that it did stop, with artifacts left.
    stop_requested = False
    stopped = False
    # The wall clock time crunch_artifacts logs and reports, for the GUI to show the same one
    run_time = ''
    # What of the evidence the run could not read or write, a sentence each (FileSeekerBase.losses)
    losses = ()
    # How many HEIC photos the report links as they are, because their conversion failed
    heic_not_converted = 0
    # How many HEIC photos the report shows with stripes where a part could not be read
    heic_in_part = 0

    @staticmethod
    def end_worker_run():
        '''Called on the main thread once the worker is finished.

        logfunc points sys.stdout.write at queue_logs for as long as message_queue is set.
        Clearing the queue on its own leaves that binding in place, so the next print()
        that does not go through logfunc raises AttributeError on a queue that is gone.
        '''
        GuiWindow.message_queue = None
        GuiWindow.stop_requested = GuiWindow.stopped = False
        GuiWindow.run_time = ''
        GuiWindow.losses = ()
        GuiWindow.heic_not_converted = GuiWindow.heic_in_part = 0
        sys.stdout.write = _console_write

    @staticmethod
    def SetProgressBar(n, total):  # pylint: disable=unused-argument
        if GuiWindow.message_queue is not None:
            GuiWindow.message_queue.put(('progress', n))
        elif GuiWindow.window_handle:
            progress_bar = GuiWindow.window_handle.nametowidget('progress_bar_frame.progress_bar')
            progress_bar.config(value=n)

class MediaItem():
    def __init__(self, id):  # pylint: disable=redefined-builtin
        self.id = id
        self.source_path = ""
        self.extraction_path = ""
        self.mimetype = ""
        self.metadata = ""
        self.created_at = 0
        self.updated_at = 0
        self.is_embedded = 0

    def set_values(self, media_info):
        self.id = media_info[0]
        self.source_path = media_info[1]
        self.extraction_path = media_info[2]
        self.mimetype = media_info[3]
        self.metadata = media_info[4]
        self.created_at = media_info[5]
        self.updated_at = media_info[6]
        self.is_embedded = media_info[7]

class MediaReferences():
    def __init__(self, id):  # pylint: disable=redefined-builtin
        self.id = id
        self.media_item_id = ""
        self.module_name = ""
        self.artifact_name = ""
        self.name = ""

    def set_values(self, media_ref_info):
        self.id = media_ref_info[0]
        self.media_item_id = media_ref_info[1]
        self.module_name = media_ref_info[2]
        self.artifact_name = media_ref_info[3]
        self.name = media_ref_info[4]


_screen_log = ScreenLogWriter()


def close_screen_log():
    """Flush pending run messages and release the HTML log handle."""
    _screen_log.close()


atexit.register(close_screen_log)


def screen_log_session(func):
    """Keep the HTML log open during processing and close it on every exit."""
    @wraps(func)
    def wrapped(*args, **kwargs):
        with _screen_log.session(OutputParameters.screen_output_file_path):
            return func(*args, **kwargs)
    return wrapped


def _html_text(value):
    """Escape a value for HTML element text. Quotes stay as they are, so the log files
    still read and search the same; a value placed in an attribute goes through esc()."""
    return _html_escape(str(value), quote=False)


def _html_log_line(value):
    """A run log message as HTML: escaped, with the spaces it starts with and every run of
    two or more spaces kept as non-breaking spaces, which a browser would otherwise
    collapse, so an indented line stays indented and the columns of a table line stay
    apart. A single space between words stays a normal space, where a long line can wrap."""
    return re.sub(r'^ +| {2,}', lambda run: '&nbsp;' * len(run.group()), _html_text(value))


def logfunc(message=""):
    def redirect_logs(string):
        _console_write(string)
        log_text.insert('end', string)  # pylint: disable=used-before-assignment
        log_text.see('end')
        log_text.update()

    def queue_logs(string):
        _console_write(string)
        GuiWindow.message_queue.put(('log', string))

    if GuiWindow.message_queue is not None:
        # On a worker thread. The poller on the main thread does the insert, so the run no
        # longer depends on log_text.update() to keep the event loop alive.
        sys.stdout.write = queue_logs
    elif GuiWindow.window_handle:
        log_text = GuiWindow.window_handle.nametowidget('logs_frame.log_text')
        sys.stdout.write = redirect_logs

    message = storable(str(message))
    if OutputParameters.screen_output_file_path:
        _screen_log.write(OutputParameters.screen_output_file_path,
                          _html_log_line(message) + '<br>' + OutputParameters.nl)
    else:
        _screen_log.write('', '')
    print(message)


def strip_tuple_from_headers(data_headers):
    return [header[0] if isinstance(header, tuple) else header for header in data_headers]

def get_media_header_info(data_headers):
    media_header_info = {}
    for index, header in enumerate(data_headers):
        if isinstance(header, tuple) and header[1] == 'media':
            style = header[2] if len(header) == 3 else ''
            media_header_info[index] = style
    return media_header_info

def check_output_types(type, output_types):  # pylint: disable=redefined-builtin
    if type in output_types or type == output_types or 'all' in output_types or 'all' == output_types:
        return True
    elif type != 'kml' and ('standard' in output_types or 'standard' == output_types):
        return True
    elif type == 'lava' and ('lava_only' in output_types or 'lava_only' == output_types):
        return True
    else:
        return False

def get_media_references_id(media_id, artifact_name, name):
    '''
    Get the media references ID.
    Args:
        media_id: The ID of the media.
        artifact_name: The name of the artifact.
        name: The name of the media (optional).
    Returns:
        The media references ID.
    '''
    return hashlib.sha1(f"{media_id}-{artifact_name}-{name}".encode('utf-8', 'surrogatepass')).hexdigest()

def set_media_references(media_ref_id, media_id, module_name, artifact_name, name):
    '''
    Set the media references in the LAVA database.
    Args:
        media_ref_id: The ID of the media references.
        media_id: The ID of the media.
        module_name: The name of the module.
        artifact_name: The name of the artifact.
        name: The name of the media (optional).
    '''
    media_references = MediaReferences(media_ref_id)
    media_references.set_values((
        media_ref_id, media_id, module_name, artifact_name, name
    ))
    lava_insert_sqlite_media_references(media_references)

def _resolve_media_source(source_path):
    '''
    Find the staged file behind a media source path, and the path to record for it.

    The recorded path is where the file sits in the evidence, never a path on the
    examiner's machine:

      1. A staged file the seeker holds a FileInfo for is recorded by that FileInfo,
         whether or not the current artifact's files_found lists it.
      2. A file read out of a staged archive, '<staged archive> >> <member>' as
         get_sysdiagnose_files yields it, is recorded as the archive's evidence path
         and the member. It is not looked up by its basename, which resolves it to any
         other file of that name the artifact found.
      3. Anything else is looked up through files_found.
      4. A source still without a FileInfo is recorded without the data folder or
         report folder in it (Context.get_relative_path), not as given.

    Args:
        source_path: The source path passed to check_in_media or check_in_embedded_media.
    Returns:
        (extraction_path, file_info, recorded_path). extraction_path and file_info are
        None when no staged file was found.
    '''
    # A pathlib.Path resolved before, when the lookup only took its basename.
    source_path = os.fspath(source_path)
    seeker = Context.get_seeker()
    file_info = seeker.file_infos.get(source_path)
    if file_info:
        return source_path, file_info, file_info.source_path

    archive, separator, member = source_path.partition(' >> ')
    if separator:
        archive_info = seeker.file_infos.get(archive)
        if archive_info:
            return None, None, f'{archive_info.source_path}{separator}{member}'
        return None, None, Context.get_relative_path(source_path)

    extraction_path = Context.get_source_file_path(source_path)
    file_info = seeker.file_infos.get(extraction_path)
    if file_info:
        return extraction_path, file_info, file_info.source_path
    return extraction_path, None, Context.get_relative_path(source_path)

# LAVA 2026.1.0 and 2026.1.1 show a media item of type image/heic as "This file could not be
# shown" (media.cannot_display in RenderMedia.jsx): its viewer cannot decode HEIC.
_HEIC_MIME_TYPES = ('image/heic', 'image/heif')
_heic_unavailable_logged = False


def _heic_unavailable(ex):
    # Said once per run, not once per image: every HEIC would fail the same way.
    global _heic_unavailable_logged  # pylint: disable=global-statement
    if not _heic_unavailable_logged:
        logfunc(f'HEIC images are attached as they are: heicreader is not available ({ex})')
        _heic_unavailable_logged = True


def _missing_as_stripes(image):
    '''
    Put grey stripes where a partly read image has nothing, so that it cannot be taken for a
    plain area of the photo.
    '''
    width, height = image.size
    size = max(width, height)
    stripes = Image.new('RGBA', image.size, (236, 236, 236, 255))
    draw = ImageDraw.Draw(stripes)
    for x in range(-height, width, max(size // 24, 4)):
        draw.line((x, height, x + height, 0), fill=(150, 150, 150, 255), width=max(size // 160, 1))
    stripes.alpha_composite(image)
    return stripes.convert('RGB')


def _heic_to_viewable(source):
    '''
    Decode a HEIC or HEIF image with heicreader and encode it as JPEG, or as PNG when it has
    transparency, which JPEG cannot hold. Of a damaged image, the part that can be read.
    Args:
        source: A file path, or the image's bytes.
    Returns:
        (converted, state). converted is (bytes, mime type, extension), or None when nothing could
        be decoded. state is what heic_state() returns, without the original, or None when this
        computer cannot decode HEIC, which says nothing about the image.
    '''
    state = {'readable': 'all'}
    try:
        image = heicreader.to_pil(source)
    except heicreader.Unavailable as ex:
        _heic_unavailable(ex)
        return None, None
    except OSError as ex:
        logfunc(f'HEIC image could not be read, the original is attached instead: {ex}')
        return None, None
    except (heicreader.HeicReaderError, ValueError) as ex:
        reason = ex
        cut_short = isinstance(ex, heicreader.CutShort)
        try:
            part = heicreader.readable_part(source)
            image = Image.frombytes(part.image.mode, (part.image.width, part.image.height), part.image.pixels)
        except heicreader.Unavailable as unavailable:
            _heic_unavailable(unavailable)
            return None, None
        except (heicreader.HeicReaderError, OSError, ValueError):
            # A file cut short is found without a decoder, so ask whether there is one.
            if not heicreader.available():
                _heic_unavailable('this computer cannot decode HEIC')
                return None, None
            logfunc(f'HEIC image could not be converted for display, the original is attached instead: {reason}')
            return None, {'readable': 'none', 'damaged': cut_short}
        missing = part.read < part.tiles
        state = {'readable': 'part' if missing else 'all', 'damaged': cut_short or missing,
                 'parts': part.tiles, 'parts_read': part.read}
        logfunc(f'HEIC image: {part.read} of {part.tiles} parts could be read: {reason}')
        if missing:
            image = _missing_as_stripes(image)
    buffer = io.BytesIO()
    if image.mode == 'RGBA':
        image.save(buffer, format='PNG')
        return (buffer.getvalue(), 'image/png', '.png'), state
    image.save(buffer, format='JPEG', quality=90)
    return (buffer.getvalue(), 'image/jpeg', '.jpg'), state


def heic_state(media_item):
    '''
    What is known of the conversion of a HEIC media item.
    Args:
        media_item: A row of _lava_media_items or _lava_media_info, or None.
    Returns:
        A dictionary, empty when the item is no HEIC that was converted or tried:
        original: path of the original from the report folder, as extraction_path is.
        readable: 'all', 'part' or 'none'.
        damaged: True or False, only when the decoder refused the image as a whole.
        parts, parts_read: how many tiles the image has and how many could be read, when known.
    '''
    try:
        state = json.loads(media_item['metadata'] or '') if media_item else None
    except ValueError:  # 'not parsed yet', or nothing
        return {}
    return state if isinstance(state, dict) and state.get('original') else {}


def heic_state_text(state):
    '''The sentence for the report, or an empty text when the whole image was read.'''
    damaged = 'Damaged. ' if state.get('damaged') else ''
    if state.get('parts'):
        return f"{damaged}{state['parts_read']} of {state['parts']} parts could be read."
    if state.get('tried') is False:
        return 'This photo could not be converted on this computer.'
    if state.get('readable') == 'none':
        return 'Damaged. No part could be read.' if damaged else 'This photo could not be read.'
    return ''


def _link_or_copy(source, target):
    '''Hard link a file of the report folder, or copy it where that is not possible.'''
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


def _remove_leftover(path):
    '''
    Remove what a check-in that failed left in the report folder, before the file is made again.
    It can be a hard link to the staged file, so nothing may be written through it.
    Args:
        path: The path of the file in the media folder. Its copy for the HTML report goes too.
    '''
    Path(path).unlink(missing_ok=True)
    Path(Context.get_output_params().html_media_folder, Path(path).name).unlink(missing_ok=True)


def _heic_extension(mimetype):
    return '.heif' if mimetype == 'image/heif' else '.heic'


def _save_heic_original(media_id, mimetype, source_file, data):
    '''
    Put the unchanged original beside its converted copy.
    Args:
        media_id: The ID of the media.
        mimetype: The type of the original, which gives the extension. Its own name can end in .jpg.
        source_file: The staged file, or None for embedded media.
        data: The bytes of embedded media.
    Returns:
        Its path from the report folder.
    '''
    output_params = Context.get_output_params()
    name = f'{media_id}_original{_heic_extension(mimetype)}'
    target = Path(output_params.media_folder, name)
    _remove_leftover(target)
    if source_file is None:
        target.write_bytes(data)
    elif Path(source_file).resolve().is_relative_to(Path(output_params.output_folder_base).resolve()):
        _link_or_copy(Path(source_file).resolve(), target)
    else:
        shutil.copy2(source_file, target)
    return f'media/{name}'


def _check_in_media(media_id, source_path, is_embedded, name, media_data=None, converted_file_path=None, force_type=None,
                    force_extension=None, force_creation_date=None, force_modification_date=None):
    '''
    Check in media.
    Args:
        media_id: The ID of the media.
        source_path: The source path of the media file.
        is_embedded: Whether the media is embedded.
        name: The name of the media (optional).
        media_data: The media data (optional).
        converted_file_path: The converted file path (optional).
        force_type: The MIME type of the media (optional).
        force_extension: The extension of the media (optional).
        force_creation_date: The creation date of the media (optional).
        force_modification_date: The modification date of the media (optional).
    Returns:
        The media reference ID or None.
    '''
    output_params = Context.get_output_params()
    media_ref_id = get_media_references_id(media_id, Context.get_artifact_name(), name)
    name = storable(name)
    if lava_get_media_references(media_ref_id):
        return media_ref_id # Reference already exists, we're done.

    # If media item doesn't exist, create it.
    if not lava_get_media_item(media_id):
        media_item = MediaItem(media_id)

        if force_type:
            media_item.mimetype = force_type
        else:
            media_item.mimetype = guess_mime(media_data)

        if force_extension:
            suffix = force_extension
        elif name and len(name.split('.')[-1]) < 5:
            suffix = name.split('.')[-1]
        elif not is_embedded and len(source_path.split('.')[-1]) < 5:
            suffix = source_path.split('.')[-1]
        else:
            suffix = f".{guess_extension(media_data)}"
        if suffix and not suffix.startswith('.'):
            suffix = f".{suffix}"

        extraction_path, file_info, media_item.source_path = _resolve_media_source(source_path)

        if is_embedded:
            media_item.created_at = force_creation_date if force_creation_date else 0
            media_item.updated_at = force_modification_date if force_modification_date else 0
        else:
            if not extraction_path:
                return None

            file_to_copy = Path(converted_file_path) if converted_file_path else Path(extraction_path)
            if not file_to_copy.is_file():
                return None

            if force_creation_date:
                media_item.created_at = force_creation_date
            elif file_info:
                media_item.created_at = file_info.creation_date
            else:
                media_item.created_at = 0

            if force_modification_date:
                media_item.updated_at = force_modification_date
            elif file_info:
                media_item.updated_at = file_info.modification_date
            else:
                media_item.updated_at = 0

        # An image sniffed as image/heic, or forced by the caller as image/heic or image/heif,
        # is attached as a JPEG copy (PNG when it has transparency) so the report can show it.
        # A caller that passed its own converted file, or forced another type, is left as it
        # asked.
        # The original goes beside the copy, and heic_state() says where and what was read.
        converted_data = None
        state = None
        not_converted = False
        if not converted_file_path and media_item.mimetype in _HEIC_MIME_TYPES:
            converted, state = _heic_to_viewable(media_data if is_embedded else str(file_to_copy))
            if converted is not None:
                state['original'] = _save_heic_original(
                    media_id, media_item.mimetype, None if is_embedded else file_to_copy, media_data)
                converted_data, media_item.mimetype, suffix = converted
            else:
                # The report links to it, so the extension is that of its type, not of its name.
                suffix = _heic_extension(media_item.mimetype)
                not_converted = True

        # 1. Create the canonical media file
        canonical_media_path = Path(output_params.media_folder).joinpath(media_id).with_suffix(suffix)
        _remove_leftover(canonical_media_path)
        if converted_data is not None:
            canonical_media_path.write_bytes(converted_data)
        elif is_embedded:
            canonical_media_path.write_bytes(media_data)
        else:
            try:
                canonical_media_path.hardlink_to(file_to_copy)
            except OSError:
                shutil.copy2(file_to_copy, canonical_media_path)

        # 2. Create the HTML media file link/copy
        media_item.extraction_path = f"media/{media_id}{suffix}"
        media_item.metadata = "not parsed yet"
        if state:
            state.setdefault('original', media_item.extraction_path)
            media_item.metadata = json.dumps(state)
            _html_media_copy(state['original'])
        _html_media_copy(media_item.extraction_path)
        media_item.is_embedded = 1 if is_embedded else 0
        lava_insert_sqlite_media_item(media_item)
        if not_converted:  # counted now that the original is saved
            GuiWindow.heic_not_converted += 1
        elif state and state['readable'] == 'part':
            GuiWindow.heic_in_part += 1

    # Always set the reference
    set_media_references(media_ref_id, media_id, Context.get_module_name(), Context.get_artifact_name(), name)
    return media_ref_id

def check_in_media(file_path, name="", converted_file_path=False, force_type=None, force_extension=None,
                   force_creation_date=None, force_modification_date=None):
    '''
    Check in media.
    Args:
        file_path: The file path of the media file.
        name: The name of the media (optional).
        converted_file_path: The converted file path (optional).
        force_type: The MIME type of the media (optional).
        force_extension: The extension of the media (optional).
        force_creation_date: The creation date of the media (optional).
        force_modification_date: The modification date of the media (optional).
    Returns:
        The media reference ID or None.
    '''
    # A file the seeker staged is checked in as itself, whether or not the current artifact's
    # files_found lists it. An artifact that stages a file with its own seeker search would
    # otherwise get no media, or, when files_found holds another file of the same name, have
    # the media identified by that other file's evidence path.
    seeker = Context.get_seeker()
    extraction_path = os.fspath(file_path)
    file_info = seeker.file_infos.get(extraction_path)
    if not file_info:
        extraction_path = Context.get_source_file_path(file_path)
        if not extraction_path:
            logfunc(f'No matching file found for "{file_path}"')
            return None
        file_info = seeker.file_infos.get(extraction_path)
    if file_info:
        # The path as it is: as HALVES shows it, two files could get one ID
        media_id = hashlib.sha1(f"{file_info.source_path}".encode('utf-8', 'surrogatepass')).hexdigest()
        # Only the type sniffer reads media_data for a file on disk, and it looks at no more
        # than the first 8,192 bytes, so read just those instead of the whole file.
        file_data = get_signature_bytes(extraction_path)
        return _check_in_media(media_id, file_path, False, name, media_data=file_data, converted_file_path=converted_file_path,
                               force_type=force_type, force_extension=force_extension,
                               force_creation_date=force_creation_date, force_modification_date=force_modification_date)
    return None

def check_in_embedded_media(source_file, data, name="", force_type=None, force_extension=None,
                            force_creation_date=None, force_modification_date=None):
    '''
    Check in embedded media.
    Args:
        source_file: The source file path of the embedded media data.
        data: The bytes of the embedded media data.
        name: The name of the media (optional).
        force_type: The MIME type of the media (optional).
        force_extension: The extension of the media (optional).
        force_creation_date: The creation date of the media (optional).
        force_modification_date: The modification date of the media (optional).
    Returns:
        The media reference ID or None.
    '''
    if not data:
        return None
    media_id = hashlib.sha1(data).hexdigest()
    return _check_in_media(media_id, source_file, True, name, media_data=data, force_type=force_type,
                           force_extension=force_extension, force_creation_date=force_creation_date,
                           force_modification_date=force_modification_date)

_html_media_missing = set()


def _html_media_copy(extraction_path):
    '''Make the link or copy of a media file for the HTML report, if it is not there.'''
    output_params = Context.get_output_params()
    # Path gives it the separators of the system. The output folder starts with \\?\ on Windows,
    # and there a path with a / in it is not found.
    canonical_path = Path(output_params.output_folder_base, extraction_path)
    html_path = Path(output_params.html_media_folder, canonical_path.name)
    if html_path.exists():
        return
    if canonical_path.exists():
        _link_or_copy(canonical_path, html_path)
    elif canonical_path not in _html_media_missing:
        # Once for each file: many rows can name the same one.
        _html_media_missing.add(canonical_path)
        logfunc(f'The HTML report cannot show {extraction_path}: the file is not in the report folder')

def html_media_tag(media_path, mimetype, style, title=''):
    def relative_paths(source):
        # HTML report is in <report_folder>/_HTML/<artifact_name>.html
        # Media will be linked from <report_folder>/_HTML/media/<media_id>.<ext>
        # source path is the canonical path: ./media/<media_id>.<ext>
        filename = Path(source).name
        return f"media/{filename}"

    # The media name comes from the evidence, so every place it is emitted is
    # escaped: percent-encoded in src/href by safe_local_path(), which also refuses a
    # target that would leave the report folder, and HTML-escaped in title= and in the
    # fallback link text. Before this, a crafted attachment filename broke out of the
    # title attribute and ran in the examiner's report (CWE-79).
    filename = esc(Path(media_path).name)
    # An SVG or HTML file opened from its link can run a script on the examiner's computer, so
    # only a short list of types is linked. A thumbnail runs no script.
    linked = is_linked_media(Path(media_path).name)
    media_path = safe_local_path(relative_paths(media_path))

    if mimetype is None:
        mimetype = ''
    if 'video' in mimetype:
        thumb = f'<video width="320" height="240" controls="controls"><source src="{media_path}" type="video/mp4" preload="none">Your browser does not support the video tag.</video>'
    elif 'image' in mimetype:
        image_style = esc(style) if style else "max-height:300px; max-width:400px;"
        thumb = f'<img title="{esc(title)}"  src="{media_path}" style="{image_style}"></img>'
        if linked:
            thumb = f'<a href="{media_path}" target="_blank">{thumb}</a>'
        else:
            thumb += f'<br>media/{filename}'
    elif 'audio' in mimetype:
        thumb = f'<audio controls><source src="{media_path}" type="audio/ogg"><source src="{media_path}" type="audio/mpeg">Your browser does not support the audio element.</audio>'
    elif linked:
        thumb = f'<a href="{media_path}" target="_blank"> Link to {filename} file</a>'
    else:
        thumb = f'media/{filename} (not linked: a browser could run it as a web page)'
    return thumb

def _html_media_cell(media_item, style):
    '''
    The HTML for one media item in a report cell. For a HEIC that was converted or tried, also
    what could be read of it and a link to the original. One that could not be tried is no picture
    here either: most browsers cannot show HEIC.
    '''
    _html_media_copy(media_item['extraction_path'])
    state = heic_state(media_item)
    if not state and media_item['type'] in _HEIC_MIME_TYPES:
        state = {'readable': 'none', 'original': media_item['extraction_path'], 'tried': False}
    html_code = '' if state.get('readable') == 'none' else html_media_tag(
        media_item['extraction_path'], media_item['type'], style, media_item['name'])
    if not state:
        return html_code
    _html_media_copy(state['original'])
    text = heic_state_text(state)
    if text:
        html_code += ('<div style="border:2px solid #b45309; padding:2px 6px; margin-top:4px; '
                      f'max-width:400px; font-weight:bold;">{esc(text)}</div>')
    link = safe_local_path(f"media/{Path(state['original']).name}")
    # With no picture to hover over, the link carries the name.
    unreadable = state.get('readable') == 'none'
    title = f' title="{esc(media_item["name"])}"' if unreadable and media_item['name'] else ''
    return (f'{html_code}<div style="font-size:12px;">'
            f'<a href="{link}" target="_blank"{title}>Original (HEIC)</a></div>')

def get_data_list_with_media(media_header_info, data_list):
    ''' 
    For columns with media item, generate:
      - A data list with HTML code for HTML output
      - A data list with extraction path of media items for TSV, KML and Timeline exports
    '''
    html_data_list = []
    txt_data_list = []

    for data in data_list:
        html_row = list(data)
        txt_row = list(data)

        for idx, style in media_header_info.items():
            media_ref_id_cell = html_row[idx]
            if not media_ref_id_cell:
                html_row[idx] = ''
                txt_row[idx] = ''
                continue

            html_code = ''
            path_list = []

            # Handle both single items and lists of items uniformly
            media_ref_ids = media_ref_id_cell if isinstance(media_ref_id_cell, list) else [media_ref_id_cell]

            for ref_id in media_ref_ids:
                media_item = lava_get_full_media_info(ref_id)
                if not (media_item and media_item['extraction_path']):
                    continue

                # Generate the HTML tag and add the path for the text report
                html_code += _html_media_cell(media_item, style)
                path_list.append(media_item['extraction_path'])

            # Assign the generated values to the rows
            html_row[idx] = html_code
            if isinstance(media_ref_id_cell, list):
                txt_row[idx] = ' | '.join(path_list)
            else:
                txt_row[idx] = path_list[0] if path_list else ''

        html_data_list.append(tuple(html_row))
        txt_data_list.append(tuple(txt_row))

    return html_data_list, txt_data_list



def iter_data_list_with_media(media_header_info, data_list, html_output=False):
    """
    Stream rows with media reference columns converted for the requested output.
    """
    for data in data_list:
        row = list(data)

        for idx, style in media_header_info.items():
            media_ref_id_cell = row[idx]
            if not media_ref_id_cell:
                row[idx] = ''
                continue

            html_code = ''
            path_list = []
            media_ref_ids = media_ref_id_cell if isinstance(media_ref_id_cell, list) else [media_ref_id_cell]

            for ref_id in media_ref_ids:
                media_item = lava_get_full_media_info(ref_id)
                if not (media_item and media_item['extraction_path']):
                    continue

                if html_output:
                    html_code += _html_media_cell(media_item, style)
                else:
                    path_list.append(media_item['extraction_path'])

            if html_output:
                row[idx] = html_code
            elif isinstance(media_ref_id_cell, list):
                row[idx] = ' | '.join(path_list)
            else:
                row[idx] = path_list[0] if path_list else ''

        yield tuple(row)


_reported_unsafe_report_names = set()

# Tables left off their HTML page for exceeding artifact_report.HTML_TABLE_ROW_LIMIT, listed
# on the index page so an examiner sees them without opening each artifact. Mutated in
# place only: report.py imports the list itself.
html_tables_held_back = []


def record_html_table_held_back(category, artifact_name, safe_artifact_name, rows):
    """Remember a table the HTML report held back, for the index page and the run log."""
    html_tables_held_back.append({
        'category': category,
        'artifact_name': artifact_name,
        # report.generate_report names the final page from the .temphtml file this way
        'page': safe_artifact_name.replace(' ', '_') + '.html',
        'rows': rows,
    })
    logfunc(f'{artifact_name}: {rows:,} rows, above the {artifact_report.HTML_TABLE_ROW_LIMIT:,}-row '
            f'limit for HTML pages; the table is left off the page and stays in the other outputs')

def sanitize_report_name(name, kind='name'):
    """
    Replaces path separators in an artifact name or category so it is usable as a file
    or folder name.

    Artifact names become HTML/TSV/KML filenames and categories become _HTML subfolder
    names. A name such as 'Twitter/X' makes os.path.join() read the '/' as a path
    separator, so the artifact either fails to write its report or lands in an
    unintended folder, even though the parser ran fine. The original name is kept for
    display and for LAVA; only the on-disk name is rewritten.

    Args:
        name (str): The artifact name or category to make path safe.
        kind (str): What is being sanitized, used in the warning ('name' or 'category').
    Returns:
        str: The name with '/' and '\\' replaced by '_'.
    """

    safe_name = name.replace('/', '_').replace('\\', '_')
    if safe_name != name and name not in _reported_unsafe_report_names:
        _reported_unsafe_report_names.add(name)
        logfunc(f"Warning: artifact {kind} '{name}' contains a path separator. "
                f"Report files use '{safe_name}' instead; rename it to avoid the mismatch.")
    return safe_name


def artifact_processor(func):
    @wraps(func)
    def wrapper(files_found, report_folder, seeker, wrap_text):
        module_name = func.__module__.split('.')[-1]
        func_name = func.__name__
        module_file_path = inspect.getfile(func)

        all_artifacts_info = func.__globals__.get('__artifacts_v2__', {})
        artifact_info = all_artifacts_info.get(func_name, {})

        artifact_name = artifact_info.get('name', func_name)
        category = artifact_info.get('category', '')
        description = artifact_info.get('description', '')
        notes = artifact_info.get('notes', '')
        icon = artifact_info.get('artifact_icon', '')
        html_columns = artifact_info.get('html_columns', [])
        multiline_columns = artifact_info.get('multiline_columns', ())

        output_types = artifact_info.get('output_types', ['html', 'tsv', 'timeline', 'lava', 'kml'])

        Context.clear()
        Context.set_report_folder(report_folder)
        Context.set_seeker(seeker)
        Context.set_files_found(files_found)
        Context.set_artifact_info(artifact_info)
        Context.set_module_name(module_name)
        Context.set_module_file_path(module_file_path)
        Context.set_artifact_name(artifact_name)
        Context.set_artifact_func_name(func_name)

        sig = inspect.signature(func)
        try:
            if len(sig.parameters) == 1:
                artifact_result = func(Context)
            else:
                artifact_result = func(files_found, report_folder, seeker, wrap_text)
        except BaseException:
            # A streaming module has already written rows by the time it raises. Drop them
            # with the manifest entry, so the report cannot show a table that is short
            # while the run log says the artifact failed. A list-returning module that
            # raises leaves nothing behind, and this keeps the two paths alike.
            partial = Context.get_artifact_result()
            if partial is not None:
                partial.discard()
            raise

        is_artifact_result = isinstance(artifact_result, ArtifactResult)
        if is_artifact_result:
            data_headers = artifact_result.headers
            data_list = artifact_result
            source_path = artifact_result.source_path
        else:
            data_headers, data_list, source_path = artifact_result
            is_artifact_result = isinstance(data_list, ArtifactResult)
            if is_artifact_result:
                if data_list.headers is None:
                    data_list.set_headers(data_headers)
                if source_path and not data_list.source_path:
                    data_list.set_source_path(source_path)

        if data_list and not source_path:
            logfunc("No source_path provided")
        else:
            # Report extraction-relative paths, never the examiner's local filesystem
            source_path = '\n'.join(
                Context.get_relative_path(p) for p in str(source_path).split('\n'))

        if isinstance(data_list, tuple):
            data_list, html_data_list = data_list
        else:
            html_data_list = data_list
        txt_data_list = data_list

        try:
            if data_list:
                if data_headers is None:
                    raise ValueError(f"No data_headers provided for {artifact_name}")

                row_count = len(data_list)
                if row_count:
                    logfunc(f"Found {row_count:,} {'records' if row_count>1 else 'record'} for {artifact_name}")
                else:
                    logfunc(f"Processing streamed records for {artifact_name}")

                # Path separators would break (or misplace) report files, so
                # file outputs use safe names while LAVA keeps display names.
                safe_artifact_name = sanitize_report_name(artifact_name)
                safe_category = sanitize_report_name(category, 'category')
                icons.setdefault(safe_category, {safe_artifact_name: icon}).update({safe_artifact_name: icon})

                # Strip tuples from headers for HTML, TSV, and timeline
                stripped_headers = strip_tuple_from_headers(data_headers)

                # Check if headers contains a 'media' type
                media_header_info = get_media_header_info(data_headers)
                if media_header_info and not is_artifact_result:
                    # Streamed rows are checked as they are written to LAVA
                    checked_list = list(lava_blank_invalid_media_refs(data_list, media_header_info, artifact_name))
                    if html_data_list is data_list:
                        html_data_list = checked_list
                    data_list = txt_data_list = checked_list
                needs_text_or_html_data = any(
                    check_output_types(output_type, output_types)
                    for output_type in ('html', 'tsv', 'timeline', 'kml')
                )
                if media_header_info and needs_text_or_html_data:
                    html_columns.extend([data_headers[idx][0] for idx in media_header_info])
                    if not is_artifact_result:
                        if html_data_list is data_list:
                            html_data_list, txt_data_list = get_data_list_with_media(media_header_info, data_list)
                        else:
                            # The module returned its own HTML rows (#1202). Build the HTML
                            # output from those, so its formatting survives, and the text
                            # outputs from the plain rows. Media cells resolve the same way
                            # in both; a value that is not a reference leaves the cell empty.
                            html_data_list, _ = get_data_list_with_media(media_header_info, html_data_list)
                            _, txt_data_list = get_data_list_with_media(media_header_info, data_list)

                table_name = None
                object_columns = None
                inserted_count = row_count
                if is_artifact_result and data_list.is_lava_backed:
                    data_list.close()
                    table_name = data_list.table_name
                    object_columns = data_list.object_columns
                    inserted_count = data_list.row_count
                    logfunc(f"Inserted {inserted_count:,} streamed records for {artifact_name}")
                elif is_artifact_result or check_output_types('lava', output_types):
                    record_count = None if is_artifact_result else len(data_list)
                    table_name, object_columns, column_map = lava_process_artifact(category,
                                                                                   module_name,
                                                                                   artifact_name,
                                                                                   data_headers,
                                                                                   record_count,
                                                                                   func_name=func_name,
                                                                                   data_views=artifact_info.get("data_views"),
                                                                                   artifact_icon=icon,
                                                                                   source_path=source_path)
                    inserted_count = lava_insert_sqlite_data(
                        table_name,
                        data_list,
                        object_columns,
                        data_headers,
                        column_map,
                        async_write=getattr(data_list, 'async_write', False),
                        queue_size=getattr(data_list, 'queue_size', 5000),
                        label=artifact_name,
                    )
                    if is_artifact_result:
                        data_list.set_row_count(inserted_count)
                        lava_update_record_count(category, table_name, inserted_count)
                        logfunc(f"Inserted {inserted_count:,} streamed records for {artifact_name}")

                def output_rows(html_output=False):
                    rows = data_list
                    if is_artifact_result:
                        rows = lava_iter_artifact_rows(table_name, data_headers, object_columns, inserted_count)
                    if media_header_info and needs_text_or_html_data:
                        return iter_data_list_with_media(media_header_info, rows, html_output)
                    return rows

                if check_output_types('html', output_types):
                    report = artifact_report.ArtifactHtmlReport(artifact_name)
                    report.start_artifact_report(report_folder, safe_artifact_name, description, notes)
                    report.add_script()
                    full_data_locations = []
                    if check_output_types('lava', output_types):
                        full_data_locations.append(artifact_report.LAVA_DATABASE_LOCATION)
                    if check_output_types('tsv', output_types):
                        full_data_locations.append(artifact_report.tsv_export_location(safe_artifact_name))
                    # A streamed table above the row limit is held back before its rows are
                    # read out of LAVA, so the notice costs no replay.
                    held_back = report.write_artifact_data_table(
                        stripped_headers,
                        output_rows(html_output=True) if is_artifact_result else html_data_list,
                        source_path,
                        html_no_escape=html_columns,
                        html_multiline=multiline_columns,
                        row_count=inserted_count if is_artifact_result else None,
                        full_data_locations=full_data_locations)
                    report.end_artifact_report()
                    if held_back:
                        record_html_table_held_back(category, artifact_name, safe_artifact_name,
                                                    inserted_count if is_artifact_result else len(data_list))

                if check_output_types('tsv', output_types):
                    tsv_rows = output_rows() if is_artifact_result else txt_data_list if media_header_info else data_list
                    tsv(report_folder, stripped_headers, tsv_rows, safe_artifact_name)

                if check_output_types('timeline', output_types):
                    timeline_rows = output_rows() if is_artifact_result else txt_data_list if media_header_info else data_list
                    timeline(report_folder, artifact_name, timeline_rows, stripped_headers)

                if check_output_types('kml', output_types):
                    kml_rows = output_rows() if is_artifact_result else txt_data_list if media_header_info else data_list
                    kmlgen(report_folder, safe_artifact_name, kml_rows, stripped_headers)

            elif output_types != 'none':
                logfunc(f"No data found for {artifact_name}")
        finally:
            if is_artifact_result:
                data_list.cleanup()

        return data_headers, data_list, source_path
    return wrapper


def is_platform_linux():
    '''Returns True if running on Linux'''
    return sys.platform == 'linux'

def is_platform_macos():
    '''Returns True if running on macOS'''
    return sys.platform == 'darwin'

def is_platform_windows():
    '''Returns True if running on Windows'''
    return sys.platform == 'win32'

# def sanitize_file_path(filename, replacement_char='_'):
# Moved to leapp_functions.app.platform

# def sanitize_file_name(filename, replacement_char='_'):
# Moved to leapp_functions.app.platform

def get_next_unused_name(path):
    '''Checks if path exists, if it does, finds an unused name by appending -xx
       where xx=00-99. Return value is new path.
       If it is a file like abc.txt, then abc-01.txt will be the next
    '''
    folder, basename = os.path.split(path)
    ext = None
    if basename.find('.') > 0:
        basename, ext = os.path.splitext(basename)
    num = 1
    new_name = basename
    if ext != None:
        new_name += f"{ext}"
    while os.path.exists(os.path.join(folder, new_name)):
        new_name = basename + "-{:02}".format(num)
        if ext != None:
            new_name += f"{ext}"
        num += 1
    return os.path.join(folder, new_name)


def get_file_path(files_found, filename, skip=False):
    """Returns the path of the searched filename if exists or returns None"""
    try:
        for file_found in files_found:
            if skip and skip in file_found:
                continue
            if Path(file_found).match(filename):
                return file_found
    except Exception as e:  # pylint: disable=broad-exception-caught
        logfunc(f"Error: {str(e)}")
    return None        

def get_file_path_list_checking_uid(files_found, filename, position , skip=False):
    """Returns a list containing the paths of the searched filename after checking
    if the path component is an int at the specified position"""
    files_found_list = []
    try:
        for file_found in files_found:
            if skip and skip in file_found:
                continue
            if file_found.endswith(filename):
                try:
                    int(Path(file_found).parts[position])
                    files_found_list.append(file_found)
                except ValueError:
                    pass
        return files_found_list
    except Exception as e:  # pylint: disable=broad-exception-caught
        logfunc(f"Error: {str(e)}")
    return files_found_list        

def get_txt_file_content(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            file_content = file.readlines()
            return file_content
    except FileNotFoundError:
        logfunc(f"Error: File not found at {file_path}")
    except PermissionError:
        logfunc(f"Error: Permission denied when trying to read {file_path}")
    except Exception as e:  # pylint: disable=broad-exception-caught
        logfunc(f"Unexpected error reading file {file_path}: {str(e)}")
    return []

def get_binary_file_content(file_path):
    try:
        with open(file_path, "rb") as file:
            return file.read()
    except FileNotFoundError:
        logfunc(f"Error: File not found at {file_path}")
    except PermissionError:
        logfunc(f"Error: Permission denied when trying to read {file_path}")
    except Exception as e:  # pylint: disable=broad-exception-caught
        logfunc(f"Unexpected error reading file {file_path}: {str(e)}")
    return bytes()

def decode_protobuf(data, typedef=None):
    '''Decode schemaless protobuf data via the vendored blackboxprotobuf.

    Single entry point for artifacts that parse protobuf without a schema.
    Returns (values, typedef) from blackboxprotobuf.decode_message with the
    1.0.1 output contract artifacts are written against: length-delimited
    fields that are not messages decode as bytes, and fields with alternate
    typedefs split into 'N-M' keys. See scripts/blackboxprotobuf/README.md
    for why the library is vendored.

    Speculative nested-message guessing is bounded (see the note above
    decode_guess in scripts/blackboxprotobuf/lib/types/length_delim.py); when
    the bound trips, the affected ambiguous fields decode as bytes and the
    degradation is logged here rather than hanging the run.
    '''
    result = blackboxprotobuf.decode_message(data, typedef)
    from scripts.blackboxprotobuf.lib.types import length_delim
    if length_delim.budget_exceeded:
        logfunc('decode_protobuf: speculation budget exceeded; '
                'ambiguous protobuf fields returned as bytes for this blob')
    return result

def get_sqlite_db_path(path):
    if is_platform_windows():
        # An upstream caller may hand us a path normalised to forward slashes,
        # including any extended-length prefix (\\?\ becomes //?/). Windows
        # extended paths require backslashes, and '/' is never a valid filename
        # character on Windows, so restore backslashes before inspecting the
        # prefix. Without this a forward-slashed extended path matches none of
        # the checks below, falls through to the normal-path branch, and gets a
        # second \\?\ prepended (\\?\//?/D:/...), which SQLite cannot open.
        path_str = str(path).replace('/', '\\')
        if path_str.startswith('\\\\?\\UNC\\'): # UNC long path
            remainder = path_str[4:]
        elif path_str.startswith('\\\\?\\'):    # normal long path
            remainder = path_str[4:]
        elif path_str.startswith('\\\\'):       # UNC path
            remainder = '\\UNC' + path_str[1:]
        else:                                   # normal path
            # \\?\ turns off Windows path parsing, so it only works in front of
            # a full path with a drive. Resolve a relative one (admin\test\x.db,
            # \x.db or C:x.db) against the current directory first, or SQLite
            # cannot open it.
            drive, rest = ntpath.splitdrive(path_str)
            if drive and rest.startswith('\\'):
                remainder = path_str
            else:
                remainder = ntpath.abspath(path_str)
        # Encode special URI characters (e.g. '#', space) so SQLite doesn't
        # treat them as fragment delimiters or query separators. Keep ':' safe
        # so the drive letter is preserved; separators are now all backslashes.
        return "%5C%5C%3F%5C" + quote(remainder, safe=':/')
    else:
        return quote(str(path), safe='/')

def get_sqlite_db_uri_query(path):
    '''Return the URI query for a read-only open of the SQLite file at path.

    A database in WAL mode (header bytes 18 and 19 both 2) with no -wal beside
    it can only be read as the database file alone. For such a file SQLite
    either refuses a mode=ro open (Apple's SQLite 3.54.0, at the first
    statement) or creates an empty -wal and a -shm beside it, and a -wal staged
    there later is then written under another name. immutable=1 reads the file
    alone and creates neither. It is used only when there is no -wal and no
    -journal beside the file, because it ignores both, and the open is logged.'''
    path = str(path)
    try:
        with open(path, 'rb') as db_file:
            header = db_file.read(20)
    except OSError:
        return 'mode=ro'
    if (header[:16] == b'SQLite format 3\x00' and header[18:20] == b'\x02\x02'
            and not os.path.exists(path + '-wal')
            and not os.path.exists(path + '-journal')):
        logfunc(f'{short_path(path)} is in WAL mode and no -wal is beside it. Opened read-only '
                'with immutable=1, which reads the database file alone.')
        return 'mode=ro&immutable=1'
    return 'mode=ro'

SQLITE_SIDECAR_SUFFIXES = ('-wal', '-shm', '-journal')


def is_sqlite_sidecar(path):
    """True for the -wal, -shm or -journal file SQLite keeps beside a database.

    A path pattern such as '*/Foo.sqlite*' also matches these files. A sidecar is not a
    database: queried on its own it raises sqlite3.DatabaseError ('file is not a database').
    open_sqlite_db_readonly reads the -wal and -shm through the database itself, and
    sqlite_wal.WalStates finds the log at <database>-wal on disk, so neither needs the sidecar
    in the list an artifact loops over.

    Use it where an artifact picks the files it will open. Leave the 'paths' patterns
    alone: the seeker stages a sidecar only because the pattern matches it.
    """
    return str(path).lower().endswith(SQLITE_SIDECAR_SUFFIXES)


def sqlite_databases(files_found):
    """The found files that are not SQLite sidecars, as strings, in their original order."""
    return [str(f) for f in files_found if not is_sqlite_sidecar(f)]


def open_sqlite_db_readonly(path):
    '''Opens a sqlite db in read-only mode, so original db (and -wal/journal are intact)'''
    try:
        if path:
            query = get_sqlite_db_uri_query(path)
            path = get_sqlite_db_path(path)
            with sqlite3.connect(f"file:{path}?{query}", uri=True) as db:
                return db
    except sqlite3.OperationalError as e:
        logfunc(f"Error with {path}:")
        logfunc(f" - {str(e)}")
    return None

def attach_sqlite_db_readonly(path, db_name):
    '''Return the query to attach a sqlite db in read-only mode.
    path: str --> Path of the SQLite DB to attach
    db_name: str --> Name of the SQLite DB in the query'''
    query = get_sqlite_db_uri_query(path)
    path = get_sqlite_db_path(path)
    return f'''ATTACH DATABASE "file:{path}?{query}" AS {db_name}'''

class SqliteRecords:
    """The rows of one query, read as the caller iterates.

    Closes its cursor and connection when the rows run out, when a read fails,
    on close(), and when the object is dropped. `description` is the cursor's.
    """
    def __init__(self, db, cursor):
        self._db = db
        self._cursor = cursor
        self.description = cursor.description

    def __iter__(self):
        return self

    def __next__(self):
        if self._cursor is None:
            raise StopIteration
        try:
            return next(self._cursor)
        except BaseException:
            # StopIteration ends the rows; a read error still reaches the caller.
            self.close()
            raise

    def close(self):
        """Release the cursor and the connection. Safe to call more than once."""
        cursor, db = self._cursor, self._db
        self._cursor = self._db = None
        try:
            if cursor is not None:
                cursor.close()
        finally:
            if db is not None:
                db.close()

    def __del__(self):
        try:
            self.close()
        except sqlite3.Error:
            pass


def get_sqlite_db_records(path, query, attach_query=None):
    """Run a query and return its rows as a SqliteRecords, or [] when it fails.

    The query runs here, not on first iteration. The connection is closed once
    the rows are exhausted; a caller that keeps the result and stops early
    should call close() or use contextlib.closing.
    """
    db = open_sqlite_db_readonly(path)
    if db is None:
        return []
    cursor = None
    try:
        cursor = db.cursor()
        if attach_query:
            cursor.execute(attach_query)
        cursor.execute(query)
        records = SqliteRecords(db, cursor)
        db = cursor = None
        return records
    except (sqlite3.OperationalError, sqlite3.ProgrammingError) as e:
        logfunc(f"Error with {path}:")
        logfunc(f" - {str(e)}")
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            if db is not None:
                db.close()
    return []

def get_results_with_extra_sourcepath_if_needed(path_list, query, data_headers):
    multiple_source_files = len(path_list) > 1
    source_path = ""
    data_list = []
    if multiple_source_files:
        data_headers_list = list(data_headers)
        data_headers_list.append('Source Path')
        data_headers = tuple(data_headers_list)
        source_path = '\n'.join(path_list)
    elif path_list:
        source_path = path_list[0]
    for file in path_list:
        db_records = get_sqlite_db_records(file, query)
        for record in db_records:
            if multiple_source_files:
                modifiable_record = list(record)
                modifiable_record.append(Context.get_relative_path(file))
                record = tuple(modifiable_record)
            data_list.append(record)
    return data_headers, data_list, source_path

def does_column_exist_in_db(path, table_name, col_name):
    '''Checks if a specific col exists'''
    db = open_sqlite_db_readonly(path)
    col_name = col_name.lower()
    if db:
        query = f"pragma table_info('{table_name}');"
        try:
            db.row_factory = sqlite3.Row # For fetching columns by name
            cursor = db.cursor()
            cursor.execute(query)
            all_rows = cursor.fetchall()
            for row in all_rows:
                if row['name'].lower() == col_name:
                    return True
        except sqlite3.Error as ex:
            logfunc(f"Query error, query={query} Error={str(ex)}")
        finally:
            db.close()
    return False

def does_table_exist_in_db(path, table_name):
    '''Checks if a table with specified name exists in an sqlite db'''
    db = open_sqlite_db_readonly(path)
    if db:    
        try:
            query = f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'"
            cursor = db.execute(query)
            for _ in cursor:
                return True
        except sqlite3.Error as ex:
            logfunc(f"Query error, query={query} Error={str(ex)}")
        finally:
            db.close()
    return False

# The table each provider database rebuilt by ALEX (Android Logical Extractor) always holds.
ALEX_REBUILT_MAIN_TABLES = ('sms', 'calls', 'raw_contacts', 'Events')


def is_alex_rebuilt_provider_db(path):
    '''True when path is a provider database (mmssms.db, calllog.db, contacts2.db or
    calendar.db) that ALEX rebuilt from `content query` output instead of copying it
    from the device.

    ALEX's create_table declares every column TEXT and never sets user_version
    (alex.py in prosch88/ALEX, release v0.6 to commit 9ef34bf0). Of 570 copies of these
    databases swept in the Android corpus, 557 declare the main table's _id INTEGER and
    none TEXT; the other 13, Samsung calllog.db copies, have user_version 0 and no calls
    table, so user_version 0 alone is not enough (ALEAPP #2076).'''
    db = open_sqlite_db_readonly(path)
    if db is None:
        return False
    try:
        if db.execute('PRAGMA user_version').fetchone()[0] != 0:
            return False
        for table in ALEX_REBUILT_MAIN_TABLES:
            for row in db.execute(f'PRAGMA table_info("{table}")'):
                if row[1] == '_id':
                    return str(row[2]).upper() == 'TEXT'
        return False
    except sqlite3.Error as ex:
        logfunc(f'Could not check {Context.get_relative_path(path)} for an ALEX rebuild: {ex}')
        return False
    finally:
        db.close()


def alex_default_row_filter(path, table, alias=None):
    '''A SQL condition that leaves out the rows of an ALEX rebuild that are not records.

    ALEX before commit 8f27e7a writes a row of its schema defaults, with _id 0, when a
    provider returned no rows, and up to 8f27e7a a text value holding "Row: <n>" is cut
    there with the columns after it written as another _id 0 row. At ed3d41eb a line
    break followed by "Row: <n> <column>=" inside a value breaks the split of every
    row, and _id then usually holds row text instead of a number; a break that leaves
    _id a whole number is not caught (ALEAPP #2076). For an ALEX-
    rebuilt database this returns the condition that drops rows whose _id is 0 or not a
    whole number from table (named alias in the query, when given) and logs how many it
    drops. Rows with a NULL _id are kept. For any other database it returns '1', which
    keeps every row.'''
    if not is_alex_rebuilt_provider_db(path):
        return '1'
    name = alias or table
    default_rows = broken_rows = 0
    db = open_sqlite_db_readonly(path)
    if db is not None:
        try:
            default_rows, broken_rows = db.execute(
                f'''SELECT count(CASE WHEN _id = '0' THEN 1 END),
                          count(CASE WHEN _id IS NOT NULL AND _id != '0' AND
                                     (_id NOT GLOB '[0-9]*' OR _id GLOB '*[^0-9]*') THEN 1 END)
                   FROM "{table}"''').fetchone()
        except sqlite3.Error:
            default_rows = broken_rows = 0
        finally:
            db.close()
    logfunc(f'{Context.get_relative_path(path)} was rebuilt by ALEX from content provider queries; '
            f'{default_rows} row(s) of {table} with _id 0 left out')
    if broken_rows:
        logfunc(f'{Context.get_relative_path(path)}: {broken_rows} row(s) of {table} whose _id is not a '
                f'whole number left out. ALEX at ed3d41eb leaves row text in _id when it cannot split '
                f'the query output into columns. '
                f'The raw content query text, where the backup keeps it, is under extra/content_provider/.')
    return (f'("{name}"._id IS NULL OR ("{name}"._id != \'0\' AND "{name}"._id GLOB \'[0-9]*\' '
            f'AND "{name}"._id NOT GLOB \'*[^0-9]*\'))')


def null_absent_columns(path, query):
    '''Replace references to columns the database lacks with NULL.

    Apps add columns between releases, so a query written against a newer store
    names columns an older one does not have and the whole statement fails with
    "no such column", returning nothing. Substituting NULL keeps every column in
    place, which matters because artifacts consume rows positionally, and keeps
    the column's name, because they also read rows by name.

    SQLite itself names the missing column, so the query is compiled with EXPLAIN
    and whatever it objects to is replaced, repeatedly, until it compiles. That
    avoids guessing which bare words in a statement are column references, which
    no amount of regex gets reliably right. EXPLAIN compiles without running, so
    this costs nothing on a large table.

    Returns the query unchanged if the database cannot be read or the error is
    anything other than a missing column.
    '''
    db = open_sqlite_db_readonly(path)
    if not db:
        return query

    replaced = []
    try:
        for _ in range(50):                  # a query cannot need more than this
            try:
                db.execute('EXPLAIN ' + query)
                break
            except sqlite3.OperationalError as ex:
                match = re.match(r'no such column:\s*(\S+)', str(ex))
                if not match:
                    break
                reference = match.group(1)
                if reference in replaced:
                    break                    # not making progress, leave it alone
                replaced.append(reference)
                query = _null_out_column(query, reference)
            except sqlite3.Error:
                break
    finally:
        # Artifacts call this once per query, so an unclosed handle here is one
        # leak per query for the whole run rather than a one-off.
        db.close()

    if replaced:
        logfunc(f'{os.path.basename(path)}: column(s) absent from this version are reported '
                f'empty: {", ".join(sorted(replaced))}')
    return query


def _null_out_column(query, reference):
    '''Replace one column reference with NULL, keeping the output column name.

    A bare NULL renames the output column, and artifacts read rows by name, so
    where the reference is a bare select item at depth zero or directly inside
    a subquery (such as a derived table or CTE body whose innermost enclosing
    "(" begins with SELECT, or begins with WITH and has seen a SELECT at that
    depth) it becomes "NULL AS <name>". Inside a function call or other
    parenthesized expression the enclosing alias already names the column and
    a plain NULL is correct. So is any reference past the select list at its
    depth (in FROM, WHERE, GROUP BY, HAVING, ORDER BY or LIMIT), where SQLite
    does not allow an alias. WINDOW is left out: SQLite also accepts it as a
    name, and a window definition is always inside parentheses.
    Names may hold "$", and the FROM of IS [NOT] DISTINCT FROM is part of a
    comparison, so neither ends the select list.
    '''
    name = reference.split('.')[-1].strip('"[]`')
    pattern = re.compile(r'(?<![\w.])' + re.escape(reference) + r'\b'
                         r'(?P<tail>\s*(?:,|$)|\s+(?i:FROM)\b)?')
    select_keyword = re.compile(r'SELECT\b', re.IGNORECASE)
    with_keyword = re.compile(r'WITH\b', re.IGNORECASE)
    clause_keywords = {'SELECT', 'FROM', 'WHERE', 'GROUP', 'HAVING', 'ORDER', 'LIMIT'}
    query_len = len(query)
    # Each open "(" is [position, has seen SELECT, last clause keyword at its depth].
    open_parens = []
    top_clause = [None]
    prev_word = [None]
    scan_pos = 0

    def in_select_list(end):
        nonlocal scan_pos
        i = scan_pos
        while i < end:
            ch = query[i]
            if ch in ("'", '"', '`', '[', '(', ')'):
                prev_word[0] = None
            if ch in ("'", '"', '`'):
                i += 1
                while i < query_len:
                    if query[i] == ch:
                        i += 1
                        if i < query_len and query[i] == ch:
                            i += 1
                            continue
                        break
                    i += 1
            elif ch == '[':
                i += 1
                while i < query_len and query[i] != ']':
                    i += 1
                if i < query_len:
                    i += 1
            elif ch == '-' and i + 1 < query_len and query[i + 1] == '-':
                i += 2
                while i < query_len and query[i] != '\n':
                    i += 1
            elif ch == '/' and i + 1 < query_len and query[i + 1] == '*':
                i += 2
                while i + 1 < query_len and not (query[i] == '*' and query[i + 1] == '/'):
                    i += 1
                i = min(query_len, i + 2)
            elif ch == '(':
                open_parens.append([i, False, None])
                i += 1
            elif ch == ')':
                if open_parens:
                    open_parens.pop()
                i += 1
            elif ch.isalnum() or ch == '_':
                start = i
                while i < query_len and (query[i].isalnum() or query[i] in '_$'):
                    i += 1
                word = query[start:i].upper() if query[start:i].isascii() else ''
                after_distinct = prev_word[0] == 'DISTINCT'
                prev_word[0] = word
                if (i <= end and word in clause_keywords
                        and not (word == 'FROM' and after_distinct)
                        and (start == 0 or query[start - 1] != '.')):
                    frame = open_parens[-1] if open_parens else None
                    if frame is None:
                        top_clause[0] = word
                    else:
                        frame[2] = word
                        if word == 'SELECT':
                            frame[1] = True
            else:
                if not ch.isspace():
                    prev_word[0] = None
                i += 1
        scan_pos = i
        if not open_parens:
            return top_clause[0] in (None, 'SELECT')
        open_pos, has_select, clause = open_parens[-1]
        if clause not in (None, 'SELECT'):
            return False
        pos = open_pos + 1
        while pos < end:
            if query[pos].isspace():
                pos += 1
            elif query[pos] == '-' and pos + 1 < end and query[pos + 1] == '-':
                pos += 2
                while pos < end and query[pos] != '\n':
                    pos += 1
            elif query[pos] == '/' and pos + 1 < end and query[pos + 1] == '*':
                pos += 2
                while pos + 1 < end and not (query[pos] == '*' and query[pos + 1] == '/'):
                    pos += 1
                pos = min(end, pos + 2)
            else:
                break
        keyword = select_keyword.match(query, pos)
        if keyword is not None and keyword.end() <= end:
            return True
        keyword = with_keyword.match(query, pos)
        return keyword is not None and keyword.end() <= end and has_select

    def replace(match):
        tail = match.group('tail')
        if tail is None:
            return 'NULL'
        if not in_select_list(match.start()):
            return f'NULL{tail}'
        return f'NULL AS {name}{tail}'

    return pattern.sub(replace, query)


def does_view_exist_in_db(path, table_name):
    '''Checks if a table with specified name exists in an sqlite db'''
    db = open_sqlite_db_readonly(path)
    if db:
        try:
            query = f"SELECT name FROM sqlite_master WHERE type='view' AND name='{table_name}'"
            cursor = db.execute(query)
            for _ in cursor:
                return True
        except sqlite3.Error as ex:
            logfunc(f"Query error, query={query} Error={str(ex)}")
        finally:
            db.close()
    return False


def tsv(report_folder, data_headers, data_list, tsvname, source_file=None):  # pylint: disable=unused-argument
    report_folder = report_folder.rstrip('/')
    report_folder = report_folder.rstrip('\\')
    report_folder_base = os.path.dirname(os.path.dirname(report_folder))
    tsv_report_folder = os.path.join(report_folder_base, '_TSV Exports')

    if os.path.isdir(tsv_report_folder):
        pass
    else:
        os.makedirs(tsv_report_folder)
    
    with codecs.open(os.path.join(tsv_report_folder, tsvname + '.tsv'), 'a', 'utf-8-sig', HALVES) as tsvfile:
        tsv_writer = csv.writer(tsvfile, delimiter='\t')
        tsv_writer.writerow(data_headers)
        
        for i in data_list:
            tsv_writer.writerow(i)
            
def timeline(report_folder, tlactivity, data_list, data_headers):
    report_folder = report_folder.rstrip('/')
    report_folder = report_folder.rstrip('\\')
    report_folder_base = os.path.dirname(os.path.dirname(report_folder))
    tl_report_folder = os.path.join(report_folder_base, '_Timeline')

    if os.path.isdir(tl_report_folder):
        tldb = os.path.join(tl_report_folder, 'tl.db')
        db = sqlite3.connect(tldb)
        cursor = db.cursor()
        cursor.execute('''PRAGMA synchronous = EXTRA''')
        cursor.execute('''PRAGMA journal_mode = WAL''')
        db.commit()
    else:
        os.makedirs(tl_report_folder)
        # create database
        tldb = os.path.join(tl_report_folder, 'tl.db')
        db = sqlite3.connect(tldb, isolation_level = 'exclusive')
        cursor = db.cursor()
        cursor.execute(
            """
            CREATE TABLE data(key TEXT, activity TEXT, datalist TEXT)
            """
        )
        db.commit()
    
    for entry in data_list:
        # None is written blank, as the HTML and TSV show it, not as the text 'None'.
        entry = ['' if field is None else str(field) for field in entry]
        
        data_dict = dict(zip(data_headers, entry))

        data_str = json.dumps(data_dict)
        if '\\ud' in data_str:
            # an emoji or half of one, which json.dumps takes and the other outputs do not
            shown = [storable(field) for field in entry]
            if shown != entry:
                entry, data_str = shown, json.dumps(dict(zip(data_headers, shown)))
        cursor.executemany(
            "INSERT INTO data VALUES(?,?,?)", [(str(entry[0]), tlactivity, data_str)])

    db.commit()
    db.close()

def _kml_zero(value):
    '''Whether a coordinate is zero: a number equal to 0, or text that reads as one.'''
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return value == 0
    if isinstance(value, str):
        try:
            return float(value) == 0
        except ValueError:
            return False
    return False


def _kml_number(value):
    '''Whether a coordinate is a number from -180 to 180, or text that reads as one.'''
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return False
    try:
        return -180 <= float(value) <= 180
    except ValueError:
        return False


def _kml_has_point(lat, lon):
    '''Whether a row is plotted. A zero coordinate is a point on the equator or the prime
    meridian, plotted when the other coordinate is a number (or text that reads as one) and
    not also zero: apps commonly write 0, 0, as numbers or as text, when they have no fix.
    Other rows are plotted when both coordinates are set, as before. Blank, None and
    boolean coordinates are left out.'''
    if isinstance(lat, bool) or isinstance(lon, bool):
        return False
    if _kml_zero(lat):
        return _kml_number(lon) and not _kml_zero(lon)
    if _kml_zero(lon):
        return _kml_number(lat)
    return bool(lat and lon)


def kmlgen(report_folder, kmlactivity, data_list, data_headers):
    if 'Longitude' not in data_headers or 'Latitude' not in data_headers:
        return

    data = []
    kml = simplekml.Kml(open=1)    
    for row in data_list:
        modifiedDict = dict(zip(data_headers, row))
        lon = storable(modifiedDict['Longitude'])
        lat = storable(modifiedDict['Latitude'])
        times_header = "Timestamp"
        if _kml_has_point(lat, lon):
            pnt = kml.newpoint()
            times = modifiedDict.get('Timestamp','N/A')
            if times == 'N/A':
                for key, value in modifiedDict.items():
                    if isinstance(value, datetime):
                        times_header = key
                        times = value
                        break
            times = storable(times)
            pnt.name = times
            pnt.description = f"{times_header}: {times} - {kmlactivity}"
            pnt.coords = [(lon, lat)]
            # Python's text for the coordinates, as the .kml file carries: bound as floats,
            # the text SQLite stores depends on its version (see lavafuncs._python_text).
            data.append((bind_dates_as_text(times), _python_text(lat), _python_text(lon), kmlactivity))

    if len(data) > 0:
        report_folder = report_folder.rstrip('/')
        report_folder = report_folder.rstrip('\\')
        report_folder_base = os.path.dirname(os.path.dirname(report_folder))
        kml_report_folder = os.path.join(report_folder_base, '_KML Exports')
        if os.path.isdir(kml_report_folder):
            latlongdb = os.path.join(kml_report_folder, '_latlong.db')
            db = sqlite3.connect(latlongdb)
            cursor = db.cursor()
            cursor.execute('''PRAGMA synchronous = EXTRA''')
            cursor.execute('''PRAGMA journal_mode = WAL''')
            db.commit()
        else:
            os.makedirs(kml_report_folder)
            latlongdb = os.path.join(kml_report_folder, '_latlong.db')
            db = sqlite3.connect(latlongdb)
            cursor = db.cursor()
            cursor.execute(
            """
            CREATE TABLE data(timestamp TEXT, latitude TEXT, longitude TEXT, activity TEXT)
            """
                )
            db.commit()
        
        cursor.executemany("INSERT INTO data VALUES(?, ?, ?, ?)", data)
        db.commit()
        db.close()
        kml.save(os.path.join(kml_report_folder, f'{kmlactivity}.kml'))


# pylint: disable-next=pointless-string-statement
"""
Copyright 2021, CCL Forensics
Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
def utf8_in_extended_ascii(input_string, *, raise_on_unexpected=False):
    """Returns a tuple of bool (whether mis-encoded utf-8 is present) and str (the converted string)"""
    output = []  # individual characters, join at the end
    is_in_multibyte = False  # True if we're currently inside a utf-8 multibyte character
    multibytes_expected = 0
    multibyte_buffer = []
    mis_encoded_utf8_present = False
    
    def handle_bad_data(index, character):
        if not raise_on_unexpected: # not raising, so we dump the buffer into output and append this character
            output.extend(multibyte_buffer)
            multibyte_buffer.clear()
            output.append(character)
            nonlocal is_in_multibyte
            is_in_multibyte = False
            nonlocal multibytes_expected
            multibytes_expected = 0
        else:
            raise ValueError(f"Expected multibyte continuation at index: {index}")
            
    for idx, c in enumerate(input_string):
        code_point = ord(c)
        if code_point <= 0x7f or code_point > 0xf4:  # ASCII Range data or higher than you get for mis-encoded utf-8:
            if not is_in_multibyte:
                output.append(c)  # not in a multibyte, valid ascii-range data, so we append
            else:
                handle_bad_data(idx, c)
        else:  # potentially utf-8
            if (code_point & 0xc0) == 0x80:  # continuation byte
                if is_in_multibyte:
                    multibyte_buffer.append(c)
                else:
                    handle_bad_data(idx, c)
            else:  # start-byte
                if not is_in_multibyte:
                    assert multibytes_expected == 0
                    assert len(multibyte_buffer) == 0
                    while (code_point & 0x80) != 0:
                        multibytes_expected += 1
                        code_point <<= 1
                    multibyte_buffer.append(c)
                    is_in_multibyte = True
                else:
                    handle_bad_data(idx, c)
                    
        if is_in_multibyte and len(multibyte_buffer) == multibytes_expected:  # output utf-8 character if complete
            utf_8_character = bytes(ord(x) for x in multibyte_buffer).decode("utf-8")
            output.append(utf_8_character)
            multibyte_buffer.clear()
            is_in_multibyte = False
            multibytes_expected = 0
            mis_encoded_utf8_present = True
        
    if multibyte_buffer:  # if we have left-over data
        handle_bad_data(len(input_string), "")
    
    return mis_encoded_utf8_present, "".join(output)

_DEVINFO_LABELLED = re.compile(r'<b>(.*?)</b>(.*)', re.S)


def logdevinfo(message=""):
    # Callers pass "<b>label: </b>value" with the value read from the evidence. The bold
    # around the label is the only markup kept.
    labelled = _DEVINFO_LABELLED.fullmatch(message)
    if labelled:
        line = f'<b>{_html_text(labelled.group(1))}</b>{_html_text(labelled.group(2))}'
    else:
        line = _html_text(message)
    with open(OutputParameters.screen_output_file_path_devinfo, 'a', encoding='utf8', errors=HALVES) as b:
        b.write(line + '<br>' + OutputParameters.nl)


def write_device_info():
    with open(OutputParameters.screen_output_file_path_devinfo, 'a', encoding='utf8', errors=HALVES) as b:
        for category, values in identifiers.items():
            b.write('<b>--- <u>' + _html_text(category) + ' </u>---</b><br>' + OutputParameters.nl)
            b.write('<ul>' + OutputParameters.nl)
            for label, data in values.items():
                if isinstance(data, list):
                    # Handle multiple values
                    b.write('<li><b>' + _html_text(label) + ':</b><ul>' + OutputParameters.nl)
                    for item in data:
                        b.write(f'<li>{_html_text(item["value"])} <span title="{esc(str(item["source_file"]))}" style="cursor:help"><i>(Source: {_html_text(item["artifact"])})</i></span></li>' + OutputParameters.nl)
                    b.write('</ul></li>' + OutputParameters.nl)
                else:
                    # Handle single value
                    b.write(f'<li><b>{_html_text(label)}:</b> {_html_text(data["value"])} <span title="{esc(str(data["source_file"]))}" style="cursor:help"><i>(Source: {_html_text(data["artifact"])})</i></span></li>' + OutputParameters.nl)
            b.write('</ul>' + OutputParameters.nl)

def device_info(category, label, value, source_file=""):
    """
    Stores device information in the identifiers dictionary
    Args:
        category (str): The category of the information (e.g., "Device Info", "User Info")
        label (str): The label/description to use as the key
        value (str): The actual value to store
    """
    # Get the calling module's name more robustly
    try:
        frame = inspect.stack()[1]
        func_name = frame.function
    except:  # pylint: disable=bare-except
        func_name = 'unknown'
    
    values = identifiers.get(category, {})
    
    # Create value object with both the value and source module
    value_obj = {
        'value': value,
        'source_file': source_file,
        'artifact': func_name
    }
    
    if label in values:
        # If the label exists, check if it's already a list
        if isinstance(values[label], list):
            values[label].append(value_obj)
        else:
            # Convert existing single value to list with both values
            values[label] = [values[label], value_obj]
    else:
        # New label, store single value
        values[label] = value_obj
        
    identifiers[category] = values

### New timestamp conversion functions
_UNIX_EPOCH_UTC = datetime(1970, 1, 1, tzinfo=timezone.utc)

def convert_unix_ts_in_seconds(ts):
    """A Unix timestamp normalised to whole seconds, whatever sub-second unit it is stored in.

    The unit is taken from the value's magnitude and divided by the matching power of a
    thousand, keeping this module's long-standing boundary that more than ten digits means
    sub-second units. Sizing by digit count alone, as this did previously, assumed the value
    in seconds was itself ten digits, which only holds from 2001-09-09 to 2286. Outside that
    window a millisecond value was rescaled by the wrong factor, so a 1990 date read as 2170
    and a 1952 birth date as 1795, and any negative value raised ValueError from math.log10.

    Magnitude cannot separate the units close to the epoch: any value standing for an
    instant within about four months either side of it is read as the next coarser unit,
    whichever unit it was really in. A caller that knows the unit should convert it itself
    rather than rely on this.
    """
    ts = int(ts)
    magnitude = abs(ts)
    if magnitude >= 10**16:
        return ts // 1_000_000_000  # nanoseconds
    if magnitude >= 10**13:
        return ts // 1_000_000      # microseconds
    if magnitude >= 10**10:
        return ts // 1_000          # milliseconds
    return ts

def convert_unix_ts_to_utc(ts):
    if ts:
        ts = convert_unix_ts_in_seconds(ts)
        # Added to the epoch rather than passed to datetime.fromtimestamp, which the Python
        # documentation notes may raise OSError for a timestamp the platform C gmtime()
        # cannot represent. Values before 1970 are the case that reaches here.
        return _UNIX_EPOCH_UTC + timedelta(seconds=ts)
    else:
        return ts

def convert_human_ts_to_utc(ts):  #This is for timestamp in human form
    if ts:
        if '.' in ts:
            ts = ts.split('.')[0]
        dt = datetime.strptime(ts, '%Y-%m-%d %H:%M:%S')  #Make it a datetime object
        return dt.replace(tzinfo=timezone.utc)  #Make it UTC
    else:
        return ts

def convert_local_to_utc(local_timestamp_str):
    # Parse the timestamp string with timezone offset, ex. 2023-10-27 18:18:29-0400
    local_timestamp = datetime.strptime(local_timestamp_str, "%Y-%m-%d %H:%M:%S%z")
    
    # Convert to UTC timestamp
    utc_timestamp = local_timestamp.astimezone(timezone.utc)
    
    # Return the UTC timestamp
    return utc_timestamp

def convert_time_obj_to_utc(ts):
    timestamp = ts.replace(tzinfo=timezone.utc)
    return timestamp

def convert_utc_human_to_timezone(utc_time, time_offset): 
    #fetch the timezone information
    tz_info = pytz.timezone(time_offset)
    
    #convert utc to timezone
    timezone_time = utc_time.astimezone(tz_info)
    
    #return the converted value
    return timezone_time

# NSDate.distantPast and NSDate.distantFuture as Cocoa seconds, read from Foundation on macOS.
# timestampsconv reports the exact values blank like an absent date, as iLEAPP's Cocoa
# converters do. A real date stored as exactly 4001-01-01 00:00:00 UTC is the same value as
# distantFuture and is blanked too. distantPast is 0000-12-30 in Python's proleptic Gregorian
# calendar (Foundation calls it 0001-01-01), two days before datetime.min, so it used to raise
# ValueError.
COCOA_DISTANT_PAST = -63114076800
COCOA_DISTANT_FUTURE = 63113904000

def timestampsconv(webkittime):
    if webkittime in (COCOA_DISTANT_PAST, COCOA_DISTANT_FUTURE):
        return ''
    # Accepts Cocoa seconds (since 2001-01-01 UTC) as an int or float; bool counts as an int.
    # The value is added to the epoch rather than passed to datetime.fromtimestamp, which
    # depends on the platform's gmtime (on Windows it fails before 1970 and after the year
    # 3000), so every platform returns the same UTC-aware datetime. A finite number whose
    # result datetime cannot hold, inf, -inf and nan raise ValueError. Other types, such as
    # None, str and bytes, raise TypeError.
    try:
        return _UNIX_EPOCH_UTC + timedelta(seconds=webkittime + 978307200)
    except OverflowError as exc:
        raise ValueError(str(exc)) from exc

def convert_ts_human_to_utc(ts): #This is for timestamp in human form
    if '.' in ts:
        ts = ts.split('.')[0]
        
    dt = datetime.strptime(ts, '%Y-%m-%d %H:%M:%S') #Make it a datetime object
    timestamp = dt.replace(tzinfo=timezone.utc) #Make it UTC
    return timestamp

def convert_ts_int_to_utc(ts): #This int timestamp to human format & utc
    timestamp = datetime.fromtimestamp(ts, tz=timezone.utc)
    return timestamp


def abxread(in_path,
            multi_root):  # multi_root should be False under most circumstances. File with no root tags set the multi_root argument to True.

    """
    Copyright 2021-2022, CCL Forensics
    Permission is hereby granted, free of charge, to any person obtaining a copy of
    this software and associated documentation files (the "Software"), to deal in
    the Software without restriction, including without limitation the rights to
    use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
    of the Software, and to permit persons to whom the Software is furnished to do
    so, subject to the following conditions:
    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.
    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.
    """

    import base64
    import enum
    import struct
    import typing
    import xml.etree.ElementTree as etree

    __version__ = "0.2.0"  # pylint: disable=unused-variable
    __description__ = "Python module to convert Android ABX binary XML files"  # pylint: disable=unused-variable
    __contact__ = "Alex Caithness"  # pylint: disable=unused-variable

    # See: base/core/java/com/android/internal/util/BinaryXmlSerializer.java

    class AbxDecodeError(Exception):
        pass

    class XmlType(enum.IntEnum):
        # These first constants are from: libcore/xml/src/main/java/org/xmlpull/v1/XmlPullParser.java
        # most of them are unused, but here for completeness
        START_DOCUMENT = 0
        END_DOCUMENT = 1
        START_TAG = 2
        END_TAG = 3
        TEXT = 4
        CDSECT = 5
        ENTITY_REF = 6
        IGNORABLE_WHITESPACE = 7
        PROCESSING_INSTRUCTION = 8
        COMMENT = 9
        DOCDECL = 10

        ATTRIBUTE = 15

    class DataType(enum.IntEnum):
        TYPE_NULL = 1 << 4
        TYPE_STRING = 2 << 4
        TYPE_STRING_INTERNED = 3 << 4
        TYPE_BYTES_HEX = 4 << 4
        TYPE_BYTES_BASE64 = 5 << 4
        TYPE_INT = 6 << 4
        TYPE_INT_HEX = 7 << 4
        TYPE_LONG = 8 << 4
        TYPE_LONG_HEX = 9 << 4
        TYPE_FLOAT = 10 << 4
        TYPE_DOUBLE = 11 << 4
        TYPE_BOOLEAN_TRUE = 12 << 4
        TYPE_BOOLEAN_FALSE = 13 << 4

    class AbxReader:
        MAGIC = b"ABX\x00"
        # Two 3-byte surrogates that stand for one character above U+FFFF, and any single surrogate.
        SURROGATE_PAIR = re.compile(rb"\xed[\xa0-\xaf][\x80-\xbf]\xed[\xb0-\xbf][\x80-\xbf]")
        SURROGATE = re.compile(rb"\xed[\xa0-\xbf][\x80-\xbf]")

        def _read_raw(self, length):
            buff = self._stream.read(length)
            if len(buff) < length:
                raise ValueError(f"couldn't read enough data at offset: {self._stream.tell() - len(buff)}")
            return buff

        def _read_byte(self):
            buff = self._read_raw(1)
            return buff[0]

        def _read_unsigned_short(self):
            # Lengths and interned references are unsigned: FastDataInput.java in frameworks/base at
            # cebf5c06997b64f4e47a1611edb5f97044509d76 (Android 12), lines 131 and 156.
            buff = self._read_raw(2)
            return struct.unpack(">H", buff)[0]

        def _read_int(self):
            buff = self._read_raw(4)
            return struct.unpack(">i", buff)[0]

        def _read_long(self):
            buff = self._read_raw(8)
            return struct.unpack(">q", buff)[0]

        def _read_float(self):
            buff = self._read_raw(4)
            return struct.unpack(">f", buff)[0]

        def _read_double(self):
            buff = self._read_raw(8)
            return struct.unpack(">d", buff)[0]

        def _read_string_raw(self):
            length = self._read_unsigned_short()
            return self._decode_string(self._read_raw(length))

        @staticmethod
        def _join_surrogates(match):
            text = match.group().decode("utf-8", "surrogatepass")
            return text.encode("utf-16-le", "surrogatepass").decode("utf-16-le").encode("utf-8")

        def _decode_string(self, buff):
            """
            Decode a string as Android writes it: UTF-8, except that a NUL is C0 80 and half of a surrogate
            pair on its own is 3 bytes (ConvertUtf16ToModifiedUtf8 in ART, libdexfile/dex/utf.cc at
            8d44c3d61d4bde412f06190cd4acc4afc2ea469c, Android 12). Java's own modified UTF-8 also writes a
            character above U+FFFF as two 3-byte surrogates, so a pair is joined.

            Whatever is still not a character becomes U+FFFD and the string is counted in replaced_strings.
            """
            try:
                return buff.decode("utf-8")
            except UnicodeDecodeError:
                pass
            buff = self.SURROGATE_PAIR.sub(self._join_surrogates, buff.replace(b"\xc0\x80", b"\x00"))
            try:
                return buff.decode("utf-8")
            except UnicodeDecodeError:
                self.replaced_strings += 1
                # Python cannot write a lone surrogate to a report or a database.
                return self.SURROGATE.sub("\ufffd".encode("utf-8"), buff).decode("utf-8", "replace")

        def _read_interned_string(self):
            reference = self._read_unsigned_short()
            if reference == 0xffff:
                value = self._read_string_raw()
                self._interned_strings.append(value)
            else:
                value = self._interned_strings[reference]
            return value

        def __init__(self, stream: typing.BinaryIO):
            self._interned_strings = []
            self._stream = stream
            self.replaced_strings = 0

        def read(self, *, is_multi_root=False):
            """
            Read the ABX file
            :param is_multi_root: some xml files on Android contain multiple root elements making reading them using a
            document model problematic. For these files, set is_multi_root to True and the output ElementTree will wrap
            the elements in a single "root" element.
            :return: ElementTree representation of the data.
            """
            magic = self._read_raw(len(AbxReader.MAGIC))
            if magic != AbxReader.MAGIC:
                raise ValueError(f"Invalid magic. Expected {AbxReader.MAGIC.hex()}; got: {magic.hex()}")

            # document_opened = False
            document_opened = True
            root_closed = False
            root = None
            element_stack = []  # because ElementTree doesn't support parents we maintain a stack
            if is_multi_root:
                root = etree.Element("root")
                element_stack.append(root)

            while True:
                # Read the token. This gives us the XML data type and the raw data type.
                token_raw = self._stream.read(1)
                if not token_raw:
                    break
                token = token_raw[0]

                data_start_offset = self._stream.tell()

                # The lower nibble gives us the XML type. This is mostly defined in XmlPullParser.java, other than
                # ATTRIBUTE which is from BinaryXmlSerializer
                xml_type = token & 0x0f
                if xml_type == XmlType.START_DOCUMENT:
                    # Since Android 13, START_DOCUMENT can essentially be considered no-op as it's implied by the reader to
                    # always be present (regardless of whether it is).
                    if token & 0xf0 != DataType.TYPE_NULL:
                        raise AbxDecodeError(
                            f"START_DOCUMENT with an invalid data type at offset {data_start_offset - 1}")
                    # if document_opened:
                    # if not root_closed:
                    #     raise AbxDecodeError(f"Unexpected START_DOCUMENT at offset {data_start_offset - 1}")
                    document_opened = True

                elif xml_type == XmlType.END_DOCUMENT:
                    if token & 0xf0 != DataType.TYPE_NULL:
                        raise AbxDecodeError(
                            f"END_DOCUMENT with an invalid data type at offset {data_start_offset - 1}")
                    if not (len(element_stack) == 0 or (len(element_stack) == 1 and is_multi_root)):
                        raise AbxDecodeError(f"END_DOCUMENT with unclosed elements at offset {data_start_offset - 1}")
                    if not document_opened:
                        raise AbxDecodeError(f"END_DOCUMENT before document started at offset {data_start_offset - 1}")
                    break

                elif xml_type == XmlType.START_TAG:
                    if token & 0xf0 != DataType.TYPE_STRING_INTERNED:
                        raise AbxDecodeError(f"START_TAG with an invalid data type at offset {data_start_offset - 1}")
                    if not document_opened:
                        raise AbxDecodeError(f"START_TAG before document started at offset {data_start_offset - 1}")
                    if root_closed:
                        raise AbxDecodeError(
                            f"START_TAG after root was closed started at offset {data_start_offset - 1}")

                    tag_name = self._read_interned_string()
                    if len(element_stack) == 0:
                        element = etree.Element(tag_name)
                        element_stack.append(element)
                        root = element
                    else:
                        element = etree.SubElement(element_stack[-1], tag_name)
                        element_stack.append(element)

                elif xml_type == XmlType.END_TAG:
                    if token & 0xf0 != DataType.TYPE_STRING_INTERNED:
                        raise AbxDecodeError(f"END_TAG with an invalid data type at offset {data_start_offset}")
                    if len(element_stack) == 0 or (is_multi_root and len(element_stack) == 1):
                        raise AbxDecodeError(f"END_TAG without any elements left at offset {data_start_offset}")

                    tag_name = self._read_interned_string()
                    if element_stack[-1].tag != tag_name:
                        raise AbxDecodeError(
                            f"Unexpected END_TAG name at {data_start_offset}. "
                            f"Expected: {element_stack[-1].tag}; got: {tag_name}")

                    last = element_stack.pop()
                    if len(element_stack) == 0:
                        root_closed = True
                        root = last
                elif xml_type == XmlType.TEXT:
                    value = self._read_string_raw()
                    if len(element_stack[-1]):
                        if len(value.strip()) == 0:  # layout whitespace can be safely discarded
                            continue
                        raise NotImplementedError("Can't deal with elements with mixed text and element contents")

                    if element_stack[-1].text is None:
                        element_stack[-1].text = value
                    else:
                        element_stack[-1].text += value
                elif xml_type == XmlType.ATTRIBUTE:
                    if len(element_stack) == 0 or (is_multi_root and len(element_stack) == 1):
                        raise AbxDecodeError(f"ATTRIBUTE without any elements left at offset {data_start_offset}")

                    attribute_name = self._read_interned_string()

                    if attribute_name in element_stack[-1].attrib:
                        raise AbxDecodeError(f"ATTRIBUTE name already in target element at offset {data_start_offset}")

                    data_type = token & 0xf0

                    if data_type == DataType.TYPE_NULL:
                        value = None  # remember to output xml as "null"
                    elif data_type == DataType.TYPE_BOOLEAN_TRUE:
                        # value = True  # remember to output xml as "true"
                        value = "true"
                    elif data_type == DataType.TYPE_BOOLEAN_FALSE:
                        # value = False  # remember to output xml as "false"
                        value = "false"
                    elif data_type == DataType.TYPE_INT:
                        value = self._read_int()
                    elif data_type == DataType.TYPE_INT_HEX:
                        value = f"{self._read_int():x}"  # don't do this conversion in dict
                    elif data_type == DataType.TYPE_LONG:
                        value = self._read_long()
                    elif data_type == DataType.TYPE_LONG_HEX:
                        value = f"{self._read_long():x}"  # don't do this conversion in dict
                    elif data_type == DataType.TYPE_FLOAT:
                        value = self._read_float()
                    elif data_type == DataType.TYPE_DOUBLE:
                        value = self._read_double()
                    elif data_type == DataType.TYPE_STRING:
                        value = self._read_string_raw()
                    elif data_type == DataType.TYPE_STRING_INTERNED:
                        value = self._read_interned_string()
                    elif data_type == DataType.TYPE_BYTES_HEX:
                        length = self._read_unsigned_short()
                        value = self._read_raw(length)
                        value = value.hex()  # skip this step for dict
                    elif data_type == DataType.TYPE_BYTES_BASE64:
                        length = self._read_unsigned_short()
                        value = self._read_raw(length)
                        value = base64.encodebytes(value).decode().strip()
                    else:
                        raise AbxDecodeError(f"Unexpected attribute datatype at offset: {data_start_offset}")

                    element_stack[-1].attrib[attribute_name] = str(value)
                else:
                    raise NotImplementedError(f"unexpected XML type: {xml_type}")

            if not (root_closed or (is_multi_root and len(element_stack) == 1 and element_stack[0] is root)):
                raise AbxDecodeError("Elements still in the stack when completing the document")

            if root is None:
                raise AbxDecodeError("Document was never assigned a root element")

            tree = etree.ElementTree(root)

            return tree

    with open(in_path, "rb") as f:
        reader = AbxReader(f)
        doc = reader.read(is_multi_root=multi_root)
        if reader.replaced_strings:
            logfunc(f'{Context.get_relative_path(str(in_path))}: {reader.replaced_strings} stored string(s) held bytes '
                    'that are not readable text. Each unreadable part is shown as U+FFFD.')
        # print(etree.tostring(doc.getroot()).decode())
    return doc


def checkabx(in_path):
    MAGIC = b"ABX\x00"
    with open(in_path, "rb") as f:
        magic = f.read(4)

    if magic != MAGIC:
        return (False)
    else:
        return (True)
