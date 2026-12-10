# BS-BF | BT/TS | ÖBB-Task | NWF_OEBBTasks_MailVersand

| | |
|---|---|
| Unterweb | BT/TS |
| Liste | ÖBB-Task |
| Ursprung | Nintex-Workflow „NWF_OEBBTasks_MailVersand“ |
| Start | beim Erstellen und Ändern |
| Aktionen | 279 |
| Flow-ID | `ca3fd362-1614-5463-b430-0ae2863f55ce` |

## Hinweise zur Umsetzung

- Der zusätzliche manuelle Start aus SharePoint 2016 ist nicht enthalten (bei Bedarf eigenen Sofort-Flow für ausgewählte Elemente ergänzen).
- Felder aus dem Original, die es in der Liste nicht gibt (bleiben leer, nicht in der Ansicht): Rolle_x003a_Bereich, Rolle_x003a_Domain, Rolle_x003a_Rolle, Rolle_x003a_Rolleninfo, Rolle_x003a_Rufnummer
- Liste mit mehr als 12 Nachschlagespalten: Auslöser und Aktualisierung sind über die Ansicht (Umgebungsvariable bsbf_Ansicht_BT_TS_OeBB_Task) auf die benötigten Spalten begrenzt.
- Felder werden im Ablauf geschrieben und danach wieder gelesen (AenderungsMail, Besitzer2, ErstelltFlag, MailSendeInfo, TaskStatusOeBB) – Elementdaten werden in der Variable varElement nachgeführt.
- „Workflow starten NWF_setOeBBID“ wurde als eigener Bereich eingebettet (statt Unterflow).
- Variable varCC_1_sl: ungültige Adressteile entfernt: emailBeistzer2
- Pflichtfelder der Liste werden bei „Element aktualisieren“ mit ihrem aktuellen Wert mitgegeben (Vorgabe des SharePoint-Connectors): ArtdesTask, AssignedTo, Bereich, SG_KBC, Title, Versionsart, angefordertvon, betrifft.

## Ursprüngliche Logik (vereinfachte Darstellung)

```
PROTOKOLL "gestartet"
VAR varMailSendeInfo (Text) = Feld[MailSendeInfo:Text]
VAR varTaskStatusOeBB (Text) = "{Feld:Status_x003a_Status}"
WENN Feld[OeBBID:Number] LessThan "1"
  PROTOKOLL "OeBBID leer, wird aktualisiert auf '{Feld:ID}';"
  WORKFLOW STARTEN NWF_setOeBBID (warten=True)
  PROTOKOLL "Workflow NWF_setOeBBID durchgelaufen."
PROTOKOLL "Status = '{Feld:Status_x003a_Status}';"
AUSWAHL Var[varTaskStatusOeBB]
  FALL 'WARTEN_E'
    FELD SETZEN TaskStatusOeBB (Text) = "In Bearbeitung Firma"
  FALL 'WARTEN_K'
    FELD SETZEN TaskStatusOeBB (Text) = "In Berarbeitung BN-BT"
  FALL 'BEARB-BT'
    FELD SETZEN TaskStatusOeBB (Text) = "In Bearbeitung BN-BT"
  FALL 'WARTEN_ABN'
    FELD SETZEN TaskStatusOeBB (Text) = "In Bearbeitung BN-BT"
  FALL 'BEARB-SR'
    FELD SETZEN TaskStatusOeBB (Text) = "In Bearbeitung SR"
  FALL 'BEENDET'
    FELD SETZEN TaskStatusOeBB (Text) = "Gelöst"
PROTOKOLL "TaskstatusOeBB auf '{Feld:TaskStatusOeBB}' gesetzt."
WENN Feld[Besitzer20:User] NotIsEmpty ""
  FELD SETZEN Besitzer2 (Text) = Feld[Besitzer20:User]
  WENN Feld[Besitzer20:User] NotIsEmpty ""
    VAR emailBeistzer2 (Text) = Feld[Besitzer20:User]
    PROTOKOLL "emailBeistzer2: {Var:emailBeistzer2}"
  PROTOKOLL "Besitzernamen2 auf '{Feld:Besitzer2}' gesetzt.
eMail Besitzer2 auf '{Var:emailBeistzer2}' gesetzt."
VAR varCC_1_sl (Text) = "michael.steiner2@oebb.at;TBF-BK-App.INFRA-BS@oebb.at;mfd.team@cancom.com;Andreas.Bubla@oebb.at;emailBeistzer2"
VAR varCC_2_sl (Text) = "michael.steiner2@oebb.at;TBF-BK-App.INFRA-BS@oebb.at;Andreas.Bubla@oebb.at;Markus.Aberham@oebb.at"
VAR varCC_3_sl (Text) = "michael.irlweck@cancom.com;"
VAR varCC_4_sl (Text) = "florian.parzer@cancom.com;harald.hoerzinger@oebb.at;"
VAR varCC_5_sl (Text) = "wolfgang.tschernutter@oebb.at"
VAR varBetr_1 (Text) = "MFD ÖBB-Task ({Feld:ID}) ** KBC-ID ({Feld:Ext_x002e_Ticket_x002d_ID}) **&nbsp;{Feld:Title} ** Status: {Feld:Status_x003a_Status} **"
VAR varBetr_2 (Text) = "ÖBB-Task ({Feld:ID}) ** Voxtronic-ID ({Feld:Ext_x002e_Ticket_x002d_ID}) **&nbsp;{Feld:Title} ** Status:&nbsp;{Feld:Status_x003a_Status} **"
VAR varBetr_3 (Text) = "VCC ÖBB-Task ({Feld:ID}) **&nbsp;{Feld:Title} ** Status:&nbsp;{Feld:Status_x003a_Status} **"
VAR varBetr_4 (Text) = "MX-One ÖBB-Task ({Feld:ID}) ** KBC-ID ({Feld:Ext_x002e_Ticket_x002d_ID}) **&nbsp;{Feld:Title} ** Status: {Feld:Status_x003a_Status}&nbsp;**"
VAR varBetr_5 (Text) = "ÖBB-Task ({Feld:ID}) ** Voxtronic-ID ({Feld:Ext_x002e_Ticket_x002d_ID}) **&nbsp;{Feld:Title} ** Status:&nbsp;{Feld:Status_x003a_Status} ** TEST **"
VAR varBetr2_1 (Text) = "&nbsp;Sendebestätigung"
VAR varColour_1 (Text) = "&lt;body bgcolor="#FFFFCC"&gt;"
VAR varKBC_1 (Text) = "Anlagennummer: 6396923772
ServiceCI: 37-0068382&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 
SG_KBC: {Feld:SG_KBC}"
VAR varKBC_2 (Text) = "Anlagennummer: 6396923772
ServiceCI: 37-0068619&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 
SG_KBC: &nbsp;{Feld:SG_KBC}"
VAR varKBC_3 (Text) = "Anlagennummer: 6191428632
ServiceCI: 37-0066220&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; SG_KBC:&nbsp;{Feld:SG_KBC}"
VAR varKBC_4 (Text) = "Service Card: SC/1001203
Anlage: 6391423689
Service CI: 37-0065075&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; SG-KBC:&nbsp;{Feld:SG_KBC}"
VAR varKBC_41 (Text) = "Service Card: SC/1001203
Anlage: 6391423689
Service CI: 37-0065075"
VAR varKBC_5 (Text) = "Anlage: 6396923772&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 
SG-KBC:&nbsp;{Feld:SG_KBC}"
VAR varContent_1 (Text) = "SERVERINFOS
Bereich : {Feld:Server_x002d_MFD_x003a_Bereich}
Bezeichnung : {Feld:Server_x002d_MFD_x003a_Bezeichnu}
Systemtyp : {Feld:Server_x002d_MFD_x003a_System_x0}
DNS-Mgmt :&nbsp;{Feld:Server_x002d_MFD_x003a_DNSMgmt} 
IP-Mgmt :&nbsp;{Feld:Server_x002d_MFD_x003a_IPAdresse} 
DNS-VoIP : {Feld:Server_x002d_MFD_x003a_DNSVoIP1}&nbsp;&nbsp; IP-VoIP : {Feld:Server_x002d_MFD_x003a_IPAdresse0}
CDS-Version: {Feld:Server_x002d_MFD_x003a_CDS_x002d}
Datenbank: {Feld:Server_x002d_MFD_x003a_DB}
Logfile : {Feld:Logfilepfad}
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ROLLENINFOS
Versionsart : {Feld:Versionsart}
Bereich :&nbsp;{Feld:Rolle_x003a_Bereich} 
Standort : {Feld:Rolle_x003a_Bereich}
Rolle : {Feld:Rolle_x003a_Rolle}
Domain : {Feld:Rolle_x003a_Domain}
Rolleninfo : {Feld:Rolle_x003a_Rolleninfo}
Rufnummer: {Feld:Rolle_x003a_Rufnummer}
Linien-Taste: {Feld:Linie}"
VAR varContent_2 (Text) = "ARBEITSPLATZINFOS
AllgemeinBereich .................. : {Feld:AP_x003a_Bereich}
Standort .................. : {Feld:AP_x003a_Standort}
Arbeitsplatz .............. : {Feld:AP_x003a_AP}
Funktion ............... : {Feld:AP_x003a_Funktion}
SIP1-Rufnummer ..... :&nbsp;{Feld:AP_x003a_SIP1} 
Basa-Rufnummer ...... : {Feld:AP_x003a_BASA}
DNS-Name ...... : {Feld:AP_x003a_DNS}
IP-Adresse1 : {Feld:AP_x003a_IP_x002d_Adresse1}
VLAN1 : {Feld:AP_x003a_VLAN1}
MFD-C Version ........ : {Feld:AP_x003a_MFDC_x002d_Version}
ssca Version ........ : {Feld:AP_x003a_ssca_x002d_Version}
VoIP-SIP-Logger ........ :&nbsp;{Feld:AP_x003a_VoIP_x002d_SIP_x002d_Lo} 
Komponenten-TypeMonitor : {Feld:AP_x003a_Monitor_x002d_Type}
Handset : {Feld:AP_x003a_Handset_x002d_Type}
Headset : {Feld:AP_x003a_Headset_x002d_Type}
Freeset : {Feld:AP_x003a_Freeset_x002d_Type}
Extender : {Feld:AP_x003a_Extender}
ROLLENINFOS
Versionsart : {Feld:Versionsart}
Bereich :&nbsp;{Feld:Rolle_x003a_Bereich} 
Standort : {Feld:Rolle_x003a_Bereich}
Rolle : {Feld:Rolle_x003a_Rolle}
Domain : {Feld:Rolle_x003a_Domain}
Rolleninfo : {Feld:Rolle_x003a_Rolleninfo}
Rufnummer: {Feld:Rolle_x003a_Rufnummer}
Linien-Taste: {Feld:Linie}
SERVERINFOS
Bereich : {Feld:Server_x002d_MFD_x003a_Bereich}
Bezeichnung : {Feld:Server_x002d_MFD_x003a_Bezeichnu}
Systemtyp : {Feld:Server_x002d_MFD_x003a_System_x0}
DNS-Mgmt :&nbsp;{Feld:Server_x002d_MFD_x003a_DNSMgmt} 
IP-Mgmt :&nbsp;{Feld:Server_x002d_MFD_x003a_IPAdresse} 
DNS-VoIP : {Feld:Server_x002d_MFD_x003a_DNSVoIP1}&nbsp;&nbsp; IP-VoIP : {Feld:Server_x002d_MFD_x003a_IPAdresse0}
CDS-Version: {Feld:Server_x002d_MFD_x003a_CDS_x002d}
Datenbank: {Feld:Server_x002d_MFD_x003a_DB}
Logfile : {Feld:Logfilepfad}

"
VAR varContent_3 (Text) = "SERVERINFOS
Bereich: Server-MFD:Bereich / Server-SprSp:Bereich
Bezeichnung: Server-MFD:Bezeichnung / Server-SprSp:Bezeichnung
Systemtyp: Server-MFD:Type / Server-SprSp:System-Type
DNS-Mgmt: Server-MFD:DNSMgmt / Server-SprSp:DNSMgmt
IP-Mgmt: Server-MFD:IPAdresseMgmt / Server-SprSp:IPAdresseMgmt
Serien-Nr.: Server-MFD:SN / Server-SprSp:SN
Logfile : Logfile"
VAR varContent_4 (Text) = "SERVERINFOS
Bereich : {Feld:Server_x002d_MFD_x003a_Bereich}
Bezeichnung : {Feld:Server_x002d_MFD_x003a_Bezeichnu}
Systemtyp : {Feld:Server_x002d_MFD_x003a_System_x0}
DNS-Mgmt :&nbsp;{Feld:Server_x002d_MFD_x003a_DNSMgmt} 
IP-Mgmt :&nbsp;{Feld:Server_x002d_MFD_x003a_IPAdresse} 
DNS-VoIP : {Feld:Server_x002d_MFD_x003a_DNSVoIP1}&nbsp;&nbsp; IP-VoIP : {Feld:Server_x002d_MFD_x003a_IPAdresse0}
CDS-Version: {Feld:Server_x002d_MFD_x003a_CDS_x002d}
Datenbank: {Feld:Server_x002d_MFD_x003a_DB}
Logfile : {Feld:Logfilepfad}
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ROLLENINFOS
Versionsart : {Feld:Versionsart}
Bereich :&nbsp;{Feld:Rolle_x003a_Bereich} 
Standort : {Feld:Rolle_x003a_Bereich}
Rolle : {Feld:Rolle_x003a_Rolle}
Domain : {Feld:Rolle_x003a_Domain}
Rolleninfo : {Feld:Rolle_x003a_Rolleninfo}
Rufnummer: {Feld:Rolle_x003a_Rufnummer}
Linien-Taste: {Feld:Linie}"
VAR varContent_5 (Text) = "x"
VAR varContent_6 (Text) = "x"
VAR varContent_7 (Text) = "x"
PARALLEL (2 Zweige)
  ZWEIG 1
    WENN Feld[ArtdesTask:Choice] Equal "ÖBB intern"
      PARALLEL (6 Zweige)
        ZWEIG 1
          VAR varTo (Text) = "bt-app.infra-te@oebb.at"
        ZWEIG 2
          VAR varBestTo (Text) = "bt-app.infra-te@oebb.at"
        ZWEIG 3
          VAR varBetr (Text) = "ÖBB-Task ({Feld:ID})&nbsp;** Externe-ID ({Feld:Ext_x002e_Ticket_x002d_ID}) ** {{Feld:Title}}&nbsp;***&nbsp;Status: {{Feld:Status_x003a_Status}} *** "
        ZWEIG 4
          VAR varBetr2 (Text) = "Sendebestätigung nach Intern"
        ZWEIG 5
          VAR varColour (Text) = "&lt;body bgcolor="FFFFCC"&gt;"
        ZWEIG 6
          VAR varContent (Text) = "ARBEITSPLATZINFOSALLGEMEINBereich&nbsp; &nbsp; &nbsp; &nbsp; .................. : AP:BereichStandort&nbsp; &nbsp; &nbsp; .................. : AP:StandortArbeitsplatz&nbsp; &nbsp; .............. : AP:APFunktion&nbsp; &nbsp; &nbsp; &nbsp; &nbsp;............... : AP:FunktionSIP1-Rufnummer&nbsp; &nbsp; &nbsp;..... : AP:SIP1Basa-Rufnummer&nbsp; &nbsp;...... : AP:BASADNS-Name&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp;...... : AP:DNSIP-Adresse1&nbsp; &nbsp;: AP:IP-Adresse1VLAN1 : AP:VLAN1MFD-C Version&nbsp; &nbsp; &nbsp;........ : AP:MFDC-Versionssca Version&nbsp; &nbsp; &nbsp; &nbsp; ........ : AP:ssca-VersionVoIP-SIP-Logger&nbsp; &nbsp;........ : AP:VoIP-SIP-LoggerKOMPONENTEN-TYPEMonitor&nbsp; &nbsp; &nbsp;: AP:Monitor-TypeHandset&nbsp; &nbsp; : AP:Handset-TypeHeadset&nbsp; &nbsp; : AP:Headset-TypeFreeset&nbsp; &nbsp; &nbsp;: AP:Freeset-TypeExtender&nbsp; &nbsp;: AP:Extender&nbsp;ROLLENINFOSVersionsart&nbsp; &nbsp; : VersionsartBereich&nbsp; &nbsp; &nbsp; &nbsp; &nbsp;: Rolle:BereichStandort&nbsp; &nbsp; &nbsp; &nbsp; : Rolle:StandortRolle&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp;: Rolle:RolleDomain&nbsp; &nbsp; &nbsp; &nbsp; &nbsp;: Rolle:DomainRolleninfo&nbsp; &nbsp; &nbsp; : Rolle:RolleninfoRufnummer&nbsp; &nbsp; : Rolle:RufnummerLinien-Taste&nbsp; &nbsp; : LinieSERVERINFOS MFD/SPrSpBereich&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp;: Server-MFD:Bereich / Server-SprSp:BereichBezeichnung&nbsp; : Server-MFD:Bezeichnung / Server-SprSp:BezeichnungSystemtyp&nbsp; &nbsp; &nbsp; : Server-MFD:Type /DNS-Mgmt&nbsp; &nbsp; &nbsp;: Server-MFD:DNSMgmt / Server-SprSp:DNSMgmtIP-Mgmt&nbsp; &nbsp; &nbsp; &nbsp; &nbsp;: Server-MFD:IPAdresseMgmt / Server-SprSp:IPAdresseMgmtSerien-Nr.&nbsp; &nbsp; &nbsp; &nbsp;: Server-MFD:SN / Server-SprSp:SNDNS-VoIP&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; :&nbsp; Server-MFD:DNSVoIP1IP-VoIP&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp;:&nbsp; Server-MFD:IPAdresseVoIP1CDS-Version: Server-MFD:CDS-VersionDatenbank&nbsp; &nbsp;: Server-MFD:DBLogfile&nbsp; &nbsp; &nbsp; &nbsp; &nbsp;:&nbsp; Logfile"
      PROTOKOLL "Mail vorbereitet entsprechend Art des Task = Intern"
  ZWEIG 2
    WENN Feld[ArtdesTask:Choice] NotEqual "ÖBB intern"
      WENN (Feld[AenderungsMail:Choice] Equal "Ja" ODER Feld[ErstelltFlag:Text] IsEmpty "")
        PARALLEL (23 Zweige)
          ZWEIG 1
            WENN Feld[betrifft:Choice] Equal "MFD/MFD-Smart"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_1]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_1_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_1]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_1]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varKBC_1]
                  SONST
                    VAR varKBC (Text) = Var[varKBC_2]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 2
            WENN Feld[betrifft:Choice] Equal "Server-Plattform"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_1]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_1_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_1]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_1]
                ZWEIG 9
                  VAR varKBC (Text) = Var[varKBC_5]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 3
            WENN Feld[betrifft:Choice] Equal "SBC"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_4]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_4_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_6]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_4]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_4]
                ZWEIG 9
                  VAR varKBC (Text) = Var[varKBC_4]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 4
          ZWEIG 5
          ZWEIG 6
          ZWEIG 7
          ZWEIG 8
            WENN Feld[betrifft:Choice] Equal "SIP-GW (MFD)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_2]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 9
            WENN Feld[betrifft:Choice] Equal "SIP-GW (MFD-Smart)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_2]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 10
            WENN Feld[betrifft:Choice] Equal "GSM-R GW (MFD)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_2]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 11
            WENN Feld[betrifft:Choice] Equal "VoiP-SIP-Logger (MFD)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_2]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 12
            WENN Feld[betrifft:Choice] Equal "GSM-R GW (GoB)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_2]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_3]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 13
            WENN Feld[betrifft:Choice] Equal "Sprachspeicher"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_3]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_3]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 14
            WENN Feld[betrifft:Choice] Equal "ZSK"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                  PROTOKOLL "varTo = '{Var:varTo}'"
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_3]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_3]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 15
            WENN Feld[betrifft:Choice] Equal "VLC"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_2]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_2_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_2]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_3]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varLeer]
                  SONST
                    VAR varKBC (Text) = Var[varLeer]
                  VAR varKBC (Text) = Var[varLeer]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 16
            WENN Feld[betrifft:Choice] Equal "Test"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_5]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_5_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_5]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_5]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_4]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varKBC_1]
                  SONST
                    VAR varKBC (Text) = Var[varKBC_2]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 17
            WENN Feld[betrifft:Choice] Equal "VCC"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_3]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_3_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_4]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_3]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_5]
                ZWEIG 9
                  VAR varKBC (Text) = Var[varKBC_41]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 18
            WENN Feld[betrifft:Choice] Equal "MX-One (MFD/MFD-Smart)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_1]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_1_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_1]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_1]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_1]
                ZWEIG 9
                  WENN Feld[Versionsart:Choice] Equal "Live"
                    VAR varKBC (Text) = Var[varKBC_1]
                  SONST
                    VAR varKBC (Text) = Var[varKBC_2]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 19
            WENN Feld[betrifft:Choice] Equal "MX-One (Basa)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_4]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_4_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_6]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_4]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_4]
                ZWEIG 9
                  VAR varKBC (Text) = Var[varKBC_4]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
          ZWEIG 20
          ZWEIG 21
          ZWEIG 22
          ZWEIG 23
            WENN Feld[betrifft:Choice] Equal "MX-One (Betel)"
              PARALLEL (9 Zweige)
                ZWEIG 1
                  VAR varTo (Text) = Var[varTo_4]
                ZWEIG 2
                  VAR varBestTo (Text) = Var[varBestTo_1]
                ZWEIG 3
                  VAR varCc (Text) = Var[varCC_4_sl]
                ZWEIG 4
                  VAR varBestCC (Text) = Var[varBestCC_6]
                ZWEIG 5
                  VAR varBetr (Text) = Var[varBetr_4]
                ZWEIG 6
                  VAR varBetr2 (Text) = Var[varBetr2_1]
                ZWEIG 7
                  VAR varColour (Text) = Var[varColour_1]
                ZWEIG 8
                  VAR varContent (Text) = Var[varContent_4]
                ZWEIG 9
                  VAR varKBC (Text) = Var[varKBC_4]
              PROTOKOLL "Mail vorbereitet laut 'Produktgruppe = {Feld:betrifft}'"
PROTOKOLL "INFO: Extern Test-Mail >>>>>>>>>>>>>>>>>>> MailParameter
Art des Task: {Feld:ArtdesTask}
ÄnderungsMail: {Feld:AenderungsMail}
MailSendeInfo:  {Feld:MailSendeInfo}
Produktgruppe: {Feld:betrifft}"
WENN (Feld[AenderungsMail:Choice] Equal "Ja" ODER Feld[ErstelltFlag:Text] IsEmpty "")
  ZUSTANDSAUTOMAT start=standardmail
    ZUSTAND standardmail
      MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varTo')]}] cc=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varCc')]}] bcc=[]
           Betreff: {Var:varBetr}
           Text: {Var:varColour} Sehr geehrte Firma! In den ÖBB-Tasks ist in der Produktgruppe {Feld:betrifft} die Aufgabe mit folgendem Inhalt in Bearbeitung. {Var:varKBC} ÖBB-Task-ID : {Feld:ID} Externe-Task-ID: {Feld:Ext_x002e_Ticket_x002d_ID} {Feld:Title} Beschreibung {Feld:Body} Fehlerzeitpunkt: {Feld:Fehlerzei
           (Anhänge des Elements mitsenden)
      NÄCHSTER ZUSTAND = BestaetigungsMail
    ZUSTAND bestaetigungsmail
      WENN "{Var:varBetr2}" Contains "Sendebestätigung"
        MAIL an=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varBestTo')]}] cc=[Ausdruck:{'r': 'tpl', 'parts': [('var', 'varBestCC')]}] bcc=[]
             Betreff: {Var:varBetr}&nbsp;{Var:varBetr2}
             Text: &lt;body bgcolor="#FFFFCC"&gt; Sehr geehrte Firma! In den ÖBB-Tasks ist in der Produktgruppe {Feld:betrifft} die Aufgabe mit folgendem Inhalt in Bearbeitung. {Var:varKBC} ÖBB-Task-ID : {Feld:ID} Externe-Task-ID: {Feld:Ext_x002e_Ticket_x002d_ID} {Feld:Title} Beschreibung {Feld:Body} Fehlerzeitpunkt: 
             (Anhänge des Elements mitsenden)
      NÄCHSTER ZUSTAND = AppMail
    ZUSTAND appmail
      MAIL an=[Konto:buero\z268024] cc=[] bcc=[]
           Betreff: ÖBB-Task ({Feld:ID})&nbsp;** Externe-ID ({Feld:Ext_x002e_Ticket_x002d_ID}) ** {{Feld:Title}}&nbsp;***&nbsp;Status: {{Feld:Status_x003a_Status}} *** Kopie an Admin
           Text: {Var:varColour} Sehr geehrte Admins! *****Änderungsmail: " {Feld:AenderungsMail} " In den ÖBB-Tasks wurde in der Produktgruppe {Feld:betrifft} die Aufgabe mit folgendem Inhalt ERSTELLT . Art des Task : {Feld:ArtdesTask} ÖBB-ID : {Feld:ID} Externe-ID : {Feld:Ext_x002e_Ticket_x002d_ID} TT-ID : {Feld:T
      NÄCHSTER ZUSTAND = ExitStateMachine
  FELD SETZEN MailSendeInfo (Text) = "{Var:varTo}"
  PROTOKOLL "MailSendeInfo = '{Feld:MailSendeInfo}'."
  WENN Feld[MailSendeInfo:Text] IsEmpty ""
    PROTOKOLL "MailSendeInfo = '{Feld:MailSendeInfo}'."
    FELD SETZEN MailSendeInfo (Text) = "{Var:varMailSendeInfo}"
    PROTOKOLL "MailSendeInfo = '{Feld:MailSendeInfo}'."
  FELD SETZEN AenderungsMail (Choice) = "Nein"
  FELD SETZEN ErstelltFlag (Text) = "ok"
  PROTOKOLL "Mailversand fertig; Änderungsmail auf "Nein" gesetzt."
PROTOKOLL "beendet"
```

## Aktionen im Flow

- `Variablen_initialisieren`
- `Versuch_-_Hauptablauf`
- `Element_aktuell_abrufen`
- `Elementdaten_nachführen_-_aktueller_Stand`
- `Bedingung_-_Element_hat_Anhänge`
- `Anhänge_abrufen`
- `Für_jeden_Anhang`
- `Anhanginhalt_abrufen`
- `Anhang_zur_Liste_hinzufügen`
- `Variable_setzen_-_varMailSendeInfo`
- `Variable_setzen_-_varTaskStatusOeBB`
- `Bedingung_-_OeBBID_kleiner_1`
- `Workflow-Logik_übernommen_-_NWF_setOeBBID`
- `Element_aktualisieren_-_OeBBID`
- `Elementdaten_nachführen_-_OeBBID`
- `Auswahl_-_varTaskStatusOeBB`
- `Element_aktualisieren_-_TaskStatusOeBB`
- `Elementdaten_nachführen_-_TaskStatusOeBB`
- `Element_aktualisieren_-_TaskStatusOeBB_2`
- `Elementdaten_nachführen_-_TaskStatusOeBB_2`
- `Element_aktualisieren_-_TaskStatusOeBB_3`
- `Elementdaten_nachführen_-_TaskStatusOeBB_3`
- `Element_aktualisieren_-_TaskStatusOeBB_4`
- `Elementdaten_nachführen_-_TaskStatusOeBB_4`
- `Element_aktualisieren_-_TaskStatusOeBB_5`
- `Elementdaten_nachführen_-_TaskStatusOeBB_5`
- `Element_aktualisieren_-_TaskStatusOeBB_6`
- `Elementdaten_nachführen_-_TaskStatusOeBB_6`
- `Bedingung_-_Besitzer2_ist_nicht_leer`
- `Element_aktualisieren_-_BesitzerNamen2`
- `Elementdaten_nachführen_-_BesitzerNamen2`
- `Bedingung_-_Besitzer2_ist_nicht_leer_2`
- `Variable_setzen_-_emailBeistzer2`
- `Variable_setzen_-_varCC_1_sl`
- `Variable_setzen_-_varCC_2_sl`
- `Variable_setzen_-_varCC_3_sl`
- `Variable_setzen_-_varCC_4_sl`
- `Variable_setzen_-_varCC_5_sl`
- `Variable_setzen_-_varBetr_1`
- `Variable_setzen_-_varBetr_2`
- `Variable_setzen_-_varBetr_3`
- `Variable_setzen_-_varBetr_4`
- `Variable_setzen_-_varBetr_5`
- `Variable_setzen_-_varBetr2_1`
- `Variable_setzen_-_varColour_1`
- `Variable_setzen_-_varKBC_1`
- `Variable_setzen_-_varKBC_2`
- `Variable_setzen_-_varKBC_3`
- `Variable_setzen_-_varKBC_4`
- `Variable_setzen_-_varKBC_41`
- `Variable_setzen_-_varKBC_5`
- `Variable_setzen_-_varContent_1`
- `Variable_setzen_-_varContent_2`
- `Variable_setzen_-_varContent_3`
- `Variable_setzen_-_varContent_4`
- `Variable_setzen_-_varContent_5`
- `Variable_setzen_-_varContent_6`
- `Variable_setzen_-_varContent_7`
- `Bedingung_-_Art_des_Task_ist_ÖBB_intern`
- `Variable_setzen_-_varTo`
- `Variable_setzen_-_varBestTo`
- `Variable_setzen_-_varBetr`
- `Variable_setzen_-_varBetr2`
- `Variable_setzen_-_varColour`
- `Variable_setzen_-_varContent`
- `Bedingung_-_Art_des_Task_ist_nicht_ÖBB_intern`
- `Bedingung_-_Änderungsmail_ist_Ja_oder_ErstelltFlag_ist_leer`
- `Bedingung_-_Produktgruppe_ist_MFD_MFD-Smart`
- `Variable_setzen_-_varTo_2`
- `Variable_setzen_-_varBestTo_2`
- `Variable_setzen_-_varCc`
- `Variable_setzen_-_varBestCC`
- `Variable_setzen_-_varBetr_6`
- `Variable_setzen_-_varBetr2_2`
- `Variable_setzen_-_varColour_2`
- `Variable_setzen_-_varContent_8`
- `Bedingung_-_Versionsart_ist_Live`
- `Variable_setzen_-_varKBC`
- `Variable_setzen_-_varKBC_6`
- `Bedingung_-_Produktgruppe_ist_Server-Plattform`
- `Variable_setzen_-_varTo_3`
- `Variable_setzen_-_varBestTo_3`
- `Variable_setzen_-_varCc_2`
- `Variable_setzen_-_varBestCC_2`
- `Variable_setzen_-_varBetr_7`
- `Variable_setzen_-_varBetr2_3`
- `Variable_setzen_-_varColour_3`
- `Variable_setzen_-_varContent_9`
- `Variable_setzen_-_varKBC_7`
- `Bedingung_-_Produktgruppe_ist_SBC`
- `Variable_setzen_-_varTo_4`
- `Variable_setzen_-_varBestTo_4`
- `Variable_setzen_-_varCc_3`
- `Variable_setzen_-_varBestCC_3`
- `Variable_setzen_-_varBetr_8`
- `Variable_setzen_-_varBetr2_4`
- `Variable_setzen_-_varColour_4`
- `Variable_setzen_-_varContent_10`
- `Variable_setzen_-_varKBC_8`
- `Bedingung_-_Produktgruppe_ist_SIP-GW_MFD`
- `Variable_setzen_-_varTo_5`
- `Variable_setzen_-_varBestTo_5`
- `Variable_setzen_-_varCc_4`
- `Variable_setzen_-_varBestCC_4`
- `Variable_setzen_-_varBetr_9`
- `Variable_setzen_-_varBetr2_5`
- `Variable_setzen_-_varColour_5`
- `Variable_setzen_-_varContent_11`
- `Bedingung_-_Versionsart_ist_Live_2`
- `Variable_setzen_-_varKBC_9`
- `Variable_setzen_-_varKBC_10`
- `Variable_setzen_-_varKBC_11`
- `Bedingung_-_Produktgruppe_ist_SIP-GW_MFD-Smart`
- `Variable_setzen_-_varTo_6`
- `Variable_setzen_-_varBestTo_6`
- `Variable_setzen_-_varCc_5`
- `Variable_setzen_-_varBestCC_5`
- `Variable_setzen_-_varBetr_10`
- `Variable_setzen_-_varBetr2_6`
- `Variable_setzen_-_varColour_6`
- `Variable_setzen_-_varContent_12`
- `Bedingung_-_Versionsart_ist_Live_3`
- `Variable_setzen_-_varKBC_12`
- `Variable_setzen_-_varKBC_13`
- `Variable_setzen_-_varKBC_14`
- `Bedingung_-_Produktgruppe_ist_GSM-R_GW_MFD`
- `Variable_setzen_-_varTo_7`
- `Variable_setzen_-_varBestTo_7`
- `Variable_setzen_-_varCc_6`
- `Variable_setzen_-_varBestCC_6`
- `Variable_setzen_-_varBetr_11`
- `Variable_setzen_-_varBetr2_7`
- `Variable_setzen_-_varColour_7`
- `Variable_setzen_-_varContent_13`
- `Bedingung_-_Versionsart_ist_Live_4`
- `Variable_setzen_-_varKBC_15`
- `Variable_setzen_-_varKBC_16`
- `Variable_setzen_-_varKBC_17`
- `Bedingung_-_Produktgruppe_ist_VoiP-SIP-Logger_MFD`
- `Variable_setzen_-_varTo_8`
- `Variable_setzen_-_varBestTo_8`
- `Variable_setzen_-_varCc_7`
- `Variable_setzen_-_varBestCC_7`
- `Variable_setzen_-_varBetr_12`
- `Variable_setzen_-_varBetr2_8`
- `Variable_setzen_-_varColour_8`
- `Variable_setzen_-_varContent_14`
- `Bedingung_-_Versionsart_ist_Live_5`
- `Variable_setzen_-_varKBC_18`
- `Variable_setzen_-_varKBC_19`
- `Variable_setzen_-_varKBC_20`
- `Bedingung_-_Produktgruppe_ist_GSM-R_GW_GoB`
- `Variable_setzen_-_varTo_9`
- `Variable_setzen_-_varBestTo_9`
- `Variable_setzen_-_varCc_8`
- `Variable_setzen_-_varBestCC_8`
- `Variable_setzen_-_varBetr_13`
- `Variable_setzen_-_varBetr2_9`
- `Variable_setzen_-_varColour_9`
- `Variable_setzen_-_varContent_15`
- `Bedingung_-_Versionsart_ist_Live_6`
- `Variable_setzen_-_varKBC_21`
- `Variable_setzen_-_varKBC_22`
- `Variable_setzen_-_varKBC_23`
- `Bedingung_-_Produktgruppe_ist_Sprachspeicher`
- `Variable_setzen_-_varTo_10`
- `Variable_setzen_-_varBestTo_10`
- `Variable_setzen_-_varCc_9`
- `Variable_setzen_-_varBestCC_9`
- `Variable_setzen_-_varBetr_14`
- `Variable_setzen_-_varBetr2_10`
- `Variable_setzen_-_varColour_10`
- `Variable_setzen_-_varContent_16`
- `Bedingung_-_Versionsart_ist_Live_7`
- `Variable_setzen_-_varKBC_24`
- `Variable_setzen_-_varKBC_25`
- `Variable_setzen_-_varKBC_26`
- `Bedingung_-_Produktgruppe_ist_ZSK`
- `Variable_setzen_-_varTo_11`
- `Variable_setzen_-_varBestTo_11`
- `Variable_setzen_-_varCc_10`
- `Variable_setzen_-_varBestCC_10`
- `Variable_setzen_-_varBetr_15`
- `Variable_setzen_-_varBetr2_11`
- `Variable_setzen_-_varColour_11`
- `Variable_setzen_-_varContent_17`
- `Bedingung_-_Versionsart_ist_Live_8`
- `Variable_setzen_-_varKBC_27`
- `Variable_setzen_-_varKBC_28`
- `Variable_setzen_-_varKBC_29`
- `Bedingung_-_Produktgruppe_ist_VLC`
- `Variable_setzen_-_varTo_12`
- `Variable_setzen_-_varBestTo_12`
- `Variable_setzen_-_varCc_11`
- `Variable_setzen_-_varBestCC_11`
- `Variable_setzen_-_varBetr_16`
- `Variable_setzen_-_varBetr2_12`
- `Variable_setzen_-_varColour_12`
- `Variable_setzen_-_varContent_18`
- `Bedingung_-_Versionsart_ist_Live_9`
- `Variable_setzen_-_varKBC_30`
- `Variable_setzen_-_varKBC_31`
- `Variable_setzen_-_varKBC_32`
- `Bedingung_-_Produktgruppe_ist_Test`
- `Variable_setzen_-_varTo_13`
- `Variable_setzen_-_varBestTo_13`
- `Variable_setzen_-_varCc_12`
- `Variable_setzen_-_varBestCC_12`
- `Variable_setzen_-_varBetr_17`
- `Variable_setzen_-_varBetr2_13`
- `Variable_setzen_-_varColour_13`
- `Variable_setzen_-_varContent_19`
- `Bedingung_-_Versionsart_ist_Live_10`
- `Variable_setzen_-_varKBC_33`
- `Variable_setzen_-_varKBC_34`
- `Bedingung_-_Produktgruppe_ist_VCC`
- `Variable_setzen_-_varTo_14`
- `Variable_setzen_-_varBestTo_14`
- `Variable_setzen_-_varCc_13`
- `Variable_setzen_-_varBestCC_13`
- `Variable_setzen_-_varBetr_18`
- `Variable_setzen_-_varBetr2_14`
- `Variable_setzen_-_varColour_14`
- `Variable_setzen_-_varContent_20`
- `Variable_setzen_-_varKBC_35`
- `Bedingung_-_Produktgruppe_ist_MX-One_MFD_MFD-Smart`
- `Variable_setzen_-_varTo_15`
- `Variable_setzen_-_varBestTo_15`
- `Variable_setzen_-_varCc_14`
- `Variable_setzen_-_varBestCC_14`
- `Variable_setzen_-_varBetr_19`
- `Variable_setzen_-_varBetr2_15`
- `Variable_setzen_-_varColour_15`
- `Variable_setzen_-_varContent_21`
- `Bedingung_-_Versionsart_ist_Live_11`
- `Variable_setzen_-_varKBC_36`
- `Variable_setzen_-_varKBC_37`
- `Bedingung_-_Produktgruppe_ist_MX-One_Basa`
- `Variable_setzen_-_varTo_16`
- `Variable_setzen_-_varBestTo_16`
- `Variable_setzen_-_varCc_15`
- `Variable_setzen_-_varBestCC_15`
- `Variable_setzen_-_varBetr_20`
- `Variable_setzen_-_varBetr2_16`
- `Variable_setzen_-_varColour_16`
- `Variable_setzen_-_varContent_22`
- `Variable_setzen_-_varKBC_38`
- `Bedingung_-_Produktgruppe_ist_MX-One_Betel`
- `Variable_setzen_-_varTo_17`
- `Variable_setzen_-_varBestTo_17`
- `Variable_setzen_-_varCc_16`
- `Variable_setzen_-_varBestCC_16`
- `Variable_setzen_-_varBetr_21`
- `Variable_setzen_-_varBetr2_17`
- `Variable_setzen_-_varColour_17`
- `Variable_setzen_-_varContent_23`
- `Variable_setzen_-_varKBC_39`
- `Bedingung_-_Änderungsmail_ist_Ja_oder_ErstelltFlag_ist_leer_2`
- `Zustand_-_standardmail`
- `E-Mail_senden_-_an_varTo`
- `Zustand_-_bestaetigungsmail`
- `Bedingung_-_Var_varBetr2_enthält_Sendebestätigung`
- `E-Mail_senden_-_an_varBestTo`
- `Zustand_-_appmail`
- `E-Mail_senden_-_an_z268024`
- `Element_aktualisieren_-_MailSendeInfo`
- `Elementdaten_nachführen_-_MailSendeInfo`
- `Bedingung_-_MailSendeInfo_ist_leer`
- `Element_aktualisieren_-_MailSendeInfo_2`
- `Elementdaten_nachführen_-_MailSendeInfo_2`
- `Element_aktualisieren_-_Änderungsmail_ErstelltFlag`
- `Elementdaten_nachführen_-_Änderungsmail_ErstelltFlag`
- `Fehler_-_Behandlung`
- `Bedingung_-_Element_inzwischen_gelöscht`
- `Beenden_-_Element_gelöscht`
- `Bedingung_-_Fehler-Empfänger_hinterlegt`
- `Fehlermail_an_Administratoren_senden`
- `Beenden_-_Fehlgeschlagen`
