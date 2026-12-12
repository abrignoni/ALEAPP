"""Display source labels without embedded log records or terminal controls."""

import unicodedata


def single_line_text(value):
    """Escape backslashes, controls, format marks, separators and filesystem surrogates.

    Ordinary Unicode text remains readable. Literal backslashes are escaped so a filename
    containing the characters backslash-n stays distinct from one containing a newline.
    """
    escapes = {'\\': r'\\', '\n': r'\n', '\r': r'\r', '\t': r'\t'}
    result = []
    for character in str(value):
        code = ord(character)
        if character in escapes:
            result.append(escapes[character])
        elif unicodedata.category(character) in ('Cc', 'Cf', 'Cs', 'Zl', 'Zp'):
            result.append(f'\\u{code:04x}' if code <= 0xFFFF else f'\\U{code:08x}')
        else:
            result.append(character)
    return ''.join(result)


def quoted_text(value):
    """ Delimit source data so punctuation and status-like text cannot act as log syntax. """
    return '"' + single_line_text(value).replace('"', r'\"') + '"'
