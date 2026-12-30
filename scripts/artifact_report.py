import html
import os
import sys
from scripts.html_parts import *
from scripts.html_safe import esc
from scripts.utf16_halves import HALVES
from leapp_functions import leapp
from leapp_functions.app.platform import short_path

# Rows above which write_artifact_data_table leaves the table off the page and writes a
# notice pointing at the LAVA database and the TSV export instead. Measured 2026-09-19 on
# a 16-column messages page in Chromium: 25,000 rows were usable 5.9 s after opening,
# 50,000 in 11.3 s and 100,000 in 25.8 s with the browser holding 1.7 GB for the page; at
# 150,000 the table script failed with "Maximum call stack size exceeded" inside jQuery,
# the loading spinner never cleared and the browser held 9 GB. The main script sets this
# from --html_row_limit; 0 turns the limit off.
HTML_TABLE_ROW_LIMIT = 50000

LAVA_DATABASE_LOCATION = ('the LAVA database (<code>_lava_artifacts.db</code> in the report '
                          'folder, opened with LAVA)')


# The pages start_artifact_report opened, in order. report.py makes report pages from these
# only: the report folder also holds copies of the evidence, whose names prove nothing.
_opened_pages = []


def take_opened_pages(report_folder_base):
    """The pages opened under this report folder that are still there, each once, sorted by
    folder and then by name. The list is emptied, so a later run in the same process starts
    with its own pages."""
    base = os.path.join(os.path.abspath(report_folder_base), '')
    pages = {page for page in _opened_pages if page.startswith(base) and os.path.isfile(page)}
    _opened_pages.clear()
    return sorted(pages, key=os.path.split)


def set_html_row_limit(limit):
    """Set the row limit for HTML tables; 0 turns it off."""
    global HTML_TABLE_ROW_LIMIT  # pylint: disable=global-statement
    HTML_TABLE_ROW_LIMIT = max(0, int(limit))


def cell_html(value, header, html_no_escape, html_multiline):
    """One cell's markup. Only the page changes: the stored value keeps its plain newlines."""
    text = str(value) if value not in [None, 'N/A'] else ''
    if header in html_no_escape:
        return text
    escaped = html.escape(text)
    if header not in html_multiline:
        return escaped
    return escaped.replace('\r\n', '\n').replace('\r', '\n').replace('\n', '<br>')


def tsv_export_location(tsv_name):
    """Describe an artifact's TSV export for the held-back table notice."""
    return f'the TSV export <code>_TSV Exports/{html.escape(tsv_name)}.tsv</code>'


def notes_section(notes):
    """An artifact's notes as a collapsed section, or '' when it has none.

    Notes are plain text and are escaped: many hold placeholders such as <account>.
    """
    text = str(notes or '').strip()
    if not text:
        return ''
    return body_main_data_notes.format(html.escape(text))


def table_held_back_notice(num_entries, row_limit, full_data_locations=None):
    """The notice written in place of a table that exceeds the row limit."""
    if full_data_locations:
        where = ' and in '.join(full_data_locations)
    else:
        where = "the report's other outputs, such as the LAVA database and the TSV export"
    return (f'<p class="note note-warning">This table has {num_entries:,} rows, above the '
            f'{row_limit:,}-row limit for HTML report pages, so it is not shown here. The '
            f'complete rows are in {where}. Run with <code>--html_row_limit 0</code> to write '
            f'it anyway.</p>')


class ArtifactHtmlReport:

    def __init__(self, artifact_name, artifact_category=''):
        self.report_file = None
        self.report_file_path = ''
        self.script_code = ''
        self.artifact_name = artifact_name
        self.artifact_category = artifact_category # unused

    def __del__(self):
        if self.report_file:
            self.end_artifact_report()

    def start_artifact_report(self, report_folder, artifact_file_name, artifact_description='', artifact_notes=''):
        '''Creates the report HTML file and writes the artifact name as a heading'''
        page = os.path.abspath(os.path.join(report_folder, f'{artifact_file_name}.temphtml'))
        self.report_file = open(page, 'w', encoding='utf8', errors=HALVES)
        _opened_pages.append(page)
        self.report_file.write(page_header.format(f'{leapp.name} - {esc(self.artifact_name)} report'))
        self.report_file.write(body_start.format(f'{leapp.name} {leapp.version}'))
        self.report_file.write(body_sidebar_setup)
        self.report_file.write(body_sidebar_dynamic_data_placeholder) # placeholder for sidebar data
        self.report_file.write(body_sidebar_trailer)
        self.report_file.write(body_main_header)
        self.report_file.write(body_main_data_title.format(f'{esc(self.artifact_name)} report', artifact_description))
        self.report_file.write(notes_section(artifact_notes))
        self.report_file.write(body_spinner) # Spinner till data finishes loading

    def add_script(self, script=''):
        '''Adds a default script or the script supplied'''
        if script:
            self.script_code += script + nav_bar_script_footer
        else:
            self.script_code += default_responsive_table_script + nav_bar_script_footer

    def write_artifact_data_table(
        self,
        data_headers,
        data_list,
        source_path,
        write_total=True,
        write_location=True,
        html_escape=True,
        cols_repeated_at_bottom=True,
        table_responsive=True,
        table_style='',
        table_id='dtBasicExample',
        html_no_escape=[],
        row_count=None,
        row_limit=None,
        full_data_locations=None,
        html_multiline=()
    ):
        ''' Writes info about data, then writes the table to html file
            Parameters
            ----------
            data_headers   : List/Tuple of table column names

            data_list      : List/Tuple of lists/tuples which contain rows of data

            source_path    : Source path of data

            write_total    : Toggles whether to write out a line of total rows written

            write_location : Toggles whether to write the location of data source

            html_escape    : If True (default), then html special characters are encoded

            cols_repeated_at_bottom : If True (default), then col names are also at the bottom of the table

            table_responsive : If True (default), div class is table_responsive

            table_style    : Specify table style like "width: 100%;"

            table_id       : Specify an identifier string, which will be referenced in javascript

            html_no_escape  : if html_escape=True, list of columns not to escape

            html_multiline  : columns still escaped, whose line breaks show as <br> on the page

            row_count       : Optional precomputed row count for streaming data_list iterables
            row_limit      : Rows above which the table is left off the page and a notice
                             written instead; None uses HTML_TABLE_ROW_LIMIT, 0 means no limit

            full_data_locations : HTML fragments naming where the complete rows are, for
                             the notice (see LAVA_DATABASE_LOCATION and tsv_export_location)

            Returns True when the table was held back, False when it was written.
        '''
        if (not self.report_file):
            raise ValueError('Output report file is closed/unavailable!')

        num_entries = row_count if row_count is not None else len(data_list)
        if write_total:
            self.write_minor_header(f'Total number of entries: {num_entries}', 'h6')
        if write_location:
            if sys.platform == 'win32':
                source_path = source_path.replace('/', '\\')
            self.write_lead_text(f'{self.artifact_name} located at: {short_path(source_path)}')

        self.report_file.write('<br />')

        if row_limit is None:
            row_limit = HTML_TABLE_ROW_LIMIT
        if row_limit and num_entries > row_limit:
            self.report_file.write(table_held_back_notice(num_entries, row_limit, full_data_locations))
            return True

        if table_responsive:
            self.report_file.write("<div class='table-responsive'>")

        table_head = '<table id="{}" class="table table-striped table-bordered table-xsm" cellspacing="0" {}>' \
                     '<thead>'.format(table_id, (f'style="{table_style}"') if table_style else '')
        self.report_file.write(table_head)
        self.report_file.write(
            '<tr>' + ''.join(('<th class="th-sm">{}</th>'.format(html.escape(str(x))) for x in data_headers)) + '</tr>')
        self.report_file.write('</thead><tbody>')

        if html_escape:
            for row in data_list:
                if html_no_escape or html_multiline:
                    self.report_file.write('<tr>' + ''.join(
                        '<td>{}</td>'.format(cell_html(x, h, html_no_escape, html_multiline))
                        for x, h in zip(row, data_headers)) + '</tr>')
                else:
                    self.report_file.write('<tr>' + ''.join(
                        ('<td>{}</td>'.format(html.escape(str(x) if x not in [None, 'N/A'] else '')) for x in
                         row)) + '</tr>')
        else:
            for row in data_list:
                self.report_file.write('<tr>' + ''.join( ('<td>{}</td>'.format(str(x) if x not in [None, 'N/A'] else '') for x in row) ) + '</tr>')
        
        self.report_file.write('</tbody>')
        if cols_repeated_at_bottom:
            self.report_file.write('<tfoot><tr>' + ''.join(
                ('<th>{}</th>'.format(html.escape(str(x))) for x in data_headers)) + '</tr></tfoot>')
        self.report_file.write('</table>')
        if table_responsive:
            self.report_file.write("</div>")
        return False

    def add_section_heading(self, heading, size='h2'):
        heading = html.escape(heading)
        data = '<div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">' \
               '    <{0} class="{0}">{1}</{0}>' \
               '</div>'
        self.report_file.write(data.format(size, heading))

    def write_minor_header(self, heading, heading_tag=''):
        heading = html.escape(heading)
        if heading_tag:
            self.report_file.write(f'<{heading_tag}>{heading}</{heading_tag}>')
        else:
            self.report_file.write(f'<h3 class="h3">{heading}</h3>')

    def write_lead_text(self, text):
        '''Writes a line of plain text above the table. It is escaped: it holds paths from the evidence.'''
        self.report_file.write(f'<p class="lead">{esc(text)}</p>')

    def write_raw_html(self, code):
        self.report_file.write(code)

    def end_artifact_report(self):
        if self.report_file:
            self.report_file.write(body_main_trailer + body_end + self.script_code + page_footer)
            self.report_file.close()
            self.report_file = None

    # Add image to artifact
    def add_image_file(self, param, param1, param2, secondImage=False):
        # break line
        self.report_file.write('<br/><hr>')
        # Heading
        self.report_file.write(f'<h3 class="h3 text-center mb-3">{param2}</h3>')
        # Image centered
        if secondImage:
            self.report_file.write(
                f'<img src="{param}" alt="{param1}" title="{param2}" class="img-fluid mx-auto d-block"/>')
        else:
            self.report_file.write(
                f'<img src="{param}" alt="{param1}" title="{param2}" id="chartImage" class="img-fluid mx-auto d-block"/>')

    # Add Map Element to artifact
    def add_map(self, param):
        self.report_file.write(f'{param}')

    # Add Chart Element to artifact
    def add_chart(self, height=400):
        # break line
        self.report_file.write('<br/><hr>')
        # Heading
        self.report_file.write(f'<h3 class="h3 text-center mb-3">Data Chart</h3>')
        self.report_file.write(f'<div style="height:{height}px;" class="d-flex justify-content-center">')
        # Chart
        self.report_file.write(f'<canvas id="myChart"></canvas>')
        self.report_file.write('</div>')

    # Add JSON Element to artifact
    def add_json_to_artifact(self, param, param1, hidden=True, idJ='', gcm=False):
        # Div
        if not gcm:
            if hidden:
                self.report_file.write(f'<div id="{idJ}" class="jsonBlock" style="display:none">')
            else:
                self.report_file.write(f'<div id="{idJ}" class="jsonBlock">')
            # break line
            self.report_file.write('<br/><hr>')
            # Heading
            self.report_file.write(f'<h3 class="h3 text-center mb-3">{param}</h3>')
            # Image centered
            self.report_file.write(f'<pre><code>{param1}</code></pre>')
            # Div
            self.report_file.write('</div>')
        else:
            self.report_file.write(f'<div class="jsonBlock">')
            # break line
            self.report_file.write('<br/><hr>')
            # Heading
            self.report_file.write(f'<h3 class="h3 text-center mb-3">{param}</h3>')
            # Image centered
            self.report_file.write(f'<pre><code id="jsonCode">{param1}</code></pre>')
            # Div
            self.report_file.write('</div>')
            self.report_file.write('<script>hljs.highlightAll();</script>')

        # Function to create invisible elment to store data

    # Function to create a filter for the datatable
    def filter_by_date(self, id, col1):
        # Row with 2 columns
        self.report_file.write('<div class="row">')
        # Column 1
        self.report_file.write('<div class="col-md-6">')
        # Date picker 1 with default value
        self.report_file.write('<div class="form-group">')
        self.report_file.write('<label for="dateFrom">From</label>')
        self.report_file.write('<input type="date" class="form-control" id="dateFrom" value="2019-01-01">')
        self.report_file.write('</div>')
        # Column 1
        self.report_file.write('</div>')

        # Column 2
        self.report_file.write('<div class="col-md-6">')
        # Date picker 2 with default value
        self.report_file.write('<div class="form-group">')
        self.report_file.write('<label for="dateTo">To</label>')
        self.report_file.write('<input type="date" class="form-control" id="dateTo">')
        self.report_file.write('</div>')
        # Column 2
        self.report_file.write('</div>')
        # Row
        self.report_file.write('</div>')

        # Add JS to filter data only after jquery is loaded
        self.script_code += f"""<script>
           $(document).ready(function() {{
               var table = $('#{id}').DataTable();
               //Put current date in dateTo
               var today = new Date();
               var dd = today.getDate();
               var mm = today.getMonth()+1; //January is 0!
               var yyyy = today.getFullYear();
               if(dd<10){{
                   dd='0'+dd
               }}
               if(mm<10){{
                   mm='0'+mm
               }}
               today = yyyy+'-'+mm+'-'+dd;
               $('#dateTo').val(today);
               // All data above or equal to dateFrom and below or equal to dateTo
               $.fn.dataTable.ext.search.push(
                   function(settings, data, dataIndex) {{
                       var dateFrom = new Date($('#dateFrom').val());
                       var dateTo = new Date($('#dateTo').val());
                       var date = new Date(data[{col1}]);
                       if (dateFrom <= date && date <= dateTo) {{
                           return true;
                       }}
                       return false;
                   }}
               );
               // Event listener to the two range filtering inputs to redraw on input
               $('#dateFrom, #dateTo').change(function() {{
                   table.draw();
               }});
           }});
           </script>
           """

    # Function to add a heatmap to the artifact
    def add_heat_map(self, json):
        # year input
        self.report_file.write('<div class="row">')
        self.report_file.write('<div class="col-md-2">')
        self.report_file.write('<div class="form-group">')
        self.report_file.write('<label for="year">Year</label>')
        self.report_file.write(
            '<input type="number" class="form-control" id="year" value="2022" onchange="changeYear(this)">')
        self.report_file.write('</div>')
        self.report_file.write('</div>')
        self.report_file.write('</div>')
        # break line
        # Heading
        self.report_file.write(f'<h3 class="h3 text-center mb-3">Nº Activities</h3>')
        # Image centered
        self.report_file.write(f'<div id="heatmap" class="overflow-auto d-flex justify-content-center"></div><br>')
        self.report_file.write(
            f'<a class="btn btn-sm btn-secondary ml-xs" href="#" onclick="previous()">← Previous</a>')
        self.report_file.write(
            f'<a class="btn btn-sm btn-secondary ml-xs" href="#" onclick="next()">Next →</a>')
        self.report_file.write('<br/><hr>')
        # heatmap function
        self.script_code += f"""<script>
           $(document).ready(function() {{
           heatMap({json});
           }});
           </script>
           """

    # Function to add a chart to the artifact using a script call
    def add_chart_script(self, id, type, data, labels, title, xLabel, yLabel):
        self.script_code += f"""<script>
           createChart('{id}', '{type}', {data}, {labels}, '{title}', '{xLabel}', '{yLabel}');
           </script>
           """

    #Fucntion to add a timeline to the artifact
    def add_timeline(self, id, dataDict):
        self.report_file.write(f'<div class="timeline" data-vertical-start-position="right" data-vertical-trigger="150px" id="{id}" hidden>')
        self.report_file.write('<div class="timeline__wrap">')
        self.report_file.write('<div class="timeline__items">')
        for data in dataDict:
            self.report_file.write('<div class="timeline__item">')
            self.report_file.write('<div class="timeline__content">')
            self.report_file.write(
                f'<h2>{data["time"]} <i class="{data["type"]}" style="padding-left: 10px"></i></h2>')
            self.report_file.write(f'<p>{data["text"]}</p>')
            self.report_file.write('</div>')
            self.report_file.write('</div>')
        self.report_file.write('</div>')
        self.report_file.write('</div>')
        self.report_file.write('</div>')

    # Function to add a timeline script to the artifact
    def add_timeline_script(self):
        self.script_code += f"""<script>
            $(document).ready(function() {{
                $('.timeline').timeline();
            }});
            </script>
            """

    # Function to add a chat window to the artifact
    def add_chat(self):
        self.report_file.write('<div class="container py-5">')
        self.report_file.write('<div class="row d-flex justify-content-center">')
        self.report_file.write('<div class="col-md-8 col-lg-6 col-xl-4">')
        self.report_file.write('<div class="card" id="chat">')
        self.report_file.write('<div class="card-header d-flex justify-content-center align-items-center p-3 bg-dark text-white border-bottom-0">')
        self.report_file.write('<p class="mb-0 fw-bold" id="title">Chat</p>')
        self.report_file.write('</div>')
        self.report_file.write('<div class="card-body" id="text-area">')
        self.report_file.write('</div>')
        self.report_file.write('</div>')
        self.report_file.write('</div>')
        self.report_file.write('</div>')
        self.report_file.write('</div>')

    # Function to add a empty element with the data to be added later (roundabout way to add data to the chat)
    def add_chat_invisble(self, id, text):
        self.report_file.write(f'<div id="{id}" hidden>{text}</div>')

    def add_chat_window(self, head, body):
        self.report_file.write('<div id="chatmaster">')
        self.report_file.write('<div class="chathead">')
        self.report_file.write(f'{head}')
        self.report_file.write('</div>')
        self.report_file.write(f'{body}')
        self.report_file.write('</div>')
