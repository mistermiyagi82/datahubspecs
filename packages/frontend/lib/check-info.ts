export interface CheckInfo {
  explanation: string;
  advice?: string;
}

const CHECK_INFO: Record<string, CheckInfo> = {
  // Phase 1 — Bestandscontrole
  '1.1': {
    explanation: 'Controleert of het bestand aanwezig en leesbaar is.',
    advice: 'Zorg dat het bestand niet vergrendeld of beschadigd is en probeer opnieuw te uploaden.',
  },
  '1.2': {
    explanation: 'Bepaalt het bestandsformaat (CSV, Excel, JSON, XML) op basis van inhoud en extensie.',
    advice: 'Zorg dat de bestandsextensie overeenkomt met de inhoud. Sla het bestand opnieuw op in het juiste formaat.',
  },
  '1.3': {
    explanation: 'Controleert of het bestand daadwerkelijk data bevat en niet leeg is.',
    advice: 'Het bestand lijkt leeg. Controleer of je het juiste bestand hebt geüpload.',
  },
  '1.4': {
    explanation: 'Detecteert de tekenset (encoding) van het bestand. UTF-8 is de standaard.',
    advice: 'Sla het bestand opnieuw op als UTF-8 via Excel (Bestand → Opslaan als → CSV UTF-8) of een teksteditor zoals Notepad++.',
  },
  '1.5': {
    explanation: 'Detecteert het scheidingsteken (komma, puntkomma, tab) in CSV-bestanden.',
    advice: 'Controleer of het bestand consistent één scheidingsteken gebruikt en dat dit overeenkomt met de verwachte opmaak.',
  },
  '1.6': {
    explanation: 'Probeert het bestand volledig in te lezen. Mislukt dit, dan is de structuur beschadigd.',
    advice: 'Open het bestand in Excel of een teksteditor en controleer op onverwachte lege regels, oneven aanhalingstekens of beschadigde tekens.',
  },
  '1.7': {
    explanation: 'Controleert of de bestandsgrootte binnen de toegestane limiet valt.',
    advice: 'Het bestand is te groot. Splits het op in kleinere bestanden of verwijder onnodige kolommen en rijen.',
  },
  '1.8': {
    explanation: 'Controleert de breedte van kolommen in fixed-width bestanden.',
    advice: 'Controleer de kolomdefinitie: de kolombreedtes komen niet overeen met de verwachte specificatie.',
  },
  '1.9': {
    explanation: 'Detecteert het herhalende element in XML- en JSON-bestanden (de recordstructuur).',
    advice: 'Controleer of het XML- of JSON-bestand een consistente en geneste recordstructuur heeft.',
  },
  '1.10': {
    explanation: 'Bepaalt het root-type van JSON-bestanden (array of object).',
    advice: 'Het JSON-bestand heeft een onverwachte structuur. Verwacht wordt een array van objecten als top-niveau element.',
  },

  // Phase 2 — Structuurherkenning
  '2.1': {
    explanation: 'Controleert of de kolomkoppen aanwezig, uniek en niet leeg zijn.',
    advice: 'Zorg dat de eerste rij kolomnamen bevat, dat geen enkele naam leeg is en dat er geen dubbele namen voorkomen.',
  },
  '2.2': {
    explanation: 'Controleert of elke rij evenveel kolommen heeft als de headerrij.',
    advice: 'Sommige rijen hebben een afwijkend aantal kolommen. Controleer op ontbrekende scheidingstekens of aanhalingstekens die meerdere velden samenvoegen.',
  },
  '2.3': {
    explanation: 'Detecteert volledig lege rijen of kolommen die de data kunnen verstoren.',
    advice: 'Verwijder lege rijen en kolommen. In Excel: selecteer de lege rij/kolom, klik rechts en kies Verwijderen.',
  },
  '2.4': {
    explanation: 'Controleert of het bestand voldoende rijen en kolommen bevat voor analyse.',
    advice: 'Het bestand heeft te weinig rijen of kolommen. Controleer of je het volledige bestand hebt geüpload.',
  },
  '2.5': {
    explanation: 'Controleert of alle werkbladen in een Excel-bestand zijn meegenomen in de validatie.',
    advice: 'Niet alle werkbladen konden worden gelezen. Controleer of er verborgen of beveiligde werkbladen zijn.',
  },
  '2.6': {
    explanation: 'Detecteert verborgen rijen of kolommen in Excel-bestanden die onverwachte data kunnen bevatten.',
    advice: 'Maak verborgen rijen/kolommen zichtbaar via het menu Opmaak → Rijen/Kolommen verbergen opheffen en controleer de inhoud.',
  },
  '2.7': {
    explanation: 'Controleert of arrays in JSON-bestanden consistent dezelfde sleutels gebruiken.',
    advice: 'Niet alle records hebben dezelfde velden. Zorg dat elk object in de array dezelfde sleutels bevat.',
  },
  '2.8': {
    explanation: 'Controleert of er geen dubbele sleutels voorkomen in JSON-objecten.',
    advice: 'Dubbele sleutels in JSON zijn niet toegestaan. Verwijder of hernoem de duplicaten.',
  },
  '2.9': {
    explanation: 'Controleert of de nesteldiepte van JSON- of XML-structuren niet te complex is.',
    advice: 'De data-structuur is te diep genest. Overweeg de data te flattten voordat je het uploadt.',
  },
  '2.10': {
    explanation: 'Detecteert samengevoegde cellen in Excel die problemen kunnen veroorzaken bij verwerking.',
    advice: 'Maak samengevoegde cellen los via Opmaak → Cellen → Uitlijning → Cellen samenvoegen uitvinken, en vul ontbrekende waarden in.',
  },
  '2.11': {
    explanation: 'Detecteert cellen met formules in Excel in plaats van berekende waarden.',
    advice: 'Vervang formules door vaste waarden: selecteer alle cellen (Ctrl+A), kopieer, en plak als Waarden (Ctrl+Shift+V).',
  },
  '2.12': {
    explanation: 'Controleert of de headerrij niet herhaald voorkomt als datarij.',
    advice: 'De kolomnamen verschijnen ook als datarij. Verwijder de dubbele headerrij.',
  },
  '2.13': {
    explanation: 'Detecteert tekenen van handmatige bewerkingen die de data kunnen hebben aangetast.',
    advice: 'Er zijn aanwijzingen voor handmatige aanpassingen. Controleer op inconsistenties zoals gemengde opmaak, extra spaties of afwijkende notaties.',
  },

  // Phase 3 — Statistieken
  '3.1': {
    explanation: 'Meet de vulgraad (het percentage gevulde cellen) per kolom.',
    advice: 'De vulgraad is lager dan verwacht. Controleer op lege cellen of waarden die als leeg worden geïnterpreteerd (spaties, streepjes).',
  },
  '3.2': {
    explanation: 'Detecteert het datatype van elke kolom (tekst, getal, datum, boolean).',
    advice: 'Het gedetecteerde datatype wijkt af van verwacht. Controleer of alle waarden in de kolom hetzelfde formaat hebben.',
  },
  '3.3': {
    explanation: 'Meet de uniciteit van waarden per kolom en detecteert onverwachte duplicaten.',
    advice: 'Er zijn meer duplicaten dan verwacht. Controleer of de kolom als sleutelkolom is bedoeld en of duplicaten terecht zijn.',
  },
  '3.4': {
    explanation: 'Berekent statistische kenmerken zoals minimum, maximum, gemiddelde en mediaan voor numerieke kolommen.',
  },

  // Phase 4 — Inhoudscontrole
  '4.1': {
    explanation: 'Controleert of verplichte kolommen aanwezig zijn in het bestand.',
    advice: 'Een of meer verplichte kolommen ontbreken. Controleer de kolomnamen op typfouten of afwijkende naamgeving.',
  },
  '4.2': {
    explanation: 'Controleert of datumkolommen geldige en consistente datumnotaties bevatten.',
    advice: 'Ongeldige datumwaarden gevonden. Zorg dat alle datums hetzelfde formaat hebben (bijv. DD-MM-YYYY of YYYY-MM-DD).',
  },
  '4.3': {
    explanation: 'Controleert of numerieke kolommen geldige getallen bevatten zonder tekst of vreemde tekens.',
    advice: 'Ongeldige numerieke waarden gevonden. Controleer op tekens als valutasymbolen, puntkomma\'s of tekstwaarden als "N/A".',
  },
  '4.4': {
    explanation: 'Controleert of waarden in een kolom overeenkomen met een toegestane lijst van waarden.',
    advice: 'Ongeldige waarden gevonden die niet in de toegestane lijst staan. Controleer op typfouten of gebruik de juiste categorienamen.',
  },
  '4.5': {
    explanation: 'Controleert of numerieke waarden binnen het opgegeven minimum-maximum bereik vallen.',
    advice: 'Waarden buiten het verwachte bereik aangetroffen. Controleer op invoerfouten of extreme uitschieters.',
  },
  '4.6': {
    explanation: 'Controleert op inconsistente spelling of hoofdlettergebruik binnen een kolom.',
    advice: 'Inconsistente schrijfwijzen gevonden (bijv. "Amsterdam" en "amsterdam"). Standaardiseer de waarden.',
  },
  '4.7': {
    explanation: 'Controleert of patroonvelden zoals IBAN, BSN of e-mailadressen het juiste formaat hebben.',
    advice: 'Ongeldige waarden gevonden die niet voldoen aan het verwachte patroon. Controleer op typfouten of afwijkende notaties.',
  },
  '4.8': {
    explanation: 'Controleert of sleutelkolommen volledig uniek zijn (geen dubbele records).',
    advice: 'Dubbele waarden in sleutelkolom gevonden. Controleer op dubbele invoer of verwijder duplicaten na verificatie.',
  },
  '4.9': {
    explanation: 'Controleert of referentiekolommen geldig zijn in relatie tot andere kolommen of lijsten.',
    advice: 'Verwijzingen naar niet-bestaande waarden gevonden. Controleer de referentiedata op volledigheid.',
  },
  '4.10': {
    explanation: 'Controleert of tekstkolommen niet onverwacht lang of kort zijn.',
    advice: 'Onverwachte tekstlengtes gevonden. Controleer op afgekapte waarden of aaneengeplakte velden.',
  },
  '4.11': {
    explanation: 'Controleert op ongewenste witruimte aan het begin of einde van tekstwaarden.',
    advice: 'Extra spaties gevonden in waarden. Gebruik TRIM()-functie in Excel om spaties te verwijderen.',
  },
  '4.12': {
    explanation: 'Controleert of tijdstempelkolommen geldige en consistente notaties bevatten.',
    advice: 'Ongeldige tijdstempelwaarden gevonden. Zorg voor een consistente ISO 8601-notatie (YYYY-MM-DDTHH:MM:SS).',
  },

  // Phase 5 — Consistentiecontrole
  '5.1': {
    explanation: 'Controleert of begindatums altijd vóór einddatums liggen.',
    advice: 'Rijen gevonden waarbij de begindatum na de einddatum ligt. Controleer op invoerfouten of omgewisselde kolommen.',
  },
  '5.2': {
    explanation: 'Controleert of berekende totalen overeenkomen met de som van hoeveelheid × prijs.',
    advice: 'Rekenkundige inconsistenties gevonden. Controleer of de totaalkolom klopt of pas de berekening aan.',
  },

  // Phase 6 — Statistische analyse
  '6.1': {
    explanation: 'Detecteert statistische uitschieters in numerieke kolommen via IQR- of standaarddeviatiemethode.',
    advice: 'Uitschieters gevonden. Controleer of dit geldige extreme waarden zijn of invoerfouten.',
  },
  '6.2': {
    explanation: 'Detecteert onverwachte patronen of anomalieën in de distributie van kolomwaarden.',
    advice: 'Ongebruikelijke distributiepatronen gevonden. Controleer of de data representatief is voor de verwachte populatie.',
  },

  // Phase 7 — AI-audit
  '7.1': {
    explanation: 'AI analyseert kolomnamen en voorbeeldwaarden en genereert een leesbare audit-observatie.',
  },
  '7.2': {
    explanation: 'AI detecteert semantische inconsistenties en onverwachte verbanden tussen kolommen.',
  },
  '7.3': {
    explanation: 'AI beoordeelt of de data compleet en representatief lijkt voor het opgegeven doel.',
  },
  '7.4': {
    explanation: 'AI signaleert mogelijke privacygevoelige kolommen (BSN, namen, adressen).',
    advice: 'Mogelijk privacygevoelige data gedetecteerd. Controleer of de AVG-richtlijnen worden nageleefd.',
  },
  '7.5': {
    explanation: 'Berekent een overall datakwaliteitsscore (0–100) op basis van alle bevindingen.',
  },
};

export default CHECK_INFO;

export function getCheckInfo(checkId: string): CheckInfo | undefined {
  return CHECK_INFO[checkId];
}
