# Immersive Ad Experience: Marketing und Betrieb

Admersive baut AR-Werbespiele für Marken. Die Kundschaft stellt ein Spiel mit dem Logo der Marke im eigenen Raum auf, löst es und bekommt einen Gutschein. Jeder Schritt wird gemessen.

Dieses Dokument ist intern. Es beschreibt Positionierung, Pakete, Einrichtung, Datenformat, Ereignisse, Recht, Lizenz, Vertrieb und Grenzen. Die erste und bisher einzige Vorlage ist die Schatztruhe.

## Positionierung

**Claim** (einziger, überall gleich): Werbung, die im Raum steht.

**Rolle in der Kampagne:** Das Spiel ergänzt die Kampagne der Marke, es ersetzt keinen Kanal. Plakat, Packung, Spot oder Post tragen den Code, das Spiel ist die Ebene dahinter. Andere Werbeformen reden wir nicht schlecht.

**Vorlagen:** Die Schatztruhe ist die erste Vorlage, weitere sind in Arbeit. Auf Flächen für Marken heißt es deshalb „eine Vorlage, heute die Schatztruhe“, nicht „die Schatztruhe“ als einziges Angebot.

**Geschäftsmodell:** Admersive verkauft ein Produkt mit Laufzeit. Marken und Agenturen buchen ein AR-Werbespiel, aus einer Vorlage oder als eigenes Spiel, und setzen es in ihrer eigenen Kampagne ein. Admersive stellt das Spiel ein, betreibt es während der Laufzeit und berät beim Einsatz, plant und führt aber keine Kampagne. Die Marke liefert Logo, Farben, Texte und Gewinn. Es gibt keinen Self-Service: Der Baukasten ist unser internes Werkzeug. Verbindlich: LEITFADEN.md.

**Zielkunden:**
- Marketing-Teams von Konsumgütermarken, etwa Lebensmittel, Getränke, Kosmetik und Sport.
- Handel.
- Event- und Messeveranstalter.
- Agenturen, die Aktivierungs-Kampagnen verkaufen.

**Was die Marke bekommt:**

| Punkt | Was das Spiel tut |
|---|---|
| Spielzeit am Logo | Die Spielenden lösen drei Rätselschritte an einer Truhe mit dem Logo der Marke. |
| Gutschein als Belohnung | Der Gutschein liegt in der Truhe, die man selbst geöffnet hat, mit dem Knopf „Code einlösen“ zum Shop. Hintergrund ist der IKEA-Effekt: Was man selbst geschafft hat, ist einem mehr wert (Norton, Mochon & Ariely, 2012). Eine Aussage über Markenerinnerung folgt daraus nicht. |
| Teilnahmen mit Einwilligung | Teilnahmen gehen direkt an das System der Marke. Der Wortlaut der Einwilligung wird mitgeschickt. |
| Foto zum Teilen | Foto im Markenrahmen mit Hashtag, mit einem Tipp geteilt. |
| Messung | Jeder Schritt wird als Ereignis gemeldet. Das Spiel selbst setzt keine Cookies. Ein angebundener Tag Manager kann welche setzen, das liegt dann bei der Marke. |
| Geräte | AR läuft im Browser auf iPhone (Safari) und Android (Chrome). Wo AR nicht geht oder die Kamera abgelehnt wird, spielt man dasselbe Spiel ohne Kamera in 3D. |

**Keine Erfolgszahlen:** Es gibt noch keine Zahlen aus echten Kampagnen. Keine Benchmark-Zahlen versprechen. Stattdessen den eingebauten Funnel anbieten, damit die Marke ihre eigenen Zahlen bekommt.

## Pakete

| Paket | Inhalt | Preis |
|---|---|---|
| **Basis** | Eine Vorlage in Ihrem Branding, heute die Schatztruhe. Gutschein und Verlosung, Foto zum Teilen, Link und QR-Code. Betrieb während der Laufzeit, Beratung und Auswertung. | auf Anfrage |
| **Plus** | Alles aus Basis, dazu Anbindung an Ihr CRM oder einen Formular-Dienst, Tag Manager und Funnel-Report, eigene Domain, Gerätetest. | auf Anfrage |
| **Eigenes Spiel** | Ein Spiel nur für die Marke, mit eigenem Objekt und eigener Mechanik. Konzept, Prototyp und Entwicklung als Projekt, danach Laufzeit mit Basis oder Plus. | nach Briefing |

Betrieb: Wir betreiben das Spiel während der Laufzeit, mit Plus unter der Domain der Marke. Auf Wunsch bekommt die Marke die Dateien für den eigenen Server.

Pilot: Die ersten Partner buchen günstiger. Im Gegenzug werten wir die Zahlen gemeinsam aus und nennen sie als Referenz.

**Ausbaustufen** sind in keinem Paket enthalten und nur nach Absprache möglich:
- Sofortgewinn mit Kontingent
- Code von der Verpackung
- eigenes 3D-Objekt in der Vorlage
- Mehrsprachigkeit

## Dateien

| Datei | Wofür |
|---|---|
| `index.html` | Das Spiel. Ohne Einstellungen erscheint ein neutrales Platzhalter-Branding. |
| `studio.html` | Baukasten, intern. Vorlage wählen, einstellen, live im Handy prüfen, Link, QR-Code oder JSON erzeugen, Demo-Funnel ansehen. Nicht verlinkt, `noindex`. |
| `marken.html` | Marken-Seite von Admersive: Ablauf, zwei Wege (Vorlage oder eigenes Spiel), Zusammenarbeit, spielbare Demo, Pakete, Pilot. Die Knöpfe „Pilot anfragen“ erscheinen, sobald `CONTACT` im Skript gesetzt ist. |
| `campaigns/*.json` | Eine Datei je Kampagne. Aufruf mit `index.html?c=ID`. Dazu die Beispielmarken Neutral, Röstwerk Kaffee, Sprintwerk und Lunea (alle fiktiv). |
| `vertrieb/` | Vertriebsunterlagen, siehe „Vertrieb“. |
| `assets/` | Schriften (lokal), Screenshots und das Vorschaubild für Social Media. |
| `external/` | three.js, AR-Engine und QR-Code-Bibliothek, jeweils mit Lizenztext. |

## Eine Kampagne einrichten (interner Ablauf)

1. **Briefing:** Die Marke liefert Logo (Datei oder https-Adresse), Farben, Texte, Gewinn und Gutschein-Code, dazu Veranstalter, Teilnahmeschluss und die Links zu Teilnahmebedingungen, Datenschutz und Impressum.
2. **Einstellen:** `studio.html` öffnen und die Vorlage wählen (`studio.html?vorlage=schatztruhe` springt direkt hinein). Unter „Beispiel“ eine Beispielmarke laden oder neutral beginnen.
   - Marke, Truhe, Texte, Gutschein, Verlosung, Rechtliches und Teilen ausfüllen.
   - Der Baukasten prüft die Farben mit denselben Regeln wie das Spiel und stempelt jede Prüfung: „passt“, „ersetzt“ (das Spiel weicht auf Schwarz aus), „nur Fläche“ (Zweitfarbe zu hell für Text) oder „zu wenig“. Fehlen Pflichtangaben, steht dort „fehlt“.
3. **Abstimmen:** „Weitergeben“ erzeugt einen Link mit allen Einstellungen und einen QR-Code. Damit testet das Team der Marke die Kampagne auf dem eigenen Handy in AR. Ein hochgeladenes Logo passt nicht in den Link. Dafür eine Logo-Adresse eintragen oder die JSON-Datei nutzen.
4. **Live schalten:**
   - „JSON speichern“, die Datei als `campaigns/ID.json` ablegen und den Demo-Modus ausschalten (`"demo": false`).
   - Den Empfänger für Teilnahmen eintragen.
   - Aufruf: `index.html?c=ID&utm_source=packung`. Die Quelle taucht in den Ereignissen auf, so lassen sich Packung, Plakat und Newsletter vergleichen.
5. **Hosting:** Alles sind statische Dateien. Wir betreiben sie. Im Paket Plus laufen sie unter der Domain der Marke, etwa `aktion.marke.de`. HTTPS ist Pflicht für Kamera und AR.

## Einstellungen (Auszug)

| Bereich | Schlüssel | Bedeutung |
|---|---|---|
| `brand` | `name`, `logo`, `url`, `color`, `color2`, `bg`, `ink`, `font`, `display`, `hand`, `placeholder` | Markenname, Logo (https-Adresse oder Datei), Website. `color` ist die Hauptfarbe (Knöpfe, Flächen), `color2` die Zweitfarbe (Versatz, Links, Markierungen), `bg` das Papier, `ink` die Schrift. Dunkles Papier schaltet auf Nachtdruck. `font`/`display`: Archivo, Inter, Fraunces, Montserrat, Nunito, Pirata One (nur Überschriften). `hand`: Druckbild 0 ruhig, 1 Druck, 2 Zine. `placeholder: true` zeigt „Ihr Logo“. |
| `chest` | `wood` (eiche, nacht, hell, weiss), `metal` (gold, silber, kupfer, schwarz, marke), `emblem` | Holz und Beschläge der Truhe, Logo-Plakette auf dem Deckel |
| `copy` | `title`, `intro`, `winTitle`, `winText`, `outroTitle`, `outroText`, `ctaText` | Texte von Start, Gewinn und Abschluss |
| `reward` | `enabled`, `title`, `text`, `code`, `ctaText`, `ctaUrl` | Gutschein in der Truhe. Der Knopf heißt standardmäßig „Code einlösen“. |
| `draw` | `enabled`, `prize`, `text`, `end` (JJJJ-MM-TT), `minAge`, `newsletter`, `newsletterText`, `endpoint` | Verlosung mit Formular. Nach dem Teilnahmeschluss schließt das Formular von selbst. |
| `legal` | `organizer`, `terms`, `privacy`, `imprint` | Veranstalter und Links zu den Rechtstexten |
| `share` | `text`, `hashtag`, `url` | Teilen-Text, Hashtag im Foto, geteilter Link |
| `ar` | `engine` (8thwall, webxr, none) | AR-Technik, siehe „Lizenz“ |
| `analytics` | `dataLayer`, `endpoint` | Ereignisse an den Google Tag Manager und/oder per `sendBeacon` an einen eigenen Empfänger |
| (oberste Ebene) | `id`, `demo` | Kampagnen-ID. Im Demo-Modus sendet das Spiel keine Ereignisse nach außen und zählt nur im eigenen Browser. |

**Platzhalter** `{brand}`, `{prize}` und `{end}` gelten in allen Texten: Markenname, Preis der Verlosung und Teilnahmeschluss als ausgeschriebenes Datum.

Konfigurationen aus Links werden geprüft:
- Nur bekannte Schlüssel mit dem richtigen Typ werden übernommen.
- Links erlauben nur `https`, `http` und `mailto` (oder relative Pfade).
- Empfänger für Teilnahmen und Analytics müssen `https` sein.
- Texte werden nie als HTML eingefügt.

## Teilnahmen empfangen

Das Formular sendet je Teilnahme ein `POST` mit `Content-Type: text/plain`. Der Inhalt ist JSON, so entsteht keine CORS-Vorabanfrage:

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

Der Empfänger muss mit `Access-Control-Allow-Origin` antworten, sonst meldet das Formular einen Fehler, obwohl die Daten angekommen sind. Geeignet sind ein eigener kleiner Server, ein Formular-Dienst mit CORS, ein Google Apps Script oder der Webhook eines CRM.

Wer gewinnt, wird außerhalb des Spiels aus den gesammelten Teilnahmen gezogen.

## Ereignisse

Jedes Ereignis trägt `campaign`. Im Demo-Modus geht nichts nach außen, es zählt nur ein lokaler Zähler im Browser.

| Ereignis | Wann |
|---|---|
| `truhe_view` | Seite geöffnet (mit `source` aus `utm_source`) |
| `truhe_start` | Spiel gestartet (`mode`: 8w, xr, cam, 3d) |
| `truhe_placed` | Truhe steht auf dem Boden |
| `truhe_rune`, `truhe_unlocked` | Zeichen gefunden, Schloss offen |
| `truhe_opened` | Truhe offen (`seconds` Spielzeit) |
| `truhe_reward_view`, `truhe_code_copy`, `truhe_cta` | Gutschein gesehen, Code kopiert, Shop-Knopf (`where`: reward, thanks, outro) |
| `truhe_form_open`, `truhe_lead` | Formular geöffnet, Teilnahme abgeschickt (`newsletter` ja/nein) |
| `truhe_photo`, `truhe_photo_save` | Foto erstellt, Foto gespeichert |
| `truhe_share` | geteilt (`kind`: photo, link, copy, download) |
| `truhe_quit`, `truhe_outro` | Beendet (mit Phase), Abschluss-Bildschirm |
| `truhe_replay`, `truhe_restart` | Neue Runde nach dem Öffnen, Neustart vom Abschluss-Bildschirm |

## Recht und Datenschutz (Deutschland, keine Rechtsberatung)

- [ ] **Teilnahmebedingungen.** Sie enthalten Veranstalter und Zeitraum, wer teilnehmen darf (Alter, Wohnsitz, Ausschluss von Mitarbeitenden), die Preise, wie gewonnen und benachrichtigt wird, Barauszahlung und Rechtsweg.
- [ ] **Datenschutzhinweise nach Art. 13 DSGVO:** Zweck und Rechtsgrundlage, Empfänger, Speicherdauer, Rechte der Betroffenen.
- [ ] **Impressum** nach § 5 DDG.
- [ ] **Kopplungsverbot:** Der Newsletter ist getrennt, freiwillig und nie vorangekreuzt. Das Spiel macht das schon so.
- [ ] **Double-Opt-in** für den Newsletter im E-Mail-System der Marke. Die Checkbox allein reicht nicht.
- [ ] **Mindestalter und Teilnahmeschluss** gesetzt. Bei Gewinnspielen ohne Kaufzwang steht „Teilnahme kostenlos“ im Spiel.
- [ ] **Speichern im Browser** (§ 25 TDDDG): Der Demo-Zähler nutzt `localStorage` nur im Demo-Modus. Live-Kampagnen speichern nichts im Browser. Das Spiel setzt keine Cookies. Ein angebundener Tag Manager kann Cookies setzen und braucht dann die Einwilligungslösung der Marke.
- [ ] **Gutschein-Codes** stehen in der Konfiguration und sind damit öffentlich lesbar. Das ist in Ordnung für allgemeine Codes (gleicher Code für alle). Einmal-Codes brauchen einen Server (Ausbaustufe).
- [ ] **Laden ohne Drittanbieter (offener Prüfpunkt):** Schriften, three.js und AR-Engine liegen auf dem eigenen Server. Die Engine-Dateien in `external/xr/` enthalten aber Adressen von `cdn.8thwall.com` und `nianticspatial.com`. Ob sie zur Laufzeit aufgerufen werden, ist ungeprüft. Vor dem ersten Auftrag im Netzwerk-Tab der Browser-Entwicklertools eine AR-Runde mitschneiden. Erst danach gilt auch die Aussage, dass das Kamerabild das Gerät nicht verlässt.

## Lizenz: vor dem ersten bezahlten Auftrag klären

Die AR-Engine (8th Wall, Niantic Spatial) ist kostenlos, ihr Lizenzvertrag (`external/xr/LICENSE`) schränkt aber kommerzielle Nutzung ein:

| Stelle | Inhalt |
|---|---|
| Abschnitt 1.1 | Die Lizenz ist widerruflich (*revocable*). |
| Abschnitt 1.2 | Kein Einsatz in einem Produkt oder Dienst, der (1) gegen Entgelt angeboten wird und (2) dessen Wert ganz oder im Wesentlichen aus der Funktion der Software stammt. |
| Abschnitt 1.2 (iv) | Die Software darf nicht genutzt werden, um ein „im Wesentlichen ähnliches“ (*substantially similar*) oder konkurrierendes Produkt anzubieten. |
| Abschnitt 7.2 | Beide Seiten können mit 5 Tagen Frist kündigen, Niantic Spatial bei einem Verstoß gegen 1.2 sofort. Danach muss die Engine entfernt werden. |

Ein AR-Werbespiel, das an Marken verkauft wird, kann darunter fallen.

**Der Zielkonflikt:** Der Ausweg ohne Engine (`webxr` oder `none`) bedeutet **kein AR auf iPhones**. Mit `webxr` gibt es AR nur auf Android, mit `none` nur Kamera, 3D und Foto. Genau das iPhone-AR ist aber mit der 8th-Wall-Engine getestet und Teil des Angebots. Das muss vor dem ersten bezahlten Auftrag geklärt sein.

**Empfehlung, bevor Geld fließt:**
1. Schriftliche Freigabe von Niantic Spatial einholen oder anwaltlich prüfen lassen.
2. Bis dahin bezahlte Kampagnen mit `"ar": {"engine": "webxr"}` fahren (WebXR auf Android, sonst 3D) oder mit `"none"` (Kamera, 3D und Foto, ganz ohne die Engine). Der Baukasten bietet beides unter „Technik“ an. Den Kunden dann sagen, dass iPhones kein AR bekommen.
3. Alternativ eine kommerziell lizenzierte Web-AR-Engine einbinden. Das ist kostenpflichtig.

Die Namensnennung, die die Lizenz verlangt, steht im Spiel, auf der Marken-Seite und in der README.

## Vertrieb

**Unterlagen** liegen in `vertrieb/`, alle im Druckbild von Admersive und druckbar auf A4:

| Datei | Wofür |
|---|---|
| `onepager.html` | Ein Blatt zum Mitgeben, mit QR-Code zur Demo und ausfüllbarem Kontakt. |
| `leitfaden.html` | Intern: Vorbereitung, Gesprächsablauf, Einwände, was man nicht verspricht. |
| `angebot.html` | Angebotsvorlage mit Paketwahl, eigenen Preisen, Zusatzpositionen und automatischer Summe. |

Eingetragene Werte bleiben im eigenen Browser gespeichert. Ein Pitch-Deck gibt es zusätzlich als Präsentation außerhalb des Repos.

**Vorführung mit der Marke des Gegenübers:** Vor dem Termin intern im Baukasten Logo und Farben der Marke eintragen. Im Termin den QR-Code zeigen, und die Marke stellt ihre eigene Truhe auf den Boden des Besprechungsraums. Den Baukasten selbst nicht vorführen und nicht weitergeben.

**Einwände und Antworten:**

| Einwand | Antwort |
|---|---|
| „AR ist doch Spielerei.“ | Jeder Schritt wird gemessen, vom Aufruf bis zur Teilnahme. Sie sehen, wie weit Ihre Kundschaft kommt. |
| „Unsere Kundschaft hat ältere Handys.“ | Ohne AR läuft dasselbe Spiel als 3D-Szene. Gutschein und Verlosung sind in jedem Modus gleich. |
| „Datenschutz?“ | Das Spiel setzt keine Cookies. Teilnahmen gehen nur an Ihr System, mit Einwilligungsnachweis. (Aussagen zum Kamerabild erst nach dem Prüfpunkt unter „Recht und Datenschutz“.) |
| „Zu aufwendig.“ | Wir stellen das Spiel ein und betreiben es, Sie liefern Logo, Farben, Texte und Gewinn. Es braucht keine App und keinen App-Store. |
| „Passt die Truhe zu uns?“ | Vier Holzarten, fünf Metalle, Ihre Farben und Ihr Logo auf dem Deckel. Ein eigenes 3D-Objekt ist eine Ausbaustufe. |

## Ehrliche Grenzen und nächste Schritte

| Thema | Stand |
|---|---|
| Geräte | AR mit der 8th-Wall-Engine ist auf dem iPhone (Safari) getestet und funktioniert, Android (Chrome) läuft ebenfalls. Vor jeder Kampagne auf den Zielgeräten dieser Kampagne testen. Die WebXR-Flächenerkennung (ARCore) hat auf manchen Android-Geräten bekannte Probleme. |
| Lizenz | Kommerzielle Nutzung der Engine ungeklärt, siehe „Lizenz“. |
| Netzwerk | Laufzeit-Aufrufe der Engine an Niantic-Server ungeprüft, siehe „Recht und Datenschutz“. |
| Sprache | Bisher nur Deutsch. |
| Auswertung | Kein Admin-Bereich. Ausgewertet wird im Tag Manager oder beim eigenen Empfänger. |
| Sofortgewinn mit Kontingent, Einmal-Codes | brauchen einen Server (Ausbaustufe). |
| Ziehung | Wer gewinnt, wird außerhalb des Spiels ermittelt. |
