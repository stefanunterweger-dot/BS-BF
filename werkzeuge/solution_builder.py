# -*- coding: utf-8 -*-
"""
Schreibt eine nicht verwaltete (unmanaged) Power-Platform-Solution im gepackten Format,
wie sie von "Lösung exportieren" bzw. "pac solution pack" erzeugt wird:

  [Content_Types].xml
  solution.xml
  customizations.xml
  Workflows/<Name>-<GUID>.json
  environmentvariabledefinitions/<schema>/environmentvariabledefinition.xml
"""

import json
import os
import shutil
import zipfile
from xml.sax.saxutils import escape, quoteattr

ENV_TYPES = {'String': 100000000, 'Number': 100000001, 'Boolean': 100000002, 'JSON': 100000003}
LANG = 1033


def _x(s):
    return escape(s or '')


def solution_xml(cfg, workflows):
    pub = cfg['publisher']
    roots = '\n'.join('      <RootComponent type="29" id="{%s}" behavior="0" />' % w['id'] for w in workflows)
    return '''<?xml version="1.0" encoding="utf-8"?>
<ImportExportXml version="9.2.25123.166" SolutionPackageVersion="9.2" languagecode="%(lang)d" generatedBy="CrmLive" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <SolutionManifest>
    <UniqueName>%(uname)s</UniqueName>
    <LocalizedNames>
      <LocalizedName description=%(dname)s languagecode="%(lang)d" />
    </LocalizedNames>
    <Descriptions>
      <Description description=%(desc)s languagecode="%(lang)d" />
    </Descriptions>
    <Version>%(version)s</Version>
    <Managed>0</Managed>
    <Publisher>
      <UniqueName>%(puname)s</UniqueName>
      <LocalizedNames>
        <LocalizedName description=%(pdname)s languagecode="%(lang)d" />
      </LocalizedNames>
      <Descriptions>
        <Description description=%(pdesc)s languagecode="%(lang)d" />
      </Descriptions>
      <EMailAddress xsi:nil="true"></EMailAddress>
      <SupportingWebsiteUrl xsi:nil="true"></SupportingWebsiteUrl>
      <CustomizationPrefix>%(prefix)s</CustomizationPrefix>
      <CustomizationOptionValuePrefix>%(optprefix)d</CustomizationOptionValuePrefix>
      <Addresses>
        <Address>
          <AddressNumber>1</AddressNumber>
          <AddressTypeCode>1</AddressTypeCode>
          <ShippingMethodCode>1</ShippingMethodCode>
        </Address>
        <Address>
          <AddressNumber>2</AddressNumber>
          <AddressTypeCode>1</AddressTypeCode>
          <ShippingMethodCode>1</ShippingMethodCode>
        </Address>
      </Addresses>
    </Publisher>
    <RootComponents>
%(roots)s
    </RootComponents>
    <MissingDependencies />
  </SolutionManifest>
</ImportExportXml>
''' % {'lang': LANG, 'uname': cfg['uniqueName'], 'dname': quoteattr(cfg['displayName']),
       'desc': quoteattr(cfg.get('description', '')), 'version': cfg['version'],
       'puname': pub['uniqueName'], 'pdname': quoteattr(pub['displayName']), 'pdesc': quoteattr(pub.get('description', '')),
       'prefix': pub['prefix'], 'optprefix': int(pub['optionValuePrefix']), 'roots': roots}


def customizations_xml(cfg, workflows, connrefs):
    wf_xml = []
    state = 1 if cfg.get('flowsAktiv') else 0
    status = 2 if state == 1 else 1
    for w in workflows:
        wf_xml.append('''    <Workflow WorkflowId="{%(id)s}" Name=%(name)s Description=%(desc)s>
      <JsonFileName>/Workflows/%(file)s</JsonFileName>
      <Type>1</Type>
      <Subprocess>0</Subprocess>
      <Category>5</Category>
      <Mode>0</Mode>
      <Scope>4</Scope>
      <OnDemand>0</OnDemand>
      <TriggerOnCreate>0</TriggerOnCreate>
      <TriggerOnDelete>0</TriggerOnDelete>
      <AsyncAutodelete>0</AsyncAutodelete>
      <SyncWorkflowLogOnFailure>0</SyncWorkflowLogOnFailure>
      <StateCode>%(state)d</StateCode>
      <StatusCode>%(status)d</StatusCode>
      <RunAs>1</RunAs>
      <IsTransacted>1</IsTransacted>
      <IntroducedVersion>%(ver)s</IntroducedVersion>
      <IsCustomizable>1</IsCustomizable>
      <IsCustomProcessingStepAllowedForOtherPublishers>1</IsCustomProcessingStepAllowedForOtherPublishers>
      <PrimaryEntity>none</PrimaryEntity>
      <LocalizedNames>
        <LocalizedName languagecode="%(lang)d" description=%(name)s />
      </LocalizedNames>
      <Descriptions>
        <Description languagecode="%(lang)d" description=%(desc)s />
      </Descriptions>
    </Workflow>''' % {'id': w['id'], 'name': quoteattr(w['name']), 'desc': quoteattr(w['description'][:2000]),
                      'file': w['file'], 'state': state, 'status': status, 'ver': cfg['version'], 'lang': LANG})
    cr_xml = []
    for cr in connrefs:
        cr_xml.append('''    <connectionreference connectionreferencelogicalname="%s">
      <connectionreferencedisplayname>%s</connectionreferencedisplayname>
      <connectorid>%s</connectorid>
      <iscustomizable>1</iscustomizable>
      <promptingbehavior>0</promptingbehavior>
      <statecode>0</statecode>
      <statuscode>1</statuscode>
    </connectionreference>''' % (cr['logicalName'], _x(cr['displayName']), cr['connectorId']))
    return '''<?xml version="1.0" encoding="utf-8"?>
<ImportExportXml xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <Entities />
  <Roles />
  <Workflows>
%s
  </Workflows>
  <FieldSecurityProfiles />
  <Templates />
  <EntityMaps />
  <EntityRelationships />
  <OrganizationSettings />
  <optionsets />
  <CustomControls />
  <EntityDataProviders />
  <connectionreferences>
%s
  </connectionreferences>
  <Languages>
    <Language>%d</Language>
  </Languages>
</ImportExportXml>
''' % ('\n'.join(wf_xml), '\n'.join(cr_xml), LANG)


def envvar_xml(ev, version):
    default = ''
    if ev.get('default') is not None:
        default = '  <defaultvalue>%s</defaultvalue>\n' % _x(ev['default'])
    return '''<environmentvariabledefinition schemaname="%(schema)s">
%(default)s  <description default=%(desc)s>
    <label description=%(desc)s languagecode="%(lang)d" />
  </description>
  <displayname default=%(dname)s>
    <label description=%(dname)s languagecode="%(lang)d" />
  </displayname>
  <introducedversion>%(ver)s</introducedversion>
  <iscustomizable>1</iscustomizable>
  <isrequired>%(req)d</isrequired>
  <secretstore>0</secretstore>
  <type>%(type)d</type>
</environmentvariabledefinition>
''' % {'schema': ev['schema'], 'default': default, 'desc': quoteattr(ev['description'][:2000]),
       'dname': quoteattr(ev['displayName'][:100]), 'lang': LANG, 'ver': version,
       'req': 1 if ev.get('required') else 0, 'type': ENV_TYPES[ev['type']]}


def content_types(envvars):
    over = ''.join('<Override PartName="/environmentvariabledefinitions/%s/environmentvariabledefinition.xml" '
                   'ContentType="application/octet-stream" />' % ev['schema'] for ev in envvars)
    return ('<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="xml" ContentType="text/xml" /><Default Extension="json" ContentType="application/octet-stream" />'
            + over + '</Types>')


def write_solution(cfg, workflows, envvars, connrefs, src_dir, zip_path):
    """workflows: [{id, name, description, file, json}]"""
    if os.path.isdir(src_dir):
        shutil.rmtree(src_dir)
    files = {
        '[Content_Types].xml': content_types(envvars),
        'solution.xml': solution_xml(cfg, workflows),
        'customizations.xml': customizations_xml(cfg, workflows, connrefs),
    }
    for w in workflows:
        files['Workflows/' + w['file']] = json.dumps(w['json'], ensure_ascii=False, indent=2)
    for ev in envvars:
        files['environmentvariabledefinitions/%s/environmentvariabledefinition.xml' % ev['schema']] = envvar_xml(ev, cfg['version'])
    for rel, content in files.items():
        p = os.path.join(src_dir, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
    os.makedirs(os.path.dirname(zip_path), exist_ok=True)
    # Reihenfolge wie im Microsoft-Export: [Content_Types].xml zuerst
    order = ['[Content_Types].xml', 'solution.xml', 'customizations.xml'] + sorted(
        k for k in files if k not in ('[Content_Types].xml', 'solution.xml', 'customizations.xml'))
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for rel in order:
            zi = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, files[rel].encode('utf-8'))
    return files
