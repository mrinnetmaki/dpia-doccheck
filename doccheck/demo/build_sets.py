"""Builds fictional document sets on the sample forms. Every organisation, product and person is invented.
Usage: python build_sets.py <folder for the sets>"""
import shutil, sys
from pathlib import Path
import docx
import clean_hus, fill
HERE = Path(__file__).resolve().parent; WORK = HERE.parent.parent; FORMS = WORK / "templates"; OUT = None
form = lambda pattern: next(p for p in sorted(FORMS.glob(pattern)) if not p.name.startswith("~$"))

def folder(name):
    d = OUT / name; d.mkdir(parents=True, exist_ok=True)
    for f in d.iterdir(): f.unlink()
    return d

def pdf(path, title, parts):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate
    s = getSampleStyleSheet(); S = [Paragraph(title, s["Title"])]
    for h, ps in parts:
        if h: S.append(Paragraph(h, s["Heading2"]))
        S += [Paragraph(p, s["BodyText"]) for p in ps]
    SimpleDocTemplate(str(path), pagesize=A4, title=title, author="Fictional", invariant=1).build(S)

def askelpolku(d):
    """Nearly complete. The supplier is the controller. Official EDPB form and a privacy notice."""
    doc = docx.Document(form("edpb_dpia_template_2026_v1_en.docx")); T = doc.tables; st = ("Implemented",)
    def col(t, texts, c=1):
        for r, x in zip(T[t].rows, texts):
            if x: fill.cell(r.cells[c], x)
    col(1, ["Askelpolku Oy (fictional)", "Product team and customer service", "Esimerkkikatu 1, Lahdenranta; tietosuoja@askelpolku.example", "Data protection officer: Nimi Esimerkki, tietosuoja@askelpolku.example"])
    fill.data_rows(T[2], [["1", "Hosting: Kalliopilvi Oy, Finland", "Runs servers and backups. Must follow our instructions, keep data confidential and report breaches within 24 hours."], ["2", "Email: Postilokki AB, Sweden", "Sends reminder messages. Must follow our instructions and delete messages after 30 days."], ["3", "Sub-processors", "Neither processor uses sub-processors."]])
    col(3, ["Askelpolku physiotherapy exercise service", "Version 2.3. No earlier processing under this name."])
    col(4, ["1 February 2027", "The processing is permanent until the service is closed."])
    col(5, ["DPIA version 1.0, first version.", "Product manager (owner), security lead (measures), DPO (advice), physiotherapist (content).", "EDPB template 2026 and ISO 29134.", None, "Included: the mobile application and the customer service. Left out: the accounting system, because it holds no health data.", "20 November 2026", "Approved on 27 November 2026 by the managing director.", None])
    fill.tick(T[5].rows[3].cells[1], "Sensitive data", "Innovative use"); fill.tick(T[5].rows[7].cells[1], "Yes it is going to be published")
    fill.cell(T[5].rows[7].cells[1], "A summary is published on our website.", start=False); fill.cell(T[5].rows[3].cells[1], "A DPIA is made because health data is processed with new technology.", start=False)
    fill.data_rows(T[6], [["1", "Account data", "Name, email address. Users of the service, adults only.", ("No",)], ["2", "Exercise and symptom data", "Exercises done, pain rating, free-text diary. Users of the service.", ("Data concerning health",)]])
    fill.data_rows(T[7], [["1", "Guiding rehabilitation exercises", "Account data and exercise and symptom data"], ["2", "Customer service", "Account data"]])
    fill.data_rows(T[8], [["1", "Data is not used for any other purpose.", None]])
    col(9, ["The user records exercises and symptoms in a mobile application. The service stores them and shows progress. No personal data is entered into AI.", "About 8 000 users in Finland, several times a week for about three months each.", None]); fill.cell(T[9].rows[2].cells[1], "A consumer service used at home. The user makes a contract with Askelpolku Oy.")
    fill.tick(T[9].rows[2].cells[1], "No"); boxes = [p for p in T[9].rows[2].cells[1].paragraphs if p.text.strip() == "No"]; boxes[1]._p.find(".//" + fill.qn("w:sym")).set(fill.qn("w:char"), "F052")
    fill.cell(T[9].rows[2].cells[1], "No data is transferred outside the EEA or accessed from there.", start=False)
    ops = ["Collection", "Use", "Storage", "Sharing and Transfer", "Deletion and Destruction"]
    fill.data_rows(T[10], [["1", "Recording", (ops[0],), "The user enters data in the application."], ["2", "Guidance", (ops[1],), "The service calculates progress and chooses the next exercise by fixed rules."], ["3", "Storage", (ops[2],), "Data is stored in an encrypted database."], ["4", "Reminders", (ops[3],), "The email address is given to Postilokki AB for reminders."], ["5", "Deletion", (ops[4],), "The database deletes data automatically when the retention period ends."]])
    fill.data_rows(T[11], [["All phases", "Mobile application, application server, database, email service", "Servers run in the data centre of Kalliopilvi Oy in Finland. No other systems are connected."]])
    fill.data_rows(T[12], [["1", "No approved code of conduct is followed.", None]])
    fill.data_rows(T[13], [["Purposes 1 and 2", ("(b)",), "Article 6(1)(b): needed to provide the service that the user has ordered. Applies to both purposes."]])
    fill.data_rows(T[14], [["Exercise and symptom data", ("(a)",), "Article 9(2)(a): explicit consent, because the user decides freely whether to record health data."]])
    fill.data_rows(T[15], [["Account data", "Needed for signing in and contact.", "Customer service; Postilokki AB gets the email address", None, "Contract and 6 months", "Time for complaints"], ["Exercise and symptom data", "Needed to choose exercises and show progress.", "The user; Kalliopilvi Oy as host", None, "24 months after last use", "Users often return within two years"], ["Logs and backups", None, None, None, "Log entries 12 months, backups 30 days", None]])
    fill.data_rows(T[16], [["Exercise and symptom data", "Values outside the scale are rejected.", "Checked when entered and in a monthly sample."]])
    for r, x in zip(T[17].rows[1:], ["The same exercises are offered to everyone; nobody loses a service by not recording symptoms.", "Plain-language notice in the application before recording.", "Roles in the database prevent use for marketing.", "Only fields needed for exercises are collected.", "Users can correct their entries at any time.", "Automatic deletion, tested every quarter.", "Encryption, role-based access and integrity checks.", "Record of processing, yearly audit and a named owner."]): fill.cell(r.cells[1], x); fill.tick(r.cells[3], *st)
    for r, x in zip(T[18].rows[1:], ["Users are informed in the application when the account is created. Askelpolku Oy gives the information.", "Users download all their data in the application, as a PDF or a JSON file. The right to portability applies, and the JSON file is used for it.", "Users correct entries themselves. The right to erasure applies: users delete the account in the application, and backups expire in 30 days.", "The right to object does not apply, because the basis is contract and consent. Processing is restricted by locking the account.", "No decisions are made solely by automated means."]): fill.cell(r.cells[1], x); fill.tick(r.cells[3], *st)
    for r, x in zip(T[19].rows[1:], ["Consent is asked on a separate screen and withdrawn in the settings.", "There is a data processing agreement with both processors.", "Not needed, because there are no transfers."]): fill.cell(r.cells[1], x); fill.tick(r.cells[3], *st)
    fill.data_rows(T[20], [["Design", "Health data is stored apart from account data under a random identifier.", None, st], ["Default settings", "Reminders and sharing are off by default.", None, st]])
    fill.data_rows(T[21], [[a, b, None, st] for a, b in [("Authentication", "Users sign in with a passkey or with a password and a one-time code."), ("Access", "Staff see only the data their role needs. Maintenance access is opened for one case at a time and recorded."), ("Encryption", "Data is encrypted in transit with TLS 1.3 and at rest with AES-256."), ("Logging", "Sign-ins, views by staff and changes are logged. The security lead checks the logs weekly."), ("Updates", "Updates every two weeks. Vulnerabilities are scanned daily and fixed by severity."), ("Continuity", "Availability target 99.9 percent. Recovery from backups is tested twice a year."), ("Breaches", "Alerts are handled around the clock by the security lead, who decides on measures. The authority is notified within 72 hours and users without delay."), ("Staff", "Staff are trained yearly and have signed a confidentiality commitment."), ("Assurance", "ISO/IEC 27001 certificate, covers the whole service, valid until 30 April 2028."), ("End of service", "Data is deleted within 30 days after the account is closed.")]])
    fill.data_rows(T[22], [["1", "Detailed picture of the user's health", "Long-term symptom data", "The purpose itself: following symptoms", "Feeling of being watched; embarrassment if seen by others at home"]])
    fill.cell(T[23].rows[0].cells[0], "A pilot of 60 users showed more exercises done than with paper instructions. Paper and a version without symptom data were considered; they did not adapt to pain.", start=False)
    fill.cell(T[24].rows[0].cells[0], "Benefits: faster recovery and fewer visits. The impacts are limited because recording symptoms is voluntary, so the benefits outweigh them.", start=False)
    fill.data_rows(T[25], [["1", "Illegitimate access to symptom data", "Stolen password", "Weak password", "Embarrassment, discrimination"], ["2", "Unwanted modification of entries", "Software error", "Faulty update", "Wrong exercise, pain"], ["3", "Loss of data", "Server failure", "Hardware", "Interrupted rehabilitation"]])
    fill.cell(T[26].rows[0].cells[0], "Scale 1–4 for likelihood (unlikely to almost certain) and severity (minor to critical). Levels 1–4 are acceptable, 8 or more are high.", start=False)
    fill.data_rows(T[27], [["1", "Illegitimate access", "2", "4", "Number of users", "8", "Not acceptable without measures"], ["2", "Unwanted modification", "2", "2", None, "4", "Acceptable"], ["3", "Loss of data", "1", "3", None, "3", "Acceptable"]])
    fill.data_rows(T[28], [["1", "One-time code for all users with a password", "Illegitimate access", "Removes most account takeovers", st]])
    fill.data_rows(T[29], [["1", "Illegitimate access", "One-time code", "1", "4", "4", "Acceptable"], ["2", "Unwanted modification and loss of data", "None", "–", "–", "As above", "Acceptable"]])
    fill.cell(T[30].rows[0].cells[0], "The security lead follows the measures monthly. The product manager reviews the DPIA every year and before major changes.", start=False)
    fill.cell(T[31].rows[0].cells[0], "The DPO advised separating health data from account data. This was done before launch.", start=False)
    fill.tick(T[33].rows[0].cells[0], "APPROVED"); fill.cell(T[33].rows[0].cells[0], "Decision by the managing director of Askelpolku Oy.", start=False)
    fill.unbrand(doc, {"For the European Data Protection Board", "The Chair", "Anu Talus", "Adopted on 10 March 2026", "The European Data Protection Board has adopted the following template:"}, "Adopted", "Fictional example")
    doc.save(d / "01_dpia_edpb_form.docx")
    pdf(d / "02_privacy_notice.pdf", "Askelpolku privacy notice", [(None, ["This notice concerns Askelpolku 2.3. Askelpolku Oy is a fictional company.", "Askelpolku Oy is the controller. Contact: tietosuoja@askelpolku.example."]), ("What we process", ["We process your name, email address, exercises, pain ratings and diary. We do not process personal identity codes or data about criminal convictions."]), ("Your choices", ["You can stop recording symptoms at any time and still use the exercise library."]), ("Thank you", ["Thank you for moving with us. Every step counts!"])])

def muistikello(d):
    """Good. Controller's filled TVA workbook (Finnish) and a processing annex."""
    K = {"C9": "Muistisairaan asiakkaan kotona asumisen tukeminen muistutuksilla ja hälytyksillä.", "C11": "Kotihoidon asiakkaat ja heidän läheisensä sekä kotihoidon työntekijät. Asiakkaat ovat haavoittuvassa asemassa.", "C13": "Rekisterinpitäjä on Kuvitellun Rannikon hyvinvointialue. Käsittelijä on Muistikello Oy, joka ylläpitää palvelua.", "C15": "Nimi, henkilötunnus, osoite, sijainti kotona, hälytykset ja muistutusten kuittaukset. Sijainti ja hälytykset ovat terveystietoja.", "C17": "Noin 400 asiakasta hyvinvointialueella. Tietoja kertyy jatkuvasti.", "C19": "Tiedot kerätään kellosta, siirretään palvelimelle, näytetään työntekijälle ja poistetaan automaattisesti säilytysajan jälkeen.", "C21": "Älykello, matkapuhelinverkko, palvelin ja työntekijän selainkäyttöliittymä. Palvelin sijaitsee Suomessa.", "D21": "Arkkitehtuurikuvaus, liite 2"}
    P = {"C10": "Laki sosiaali- ja terveydenhuollon asiakastietojen käsittelystä 703/2023", "C13": "Hyväksyttyjä käytännesääntöjä ei noudateta.", "D16": "Yleistä etua koskeva tehtävä, tietosuoja-asetuksen 6 artiklan 1 kohdan e alakohta.", "D17": "Palvelu perustuu hyvinvointialueen lakisääteiseen tehtävään järjestää kotihoito.", "D18": "9 artiklan 2 kohdan h alakohta: sosiaali- ja terveydenhuollon palvelut.", "D19": "Henkilötunnusta käytetään asiakkaan yksilöintiin tietosuojalain 29 §:n perusteella.", "D20": "Rikostuomioihin liittyviä tietoja ei käsitellä.", "D21": "Kaikille asiakkaille tarjotaan myös perinteinen turvapuhelin.", "D23": "Asiakkaalle ja läheiselle kerrotaan käsittelystä palvelun aloituskäynnillä. Tiedon antaa kotihoidon työntekijä.", "D25": "Selkokielinen esite.", "D28": "Muistutukset ja hälytykset.", "D29": "Tietoja ei käytetä muihin tarkoituksiin. Käyttöoikeudet ja lokivalvonta estävät muun käytön.", "D32": "Sijainti tarvitaan hälytyksen kohdistamiseen, nimi ja osoite avun lähettämiseen.", "D33": "Sijaintia tallennetaan vain hälytyksen aikana.", "D34": "Työntekijä näkee oman alueensa asiakkaat. Ylläpidon yhteydet avataan tapauskohtaisesti.", "D37": "Hälytystiedot 12 vuotta, sijaintitiedot 3 kuukautta, lokit 5 vuotta ja varmuuskopiot 60 päivää.", "D38": "Asiakastietolain mukaiset ajat.", "D39": "Poisto tapahtuu automaattisesti.", "D42": "Yhteystiedot tarkistetaan puolivuosittain.", "D45": "Salaus siirrossa ja levossa, roolipohjaiset käyttöoikeudet.", "D46": "Muutokset kirjataan lokiin.", "D47": "Saatavuustavoite 99,5 prosenttia. Palautus varmuuskopioista testataan vuosittain.", "D48": "Muistikello Oy ilmoittaa loukkauksesta 24 tunnissa. Hyvinvointialue käsittelee sen tietoturvaloukkausten prosessissa.", "E48": "Tietoturvaloukkausten prosessikuvaus, versio 4"}
    R = {"D9": "Suomi.fi-tunnistus tai henkilöllisyyden tarkistus palvelupisteessä.", "D10": "Kirjaamo vastaa kuukauden kuluessa.", "D13": "Tiedot toimitetaan tulosteena tai sähköisesti.", "D17": "Työntekijä korjaa virheellisen tiedon.", "D20": "Poisto-oikeutta ei ole lakisääteisen säilytysajan aikana.", "D23": "Asiakkaan tiedot merkitään rajoitetuiksi.", "D27": "Siirto-oikeutta ei ole, koska käsittely ei perustu suostumukseen eikä sopimukseen.", "D31": "Vastustaminen käsitellään tapauskohtaisesti palvelupäällikön päätöksellä.", "D34": "Pelkästään automaattisia päätöksiä ei tehdä. Työntekijä arvioi jokaisen hälytyksen."}
    X = {"D10": "Muistikello Oy ja sen alikäsittelijä Verkkomaja Oy.", "D11": "Arvioitu hankinnassa.", "D12": "Tietojenkäsittelysopimus on tehty Muistikello Oy:n kanssa ja Muistikello Oy:llä Verkkomaja Oy:n kanssa.", "E12": "Sopimus 2026/118", "D14": "Tietoja ei siirretä ETA-alueen ulkopuolelle."}
    risks = {}
    for n, (a, b, v, t, m, v2, t2) in enumerate([("Hälytys ei mene perille", "Apu viivästyy", 4, 3, "Varayhteys ja testihälytys", 4, 2), ("Läheinen näkee sijainnin ilman oikeutta", "Yksityisyyden menetys", 3, 2, "Läheisen oikeus vahvistetaan", 3, 1), ("Sivullinen pääsee tietoihin", "Turvattomuus, häpeä", 4, 2, "Monivaiheinen tunnistautuminen", 4, 1), ("Sijaintitieto on virheellinen", "Apu menee väärään paikkaan", 3, 3, "Osoitteen tarkistus puhelimitse", 3, 2)], 17): risks.update({f"B{n}": a, f"C{n}": b, f"D{n}": v, f"E{n}": t, f"G{n}": m, f"H{n}": v2, f"I{n}": t2, f"F{n}": (f"PRODUCT(D{n}:E{n})", v * t), f"J{n}": (f"PRODUCT(H{n}:I{n})", v2 * t2)})
    fill.xlsx(form("LIITE I TVA*.xlsx"), d / "01_tva_muistikello.xlsx", {"Yleiset tiedot": {"B7": "Muistikello 1.8, kotihoidon muistutus- ja hälytyspalvelu (kuvitteellinen)", "B10": "Kuvitellun Rannikon hyvinvointialue, tietosuoja@rannikko.example", "B13": "Kotihoidon palvelupäällikkö, tietoturva-asiantuntija ja tietosuojavastaava", "B16": "Marraskuu 2026", "B19": "25.11.2026"}, "Kuvaus": K, "Tarpeellisuus & oikeasuhteisuus": {"B11": "Kokeilussa hälytysten viive lyheni kolmasosaan. Hyödyt ovat suuremmat kuin haitat, koska sijaintia tallennetaan vain hälytyksen aikana.", "B14": "Turvapuhelin ei tunnista kotoa poistumista. Jatkuva seuranta hylättiin liian puuttuvana."}, "Tietosuojaperiaatteet": P, "Käsittelijät ja siirrot": X, "Rekisteröidyn oikeudet": R, "Riskien arviointi": risks, "Uhat": {"J12": "Hälytys ei mene perille", "I13": "Läheinen näkee sijainnin ilman oikeutta"}, "Hyväksyminen": {"B9": "Kotihoidon johtaja, hyvinvointialuejohtajan valtuuttamana", "B12": "Hyväksytään käyttöönotto kahdella alueella.", "B15": "Ennakkokuulemista ei tarvita, jäännösriskit ovat matalia."}, "Jatkotoimenpiteet": {"B8": "Monivaiheinen tunnistautuminen kaikille", "C8": "Muistikello Oy", "E8": "Kesken", "B9": "Arvioinnin päivitys vuosittain", "C9": "Palvelupäällikkö", "D9": "30.11.2027"}})
    doc = docx.Document(); doc.add_heading("Liite 1: Käsittelytoimien kuvaus (kuvitteellinen)", 0)
    for t in ["Koskee Muistikello 1.8 -palvelua.", "Verkkomaja Oy tuottaa palvelinalustan Suomessa.", "Työntekijät kirjautuvat hyvinvointialueen tunnistuspalvelulla.", "Palvelu päivitetään kahdesti vuodessa. Haavoittuvuudet tutkitaan kuukausittain.", "Sopimuksen päättyessä tiedot palautetaan hyvinvointialueelle ja poistetaan 90 päivässä.", "Muistikello Oy:n henkilöstö on koulutettu ja allekirjoittanut salassapitositoumuksen."]: doc.add_paragraph(t)
    doc.save(d / "02_liite_kasittelytoimet.docx")

def laakepolku(d):
    """Medium. Supplier's Digi-HTA questionnaire (English) and THL forms (Finnish, codes)."""
    doc = docx.Document(form("Digi-HTA*.docx"))
    for i, t in sorted({8: "Laakepolku 5.1 (fictional) is a medication diary. It consists of a mobile application, an interface server and a database, hosted in Finland by Pilvilaituri Oy. It reads prescriptions through Kanta services.", 21: "Citizens sign in with Suomi.fi. Administrators sign in with a smart card. Each citizen sees only their own data, and administrators see no health data.", 43: "Updates are released every six weeks. Packages are signed, and the application checks the signature.", 63: "Prescriptions, medicines taken, side effects in free text, name, personal identity code and telephone model. Prescriptions and side effects are health data.", 67: "The data is needed to remind the citizen about medicines and to show what has been taken. Anonymous statistics are made for research if the citizen allows it.", 71: "Data is kept until the citizen deletes it or has not used the application for 36 months. Backups are kept for 14 days. The database is encrypted with AES-256.", 73: "Data is stored in Finland. Pilvilaituri Oy has access to the servers but not to the decryption keys.", 77: "Laakepolku Oy is the controller for the diary. Pilvilaituri Oy is a processor. No data is transferred outside the EEA.", 89: "Log entries are sent to a central log system and kept for 5 years.", 91: "ISO/IEC 27001 certificate, covering development and operation, valid until 31 October 2027."}.items(), reverse=True): fill.after(doc, i, t)
    doc.paragraphs[0].insert_paragraph_before("FICTIONAL EXAMPLE on a public form.")
    doc.save(d / "01_digihta_laakepolku.docx")
    sec = {7: "X", 12: "X", 16: "X", 17: "X", 18: "X", 20: "X", 21: "X", 22: "X", 23: "M", 45: "X", 46: "X", 47: "X", 49: "X", 51: "X", 53: "X", 56: "X", 58: "X", 60: "X", 62: "U", 66: "X", 68: "X", 69: "U", 72: "X", 73: "X", 31: "es"}
    note = {23: "Lokien seurantaväline vaihdettu versiossa 5.1", 62: "Pilvilaituri Oy", 69: "Pilvilaituri Oy", 31: "Ei ammattilaiskäyttäjiä"}
    dig = {n: "X" for n in (4, 6, 53, 59, 65, 69, 70, 71, 72, 73, 74, 77, 78, 82, 83, 85, 86, 97, 103)}
    fill.xlsx(form("THL-maarays_5-2024*.xlsx"), d / "02_jarjestelmalomake_laakepolku.xlsx", {"JärjestelmälomakePerustiedot": {"B6": "Laakepolku Oy (kuvitteellinen)", "B10": "Laakepolku", "B12": "5.1", "B13": "Kansalaisen lääkityspäiväkirja, joka hakee reseptit Kanta-palveluista.", "B14": "kyllä", "B18": "A2", "B19": "korkea riskitaso", "B21": "3h4", "B23": "1) suoraan", "B25": "1) reseptikeskus", "B34": "kyllä", "B37": "Tietoturvallisuuden arviointi hyväksytty 15.9.2026, Arviointilaitos Esimerkki Oy", "B39": "tuki@laakepolku.example", "B40": "1.10.2026"}, "Tietoturvavaatimukset": {**{f"M{k}": v for k, v in sec.items()}, **{f"N{k}": v for k, v in note.items()}}, "Digit. palvelujen vaatimukset": {f"K{k}": v for k, v in dig.items()}})
    fill.xlsx(form("Riskiarvio*.xlsx"), d / "03_riskiarvio_laakepolku.xlsx", {"Riskiarviotyökalu": {"C3": "Laakepolku", "C4": "Laakepolku Oy", "C5": "5.1", "C6": "ei", "C7": "kyllä", "C9": 2, "C11": 1, "C12": 3, "C13": 1, "C16": 3, "C17": 1, "C19": 1, "C20": 2, "C21": 2}})

def etavire(d):
    """Low. The HUS screening form (cleaned copy) and a brochure. Mostly ticks and references."""
    blank = d / "blank.tmp"; clean_hus.clean(form("HUS*.docx"), blank); doc = docx.Document(blank); blank.unlink(); R = doc.tables[0].rows
    def tick(row, *starts, col=1):
        for s in starts:
            p = next(p for p in R[row].cells[col].paragraphs if p._p.xpath("string(.)").replace("☐", "").replace("☒", "").strip().startswith(s) and "☐" in p._p.xpath("string(.)"))
            e = next(e for e in p._p.iter(fill.qn("w:t")) if e.text and "☐" in e.text); e.text = e.text.replace("☐", "☒", 1)
    def say(row, text, col=0): fill.cell(R[row].cells[col], text, start=col == 1)
    say(0, "Arvioinnin kohde: Etävire, etäkuntoutuksen videopalvelu (kuvitteellinen)."); tick(0, "Kyllä"); tick(1, "Kuvattu"); tick(2, "Kuvattu"); say(2, "Henkilötiedot: ks. projektisuunnitelma."); tick(3, "Kuvattu"); say(3, "Käyttötarkoitus: ks. projektisuunnitelma.")
    tick(4, "Ei vielä tiedossa"); tick(5, "Ei vielä tiedossa"); tick(6, "Kyllä"); tick(7, "Osittain"); tick(8, "Kyllä"); tick(9, "Ei vielä tiedossa"); tick(10, "Ei"); tick(11, "Ei"); tick(12, "Kyllä"); tick(13, "Kyllä")
    tick(14, "Arkaluonteisten", "Heikossa asemassa", col=0); tick(14, "Kyllä"); tick(15, "Ei"); tick(16, "Kyllä, kun puutteet"); say(17, "Kyllä, koska käsitellään terveystietoja laajasti.", 1); say(18, "Projektipäällikkö, 3.11.2026", 1)
    doc.paragraphs[0].insert_paragraph_before("KUVITTEELLINEN ESIMERKKI. Ei HUSin asiakirja."); doc.save(d / "01_tarvekartoitus_etavire.docx")
    pdf(d / "02_esite_etavire.pdf", "Etävire", [(None, ["Etävire tuo fysioterapeutin olohuoneeseesi. Etävire Oy on kuvitteellinen yritys."]), ("Näin se toimii", ["Asiakas avaa videoyhteyden tabletilla, ja fysioterapeutti ohjaa liikkeet. Harjoitusvideot voidaan tallentaa.", "Videoyhteys on salattu."]), ("Asiakkaamme kertovat", ["Paras hankinta vuosiin! Kuntoutujat viihtyvät ja matkat vähenevät.", "Hinta alkaen 49 euroa kuukaudessa. Pyydä tarjous!"])])

def kuntokirja(d):
    """Low, and different in kind: the organisation's own security plan on the THL form, one product description."""
    doc = docx.Document(form("Tietoturvasuunn*.docx")); P = doc.paragraphs
    for i, t in sorted({41: "Kuvitellun Rannikon hyvinvointialue. Suunnitelma koskee sosiaali- ja terveyspalveluja.", 60: "Tietosuojavastaava on Nimi Esimerkki, tietosuoja@rannikko.example. Tietoturvan omavalvontaa seurataan vuosikellon mukaan.", 91: "Häiriöistä ilmoitetaan palvelupisteeseen. Tietoturvaloukkaukset käsittelee tietoturvaryhmä, ja tietosuojavaltuutetulle ilmoitetaan 72 tunnissa.", 110: "Henkilökunta koulutetaan tietosuojaan ja tietoturvaan ennen käyttöoikeuksien avaamista ja sen jälkeen vuosittain.", 151: "Järjestelmien vaatimustenmukaisuus tarkistetaan ennen käyttöönottoa.", 162: "Päivitykset testataan ennen asennusta. Haavoittuvuuksia seurataan viikoittain.", 184: "Käyttöoikeudet myönnetään tehtävän mukaan ja poistetaan palvelussuhteen päättyessä. Toimittajan etäyhteydet hyväksytään kerrallaan.", 191: "Työntekijät tunnistautuvat toimikortilla.", 218: "Lokitietoja seurataan pistokokein kuukausittain. Lokit säilytetään 12 vuotta.", 265: "Varmuuskopiot otetaan päivittäin ja palautusta harjoitellaan kerran vuodessa."}.items(), reverse=True): fill.after(doc, i, t)
    doc.paragraphs[0].insert_paragraph_before("KUVITTEELLINEN ESIMERKKI julkisella lomakkeella.")
    doc.save(d / "01_tietoturvasuunnitelma.docx")
    doc = docx.Document(); doc.add_heading("Kuntokirja 3.0: tuotekuvaus (kuvitteellinen)", 0)
    for t in ["Kuntokirja on kuntoutussuunnitelmien laatimiseen tarkoitettu selainsovellus.", "Järjestelmä on luokkaa B.", "Järjestelmässä käsitellään asiakkaan nimi, henkilötunnus, kuntoutussuunnitelma ja arviot.", "Tuotteen toimittaja on Kuntokirja Oy."]: doc.add_paragraph(t)
    doc.save(d / "02_tuotekuvaus_kuntokirja.docx")

def tuikku(d):
    """Nearly nothing: a brochure only."""
    pdf(d / "01_tuikku_brochure.pdf", "Tuikku: brighter mornings", [(None, ["Tuikku is the friendliest wellbeing companion on the market. Tuikku Oy is a fictional company.", "Our clever AI learns what makes you smile and suggests a small good deed every morning.", "Privacy matters to us, and your data is always safe.", "More than 100 000 happy mornings. Prices from 4 euros per month."])])

def haavakaari(d):
    """Contradictory: the mixed pack from phase 0."""
    for f in sorted((WORK / "phase0/pack").glob("0[1-5]_*")): shutil.copy(f, d / f.name)

SETS = [askelpolku, muistikello, laakepolku, haavakaari, kuntokirja, etavire, tuikku]
if __name__ == "__main__":
    OUT = Path(sys.argv[1]).resolve()
    for f in SETS: d = folder(f.__name__); f(d); print(f.__name__, [x.name for x in sorted(d.iterdir())])
