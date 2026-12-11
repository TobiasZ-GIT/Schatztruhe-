# Schatztruhe AR als Marketing-Produkt

Die Schatztruhe ist ein AR-Gewinnspiel im Browser, das Marken in ihrem eigenen Branding einsetzen. Dieses Dokument beschreibt Positionierung, Einrichtung, Datenfluss, Recht und Vertrieb.

## Auf einen Blick

| Datei | Wofür |
|---|---|
| `index.html` | Das Spiel. Ohne Einstellungen erscheint ein neutrales Platzhalter-Branding. |
| `studio.html` | Kampagnen-Baukasten: Vorlage wählen, einstellen, live im Handy prüfen, Link, QR-Code oder JSON weitergeben, Demo-Funnel ansehen. |
| `marken.html` | Verkaufsseite unter dem Produktnamen Admersive, mobil zuerst: Vorlagen-Galerie (Schatztruhe verfügbar, weitere in Arbeit), individuelle Konzepte, spielbare Demo. Kontaktknöpfe erscheinen, sobald `CONTACT` im Skript gesetzt ist. |
| `campaigns/*.json` | Eine Datei pro Kampagne. Aufruf mit `index.html?c=ID`. |
| `assets/` | Schriften (lokal), Screenshots und das Vorschaubild für Social Media. |
| `external/` | three.js, AR-Engine und QR-Code-Bibliothek, jeweils mit Lizenztext. |

## Positionierung

**Satz für die Präsentation:** Das Gewinnspiel, das im Wohnzimmer Ihrer Kundschaft steht.

**Zielkunden:**
- Marketing-Teams von Konsumgütermarken, etwa Lebensmittel, Getränke, Kosmetik und Sport.
- Handel.
- Event- und Messeveranstalter.
- Agenturen, die Aktivierungs-Kampagnen verkaufen.

**Nutzen für die Marke:**
1. **Aktive Markenzeit statt Klick:** Die Spielenden lösen drei Rätselschritte an einem Objekt mit dem Logo der Marke.
2. **Verdiente Belohnung:** Der Gutschein erscheint im Moment der größten Freude, mit Button in den Shop. Hintergrund ist der IKEA-Effekt (Norton, Mochon & Ariely, 2012).
3. **Leads mit sauberer Einwilligung:**
   - Teilnahmen gehen direkt an das System der Marke.
   - Der Wortlaut der Einwilligung wird mitgeschickt.
4. **Eingebaute Reichweite:** Ein Foto im Markenrahmen mit Hashtag, mit einem Tipp geteilt.
5. **Messbar ohne Cookies:** Jeder Schritt wird als Ereignis gemeldet.
6. **Niemand fällt heraus:**
   - AR auf iPhone und Android.
   - Sonst dieselbe Truhe als 3D-Szene oder auf einem eigenen Foto.

**Wichtig für Präsentationen:** Es gibt noch keine eigenen Erfolgszahlen. Bitte keine Benchmark-Zahlen versprechen. Stattdessen den eingebauten Funnel anbieten, damit die Marke ihre eigenen Zahlen bekommt.

## Eine Kampagne einrichten

1. **Einstellen:** `studio.html` öffnen und zuerst die Vorlage wählen (heute die Schatztruhe; `studio.html?vorlage=schatztruhe` springt direkt hinein). Danach unter „Beispiel“ eine Beispielmarke laden oder neutral beginnen.
   - Marke, Truhe, Texte, Gutschein, Verlosung, Rechtliches und Teilen ausfüllen.
   - Der Baukasten prüft die Farben mit denselben Regeln wie das Spiel und stempelt jede Prüfung: „passt“, „ersetzt“ (das Spiel weicht auf Schwarz aus), „nur Fläche“ (Zweitfarbe zu hell für Text) oder „zu wenig“. Fehlen Pflichtangaben, steht dort „fehlt“.
2. **Abstimmen:** „Weitergeben“ erzeugt einen Link mit allen Einstellungen und einen QR-Code.
   - Damit kann das Team der Marke die Kampagne sofort auf dem eigenen Handy in AR testen.
   - Ein hochgeladenes Logo passt nicht in den Link. Dafür eine Logo-Adresse eintragen oder die JSON-Datei nutzen.
3. **Live schalten:**
   - „JSON speichern“, die Datei als `campaigns/ID.json` ablegen und den Demo-Modus darin ausschalten (`"demo": false`).
   - Den Empfänger für Teilnahmen eintragen.
   - Aufruf: `index.html?c=ID&utm_source=packung`. Die Quelle taucht in den Ereignissen auf, so lassen sich Packung, Plakat und Newsletter vergleichen.
4. **Domain:** Alles sind statische Dateien. Sie laufen auf jedem Webserver, etwa `aktion.marke.de`. HTTPS ist Pflicht für Kamera und AR.

## Einstellungen (Auszug)

| Bereich | Schlüssel | Bedeutung |
|---|---|---|
| `brand` | `name`, `logo`, `url`, `color`, `color2`, `bg`, `ink`, `font`, `display`, `hand`, `placeholder` | Markenname, Logo (https-Adresse oder Datei), Website. `color` ist die Hauptfarbe (Knöpfe, Flächen), `color2` die Zweitfarbe (Versatz, Links, Markierungen), `bg` das Papier, `ink` die Schrift. Dunkles Papier schaltet auf Nachtdruck. `font`/`display`: Archivo, Inter, Fraunces, Montserrat, Nunito, Pirata One (nur Überschriften). `hand`: Druckbild 0 ruhig, 1 Druck, 2 Zine. `placeholder: true` zeigt „Ihr Logo“. |
| `chest` | `wood` (eiche, nacht, hell, weiss), `metal` (gold, silber, kupfer, schwarz, marke), `emblem` | Holz und Beschläge der Truhe, Logo-Plakette auf dem Deckel |
| `copy` | `title`, `intro`, `winTitle`, `winText`, `outroTitle`, `outroText`, `ctaText` | Alle Texte. Platzhalter: `{brand}`, `{prize}`, `{end}` |
| `reward` | `enabled`, `title`, `text`, `code`, `ctaText`, `ctaUrl` | Sofort-Gutschein in der Truhe |
| `draw` | `enabled`, `prize`, `text`, `end` (JJJJ-MM-TT), `minAge`, `newsletter`, `newsletterText`, `endpoint` | Verlosung mit Formular. Nach dem Teilnahmeschluss schließt das Formular von selbst. |
| `legal` | `organizer`, `terms`, `privacy`, `imprint` | Veranstalter und Links zu den Rechtstexten |
| `share` | `text`, `hashtag`, `url` | Teilen-Text, Hashtag im Foto, geteilter Link |
| `ar` | `engine` (8thwall, webxr, none) | AR-Technik, siehe Lizenz unten |
| `analytics` | `dataLayer`, `endpoint` | Ereignisse an den Google Tag Manager und/oder per `sendBeacon` an einen eigenen Empfänger |
| — | `id`, `demo` | Kampagnen-ID. Im Demo-Modus wird nichts gesendet und nur im eigenen Browser gezählt. |

Konfigurationen aus Links werden geprüft:
- Nur bekannte Schlüssel mit dem richtigen Typ werden übernommen.
- Links erlauben nur `https`, `http` und `mailto` (oder relative Pfade).
- Empfänger für Teilnahmen und Analytics müssen `https` sein.
- Texte werden nie als HTML eingefügt.

## Teilnahmen empfangen

Das Formular sendet pro Teilnahme ein `POST` mit `Content-Type: text/plain`. Der Inhalt ist JSON, so entsteht keine CORS-Vorabanfrage:

```json
{
  "campaign": "roestwerk",
  "firstName": "Alex",
  "email": "alex@example.org",
  "newsletter": true,
  "newsletterText": "Ja, Röstwerk Kaffee darf mir per E-Mail …",
  "ageConfirmed": 18,
  "termsAccepted": true,
  "termsUrl": "https://…",
  "reward": "TRUHE-CAPPU",
  "playSeconds": 74,
  "mode": "8w",
  "submittedAt": "2026-12-11T09:30:00.000Z",
  "page": "https://aktion.marke.de/index.html"
}
```

Der Empfänger muss mit `Access-Control-Allow-Origin` antworten, sonst meldet das Formular einen Fehler, obwohl die Daten angekommen sind. Geeignet sind:
- ein eigener kleiner Server,
- ein Formular-Dienst mit CORS,
- ein Google Apps Script,
- der Webhook eines CRM.

Wer gewinnt, wird außerhalb des Spiels gezogen, aus den gesammelten Teilnahmen.

## Ereignisse

| Ereignis | Wann |
|---|---|
| `truhe_view` | Seite geöffnet (mit `source` aus `utm_source`) |
| `truhe_start` | Spiel gestartet (`mode`: 8w, xr, cam, 3d) |
| `truhe_placed` | Truhe steht auf dem Boden |
| `truhe_rune`, `truhe_unlocked` | Zeichen gefunden, Schloss offen |
| `truhe_opened` | Truhe offen (`seconds` Spielzeit) |
| `truhe_reward_view`, `truhe_code_copy`, `truhe_cta` | Gutschein gesehen, Code kopiert, Shop-Button |
| `truhe_form_open`, `truhe_lead` | Formular geöffnet, Teilnahme abgeschickt (`newsletter` ja/nein) |
| `truhe_photo`, `truhe_share` | Foto erstellt, geteilt (`kind`: photo, link, copy, download) |
| `truhe_quit`, `truhe_outro`, `truhe_replay` | Beendet (mit Phase), Abschluss-Bildschirm, neue Runde |

## Recht und Datenschutz (Deutschland, keine Rechtsberatung)

- [ ] **Teilnahmebedingungen.** Sie enthalten:
  - Veranstalter und Zeitraum,
  - wer teilnehmen darf (Alter, Wohnsitz, Ausschluss von Mitarbeitenden),
  - die Preise,
  - wie gewonnen wird und wie man benachrichtigt wird,
  - Barauszahlung, Rechtsweg.
- [ ] **Datenschutzhinweise nach Art. 13 DSGVO:**
  - Zweck und Rechtsgrundlage,
  - Empfänger,
  - Speicherdauer,
  - Rechte der Betroffenen.
- [ ] **Impressum** nach § 5 DDG.
- [ ] **Kopplungsverbot:** Der Newsletter ist getrennt, freiwillig und nie vorangekreuzt. Das Spiel macht das schon so.
- [ ] **Double-Opt-in** für den Newsletter im E-Mail-System der Marke. Die Checkbox allein reicht nicht.
- [ ] **Mindestalter und Teilnahmeschluss** gesetzt. Gewinnspiele ohne Kaufzwang: „Teilnahme kostenlos“ steht im Spiel.
- [ ] **Speichern im Browser** (§ 25 TDDDG): Der Demo-Zähler nutzt `localStorage` nur im Demo-Modus. Live-Kampagnen speichern nichts im Browser.
- [ ] **Gutschein-Codes** stehen in der Konfiguration und sind damit öffentlich lesbar.
  - Das ist in Ordnung für allgemeine Codes (gleicher Code für alle).
  - Einmal-Codes brauchen einen Server (Ausbaustufe).
- [ ] **Keine Drittanbieter beim Laden:** Schriften, three.js und AR-Engine liegen auf dem eigenen Server. Das Kamerabild wird nur im Browser verarbeitet.

## Lizenz: vor dem ersten bezahlten Auftrag klären

Die AR-Engine (8th Wall, Niantic Spatial) ist kostenlos, aber ihr Lizenzvertrag schränkt kommerzielle Nutzung ein. Abschnitt 1.2 verbietet den Einsatz in einem Produkt oder Dienst, der **(1) gegen Entgelt angeboten wird und (2) dessen Wert ganz oder im Wesentlichen aus der Funktion der Software stammt**. Außerdem verbietet er, damit ein „im Wesentlichen ähnliches“ oder konkurrierendes Produkt anzubieten.

Ein AR-Gewinnspiel, das an Marken verkauft wird, kann darunter fallen.

**Empfehlung, bevor Geld fließt:**
1. Schriftliche Freigabe von Niantic Spatial einholen oder anwaltlich prüfen lassen.
2. Bis dahin bezahlte Kampagnen mit `"ar": {"engine": "webxr"}` fahren (WebXR auf Android, sonst 3D) oder mit `"none"` (Kamera, 3D und Foto, ganz ohne die Engine). Der Baukasten bietet beides unter „Technik“ an.
3. Alternativ eine kommerziell lizenzierte Web-AR-Engine einbinden. Das ist kostenpflichtig.

Die Namensnennung, die die Lizenz verlangt, steht im Spiel, auf der Pitch-Seite und in der README.

## Verkaufen

**Unterlagen** liegen in `vertrieb/`, alle im Druckbild der Marke und druckbar auf A4:
- `onepager.html`: ein Blatt zum Mitgeben, mit QR-Code zur Demo und ausfüllbarem Kontakt.
- `leitfaden.html`: intern, Vorbereitung, Gesprächsablauf, Einwände, was man nicht verspricht.
- `angebot.html`: Angebotsvorlage mit Paketwahl, eigenen Preisen, Zusatzpositionen und automatischer Summe.

Eingetragene Werte bleiben im eigenen Browser gespeichert. Ein Pitch-Deck gibt es zusätzlich als Präsentation.

**Die beste Präsentation ist die eigene Marke im eigenen Raum.** Fünf Minuten vor dem Termin im Baukasten Logo und Farben der Marke eintragen. Im Termin den QR-Code zeigen, und der Kunde stellt seine eigene Truhe auf den Konferenzraumboden.

**Einwände und Antworten:**

| Einwand | Antwort |
|---|---|
| „AR ist doch Spielerei.“ | Jeder Schritt wird gemessen, von Aufruf bis Teilnahme. Sie sehen, ob es wirkt. |
| „Unsere Kundschaft hat ältere Handys.“ | Ohne AR läuft dieselbe Truhe als 3D-Szene. Niemand fällt heraus. |
| „Datenschutz?“ | Keine Drittanbieter, das Kamerabild bleibt auf dem Gerät, Teilnahmen gehen nur an Ihr System, mit Einwilligungsnachweis. |
| „Zu aufwendig.“ | Das Branding dauert Minuten im Baukasten. Es braucht keine App und keinen App-Store. |
| „Passt die Truhe zu uns?“ | Vier Holzarten, fünf Metalle, Ihre Farben und Ihr Logo auf dem Deckel. Als Ausbaustufe auch Ihr eigenes 3D-Objekt. |

**Pakete** (Vorschlag, Preise legen Sie fest):
- **Start:** Branding, Gutschein und Verlosung.
- **Kampagne:** dazu CRM-Anbindung, Tag Manager, Report, eigene Domain und Gerätetest.
- **Individuell:** eigenes 3D-Objekt, Sofortgewinn mit Kontingent, Code von der Verpackung, Mehrsprachigkeit.

## Ehrliche Grenzen und nächste Schritte

- **Geräte:** AR ist auf echten iPhones noch nicht getestet, auf Android nur mit den bekannten Problemen der ARCore-Flächenerkennung. Vor dem ersten Kunden auf mehreren Geräten testen.
- **Sprache:** Bisher nur Deutsch.
- **Auswertung:** Kein Admin-Bereich. Ausgewertet wird im eigenen Tag Manager oder Empfänger.
- **Sofortgewinn mit Quote und Einmal-Codes:** brauchen einen Server.
- **Ziehung:** Wer gewinnt, wird außerhalb des Spiels ermittelt.
