# -*- coding: utf-8 -*-
"""
Hilfsfunktionen für Power-Automate-Ausdrücke (Workflow Definition Language).

Begriffe:
  'Rohausdruck'   = Ausdruck ohne führendes @, z. B. variables('x')
  'Wert'          = Zeichenkette, wie sie in der Flow-JSON steht (Literal oder "@..." bzw. "...@{...}...")
"""

import re


def q(s):
    """Text als Literal in einem Ausdruck ('…', Hochkomma verdoppelt)."""
    return "'" + str(s).replace("'", "''") + "'"


def lit(s):
    """Literaltext für einen JSON-Wert: @ am Anfang und @{ maskieren."""
    s = '' if s is None else str(s)
    s = s.replace('@{', '@@{')
    if s.startswith('@') and not s.startswith('@@'):
        s = '@' + s
    return s


def at(raw):
    """Rohausdruck als vollständigen Wert ('@raw')."""
    return '@' + raw


def interp(raw):
    """Rohausdruck zur Einbettung in Text ('@{raw}')."""
    return '@{' + raw + '}'


def connector_key(internal_name):
    """Feldname, wie ihn der SharePoint-Connector liefert."""
    special = {
        '_UIVersionString': '{VersionNumber}',
        'FileLeafRef': '{FilenameWithExtension}',
        'FileRef': '{FullPath}',
        'ContentType': '{ContentType}',
    }
    if internal_name in special:
        return special[internal_name]
    if internal_name.startswith('_'):
        return 'OData_' + internal_name
    return internal_name


def path_get(base, *keys):
    """base?['a']?['b']."""
    return base + ''.join("?[%s]" % q(k) for k in keys)


def xpath_join(arr_raw, prop, sep):
    """Werte einer Eigenschaft aus einem Objekt-Array verbinden (ohne Zusatzaktion)."""
    return ("join(xpath(xml(json(concat('{\"r\":{\"v\":', string(coalesce(%s, createArray())), '}}'))), "
            "'/r/v/%s/text()'), %s)" % (arr_raw, prop, q(sep)))


def safe_action_name(text, maxlen=80):
    """Gültiger, lesbarer Aktionsname (Leerzeichen -> _, verbotene Zeichen entfernt)."""
    t = re.sub(r'<[^>]+>', ' ', text or '')
    t = t.replace('&nbsp;', ' ').replace('&amp;', '&')
    t = re.sub(r'[<>%&\\?/:#*"\'{}\[\]|@$^~`+=;,()!]', ' ', t)
    t = t.replace('–', '-').replace('—', '-')
    t = re.sub(r'\s+', ' ', t).strip()
    t = t[:maxlen].rstrip(' -_.')
    return t.replace(' ', '_') or 'Aktion'
