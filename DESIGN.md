# Designsprache: Risodruck

Admersive baut AR-Werbespiele für Marken. Das Produkt heißt Immersive Ad Experience, die erste Vorlage ist die Schatztruhe, weitere sind in Arbeit. Alles sieht aus wie ein Risodruck: zwei, drei Druckfarben auf Recyclingpapier, die sich überlagern, nicht ganz passgenau liegen und sichtbares Korn haben. Dazu kommt eine kräftige Grotesk und hier und da eine handschriftliche Notiz. Das gilt für die Spieloberflächen, die Marken-Seite, den Baukasten, die Vertriebsunterlagen und die Dokumente. 3D-Szenen, Effekte und Ton der Vorlagen gehören nicht dazu.

Leitgedanke: **gedruckt, nicht gerendert.** Was nach Software-Vorlage aussieht, fliegt raus. Was nach Werkstatt, Papier und Menschenhand aussieht, bleibt.

## Admersive und Vorlagen

- **Flächen von Admersive** (Marken-Seite, Baukasten, Vertriebsunterlagen, Dokumente) drucken immer mit den Hausfarben: `spot-1` Pink, `spot-2` Blau, `spot-3` Gelb.
- **Vorlagen** (die Spieloberflächen, etwa die Schatztruhe) drucken mit den Farben der Kundenmarke. Ohne Kampagne nehmen sie die Hausfarben.
- Jede Vorlage nutzt Bogen, Knopf, Eingabefeld, Gewinnschein, Meldung und Kleingedrucktes unverändert. Sie bringt höchstens ein eigenes HUD-Element mit, bei der Schatztruhe die Zeichenleiste.
- Jede Vorlage hat einen eigenen Namen in Plakatschrift („Die Schatztruhe“). Admersive und der Produktname erscheinen in der Vorlage nur im Kleingedruckten.

## Grundsätze

1. **Farbe ist Druckfarbe.** Jede Farbe ist eine Fläche aus einer Trommel: `spot-1`, `spot-2`, `spot-3` und Schwarz (`ink`). Kein Farbton entsteht durch Transparenz oder Verlauf. Mischtöne entstehen nur dort, wo sich zwei Farben überdrucken (multiply).
2. **Tiefe ist Versatz, nicht Schatten.** Wo eine Fläche sich abheben muss, liegt dieselbe Form in der zweiten Druckfarbe um `misreg` nach rechts unten verrutscht dahinter. Weiche Schatten gibt es nicht.
3. **Eine laute Sache je Bildschirm.** Eine Plakatzeile, ein Hauptknopf, eine gelbe Fläche, eine Notiz. Der Rest ist ruhiger Schwarzdruck.
4. **Hand sparsam.** Handschrift ist der Kommentar am Rand, nie die Information selbst.
5. **Marken drucken mit ihren Farben.** Das System ist neutral, bis eine Marke ihre Farben in die Trommeln füllt.

## Farbe

- Grund jeder Fläche ist `paper`, vertiefte Felder sind `paper-sunk`. Text steht in `ink`, die zweite Ebene in `ink-soft`.
- `spot-1` (Fluo-Pink) ist **nur Fläche**: Hauptknopf, Geisterbild der Plakatzeile, Raster. Als Text auf `paper` ist es mit 2.6:1 nicht lesbar. Text auf `spot-1` ist `on-spot-1`.
- `spot-2` (Mittelblau) ist die Linienfarbe: Versatz-Kanten, Stempel, Notizen, Unterstreichungen von Links, der Fokusring (`focus`). Als Text ist es auf `paper` und `paper-sunk` in beiden Themen lesbar (mindestens 5.2:1).
- `spot-3` (Gelb) höchstens einmal je Bildschirm: gefundene Zeichen, Preisfeld des Gewinnscheins.
- `signal-fehler` nur für Formularfehler, immer mit dem Wort „Fehler:“ davor.
- **Überdrucken**: Liegen `spot-1` und `spot-2` übereinander, druckt die obere mit `mix-blend-mode: multiply`. Im Nachtdruck (`dark`) wird daraus `screen`, sonst verschwindet die Farbe im dunklen Papier.
- **Nachtdruck** (`dark`) ist der Druck auf schwarzem Papier. Er gilt für Spiele in dunklen Räumen und für Marken mit dunklem Auftritt. Die Druckfarben werden darin heller (`spot-2` von `#3255a4` auf `#7b98e6`). Text auf Pink und Gelb ist dann `on-spot-1` / `on-spot-3`, nie `ink`.

### Marken füllen die Trommeln

| Kampagne (`brand.*`) | ersetzt | Regel |
| --- | --- | --- |
| `color` (Hauptfarbe) | `spot-1` | `on-spot-1` wird aus Schwarz und Weiß berechnet, je nachdem, was mehr Kontrast gibt |
| `color2` (Zweitfarbe) | `spot-2` | erreicht sie keine 4.5:1 auf `paper`, wird sie nur für Kanten und Stempel benutzt, Links und Notizen fallen dann auf `ink` zurück |
| `bg` (Papier, optional) | `paper` | nur helle oder sehr dunkle Töne. Dunkles Papier schaltet auf Nachtdruck. |

## Schrift

- **Archivo** (variabel, Breite 62–125 %, OFL) ist die einzige Grotesk. Plakatzeilen sind schmal (`plakat`, font-stretch 75 %), Titel halbschmal (`titel`, 85 %), Text in normaler Breite (`fliesstext`).
- **Gochi Hand** nur für `notiz` und `notiz-klein`.
- **Courier Prime** nur für `code` (Gutscheincodes) und `zahl` (Zahlen im Baukasten, Daten).
- Fließtext immer 17px am Handy (`fliesstext`), Kleingedrucktes nie unter 14px (`klein`).
- Satzschreibung überall. Keine Versalien mit Sperrung, keine Augenbrauen-Zeilen über Titeln, keine Nummerierung „01 / 02 / 03“ als Deko.
- Marken dürfen die Plakatschrift tauschen (`brand.display`), der Text bleibt Archivo.

## Textur und Druckfehler

- **Papierkorn** liegt auf jedem Bogen (`korn`, Deckkraft 0.14), als Rauschen mit multiply.
- **Halbtonraster** (`raster`, 6px) ersetzt jeden Verlauf: im Preisfeld, als Platzhalter für Bilder, auf Duoton-Screenshots der Marken-Seite.
- **Passer-Versatz** (`misreg`, 2px) an Hauptknöpfen, Zeichenleiste, Meldung und als Geisterbild der Plakatzeile.
- **Passermarke** (Kreis mit Kreuz) oben rechts im Bogen, höchstens eine je Bildschirm.

### Handschrift-Stufe

Nicht jede Marke will Zine. Jede Kampagne wählt eine Stufe (`brand.hand`), gesetzt als `data-hand` auf `<html>`:

| Stufe | für | was passiert |
| --- | --- | --- |
| 0, ruhig (Standard der Vorlage) | Vorlage ohne Marke, Premium, Finanzen, Pharma | kein Versatz, kein Korn, kein Rasterpunkt im Hintergrund, keine Handnotiz, runde Ecken (Flächen 18px, Knöpfe 12px), feine Ränder, Preisfeld in einem hellen Ton der Markenfarbe statt Gelb |
| 1, Druck | Marken, die den Druck-Look wollen | alles wie in diesem Leitfaden |
| 2, Zine | Jugendmarken, Events, Streetwear | Versatz `misreg-stark` (4px), stärkeres Korn |

Die Vorlage ohne Marke und alle Beispielmarken (Röstwerk Kaffee, Sprintwerk, Lunea) laufen auf Stufe 0, jede mit eigenen Farben und Schriften, keine mit Archivo. Der Risodruck ist der Auftritt von Admersive (Marken-Seite, Baukasten, Vertrieb), nicht der Auftritt der Spiele. Stufe 1 und 2 bleiben nur für Marken, die diesen Look ausdrücklich wollen.

## Formen, Kanten, Abstände

- Papier ist geschnitten: Bögen, Scheine, Bilder mit `radius-0`. Bedienelemente mit `radius-s`. Rund sind nur Stempel und Rasterpunkte (`radius-rund`).
- Linien sind `strich` (2px) in `ink`, Perforationen gestrichelt.
- Abstände kommen aus `space-1` bis `space-16`. Bogen-Innenabstand `space-6` am Handy, `space-8` ab 700px. Bänder der Marken-Seite `space-12` / `space-16`.
- Fokus: Ring 3px in `focus` mit 2px Abstand, auf jeder Fläche mindestens 5:1.

## Bewegung

- Bewegung zeigt Druck: Ein gedrückter Knopf rutscht um den Versatz in Passer (80ms). Eine Meldung fährt in einem Schritt herein (120ms). Der Haken zeichnet sich (250ms).
- Bögen kommen von unten herein, ohne Federn und ohne Überschwingen (200ms, ease-out).
- Beim Laden rutscht die pinke Überschrift einmal in ihren Versatz, wie ein Bogen, der in Passer fällt (320ms).
- Bewegung erklärt, sie schmückt nicht. Der Ablauf auf der Marken-Seite schaltet die vier Schritte selbst weiter, aber nur solange er sichtbar ist, mit Knopf zum Anhalten; ein Klick auf einen Schritt hält ihn an. Der Zeitstrahl beim individuellen Spiel zeichnet sich einmal. Kein allgemeines Einblenden beim Scrollen.
- Kein Schweben, kein Pulsieren, kein Parallax. Bei `prefers-reduced-motion` gibt es nur Ein- und Ausblenden, und nichts schaltet selbst weiter.

## Zeichen und Bilder

- Die Schatztruhe hat vier Spielzeichen: Sonne, Mond, Stern und Anker. Je Runde kommen drei davon vor. Sie sind gefüllte Flächen, keine Linien-Icons, und stehen in `on-spot-3` auf `spot-3`.
- *Offen:* Der Anker wird im Spiel noch als Linie gezeichnet und muss als Fläche nachgezogen werden.
- Icons nur, wo sie eine Funktion tragen: Play im Demo-Knopf, Plus/Minus an Aufklappern, Menü-Symbol. Keine Icons in Listen, Chips, Kacheln und Nebenknöpfen, keine Häkchen-Listen, keine Icon-Kreise. Keine Icon-Bibliothek, kein Emoji.
- Screenshots auf der Marken-Seite stehen im Duoton (`spot-2` in den Tiefen, `spot-1` in den Lichtern) oder unbearbeitet mit dünnem Rand. Nie im Handy-Rahmen-Mockup.
- Fiktive Marken in Beispielen tragen einen Stempel „fiktive Marke“.

## Text und Ton

Verspielt und handgemacht, aber markentauglich: freundlich, klar und mit einem leisen Augenzwinkern. Es muss auch unter dem Logo einer Bank funktionieren. Das Spielerische steckt in der Gestaltung, der Text bleibt ruhig.

- Spielende werden geduzt. Marken werden gesiezt. Admersive spricht als „wir“.
- Sätze statt Parolen. Kein Ausrufezeichen, außer einem einzigen Mal, wenn der Deckel aufgeht.
- Überschriften nennen den Abschnitt schlicht („Leistungen“, „Ablauf“, „Pakete“, „Häufige Fragen“), ohne Punkt, Frage- oder Ausrufezeichen. Keine Schlagwort-Sätze aus zwei, drei Wörtern mit Punkt („Selbst spielen.“, „Ihre Kampagne, unser Spiel.“) und keine rhetorischen Fragen als Überschrift: Das liest sich wie KI-Text. Der Claim ist keine Überschrift und behält seinen Punkt.
- Keine Lautmalerei („Klack“, „Wow“, „Klick!“) und keine Umgangssprache („aufkriegen“). Höchstens ein Wortspiel je Kampagne, und das liefert die Marke.
- Knöpfe nennen die Handlung mit Verb, höchstens drei Wörter, ohne „Jetzt“.
- Ein Label je Absicht: Demo öffnen heißt „Demo spielen“, Kontakt heißt „Schreiben Sie uns“, die Anfrage für den Pilot „Pilot anfragen“, der Gutschein-Knopf heißt „Einlösen“.
- Zahlen als Ziffern, Daten ausgeschrieben („30. Juni 2027“).
- Ehrlich über Grenzen: „Ohne AR-Tracking wird der Boden geschätzt.“ statt Versprechen.
- „im Browser, ohne App“ höchstens einmal je Fläche.
- Verboten: Erlebnis, immersiv und eintauchen (außer im Produktnamen und in der Worterklärung von Admersive), magisch, nahtlos, next level, ganz einfach, revolutionär, erprobt, „Niemand fällt heraus“, „Tauche ein“, Dreiklänge mit Punkt („Ihr X. Ihr Y. Ihr Z.“), Parolen („Messbar. Und sauber.“), unbelegte Wirkung („erinnert sich an die Marke“, „im besten Moment“).
- Belege statt Behauptungen: eine Zahl nur, wenn sie aus einer echten Kampagne stammt, sonst weglassen. Keine erfundenen Kennzahlen, keine Kundenlogos ohne Kunden.
- IKEA-Effekt nur so: „Was man selbst geschafft hat, ist einem mehr wert.“ (Norton, Mochon & Ariely, 2012). Keine Aussage über Markenerinnerung.
- Worterklärung: „Ad·mer·sive, aus engl. ad und immersive: Werbung, die man im eigenen Raum spielt.“
- Das Spiel ergänzt die Kampagne einer Marke, es ersetzt nichts. Keine Vergleiche, die andere Werbung schlechtreden („statt einer Anzeige“, „statt Klick“, „statt vorbeizuscrollen“).
- Die Schatztruhe ist eine Vorlage von mehreren. Wo es um das Angebot geht: „eine Vorlage, heute die Schatztruhe“.
- Claim, einziger und überall gleich: „Werbung, die im Raum steht.“

### Namen

| Ebene | Name | Regel |
| --- | --- | --- |
| Firma | Admersive | spricht als „wir“, siezt Marken |
| Produkt | Immersive Ad Experience | Singular, höchstens einmal je Fläche. Im Fließtext „AR-Werbespiel“ |
| Vorlage | Die Schatztruhe | erste und bisher einzige Vorlage |
| Kampagne | Vorlage + Marke | |
| Beispielmarke | Neutral, Röstwerk Kaffee, Sprintwerk, Lunea | fiktiv, nie „Vorlage“ nennen |
| Werkzeuge | Baukasten (intern), Marken-Seite, Vertriebsunterlagen | |

### Glossar

| so | nicht so |
| --- | --- |
| Admersive | Schatztruhe AR als Marke, Immersive Ad Experiences (Plural), Arbeitstitel |
| AR-Werbespiel, Spiel | Erlebnis, Experience (außer im Produktnamen) |
| Marken-Seite | Pitch-Seite, Verkaufsseite, „Für Marken“ als Seitenname |
| Beispielmarke | Vorlage „Neutral“, Lunea-Vorlage, Preset |
| Gutschein | Sofort-Gewinn, Sofort-Gutschein |
| Verlosung (im Spiel) | Gewinnspiel als Knopftext |
| Sofortgewinn mit Kontingent | ohne den Zusatz „Ausbaustufe“ |
| Spiel, Laufzeit, „Wir betreiben das Spiel“ | „Wir hosten die Kampagne“, „Wir bauen Ihre Kampagne“ |
| Basis, Plus, Eigenes Spiel | Start, Kampagne, Individuell als Paketnamen |
| Pilot anfragen | Konzept anfragen, Kontakt aufnehmen |

### Beispiele

| so | nicht so |
| --- | --- |
| An der Truhe sind drei Zeichen versteckt. Finde sie, stell das Schloss ein, dann öffnet sich der Deckel. | Finde die drei Zeichen, knack das Schloss und öffne die Truhe. Darin wartet dein Gewinn. |
| Die Truhe ist offen! | Geschafft! |
| Einlösen | Jetzt einlösen |
| Zu {brand} | Zur Website |
| Ich habe die Schatztruhe von {brand} geöffnet. | Ich habe die Schatztruhe von {brand} geknackt! |

## Je Fläche

- **Spiel**: Kamerabild randlos, darüber nur Zeichenleiste, Werkzeug-Chips und ein Bogen unten. Start, Gewinn, Formular und Abschluss sind Bögen. Der Hauptknopf ist immer unten, mit dem Daumen erreichbar.
- **Website** (Startseite, Für Marken, Impressum, Datenschutz): ein Stylesheet (`assets/site.css`), ein Skript, ein Icon-Sprite. Jede Seite hat dieselbe Kopfleiste: links der Name, rechts der Knopf „Menü“. Das Menü schiebt sich von rechts über die Seite, der Rest wird abgedunkelt, nichts wird verschoben. Darin stehen vier Wörter ohne Icons (Leistungen, Demos, Über uns, Kontakt), unter der aktuellen Seite ihre Abschnitte, unten „Demo spielen“. Keine Seitenleiste mit Push, keine Bottom-Bar. Dazu derselbe Footer mit dem Claim. Die Überschrift eines Bandes heißt wie sein Eintrag in der Navigation. Bänder über die volle Breite, im Wechsel auf `paper`, `paper-sunk` und `ink`, am Ende das gelbe Kontakt-Band. Je Band eine laute Sache. Keine Kicker über den Überschriften, Icons nur mit Funktion, Fakten als Icon-Chips statt Sätzen. Die Startseite beginnt mit dem Namen „Ad·mer·sive“ als Plakatzeile, darunter Herkunft und Claim.
- **Für Marken**: so schlicht wie die Startseite. Reihenfolge: Start mit dem Spiel live im Rahmen, Ablauf in vier Schritten, Vorlage oder eigenes Spiel (zwei Karten), Zusammenarbeit (Sie und Wir, dazu drei Fakten-Chips), Pakete mit Pilot, höchstens acht Fragen. Bei den Paketen keine hervorgehobene Mitte. Was ein Abschnitt schon sagt, steht nicht noch einmal in den Fragen. Details zu Einstellungen, Ausbaustufen und Messpunkten gehören in die Vertriebsunterlagen, nicht auf die Seite.
- **Bedienung der Website**: wenige Wahlmöglichkeiten (vier Wörter in der Navigation, höchstens zwei Knöpfe je Band), große Ziele (mindestens 44px), schnelle Antwort (Übergänge höchstens 0,4s, Bilder lazy, das Spiel im Rahmen lädt erst am Desktop). Was oft benutzt wird, bewegt sich nicht: Sprünge in der Navigation ohne Gleiten. Dasselbe Element klappt auf, statt durch ein anderes ersetzt zu werden (Fragen, Klappen). Bilder werden mit einer Maske aufgedruckt, nicht nur eingeblendet. Beim Zeigen auf eine Demo treten die anderen zurück. Eine Bestätigung ist ein kurzer Puls, ein Symbolwechsel blendet mit Unschärfe über (Adresse kopieren). Screenshots sind echte Aufnahmen des Spiels. In den Ablaufbildern steht die Truhe aus dem Spiel vor einem Stockfoto (Pexels-Lizenz, Bildrahmen unkenntlich gemacht, Quelle im Footer genannt).
- **Baukasten**: internes Werkzeug von Admersive, nicht verlinkt und `noindex`. Werkbank-Optik: links Formular-Bögen mit `etikett` und `tr-feld`, rechts das Handy mit der Vorschau. Zahlen im Funnel stehen in `zahl`. Kontrastwarnungen sind Stempel, keine roten Banner.
- **Dokumente** (README, MARKETING.md und die anderen): kurze Absätze, Tabellen, wo verglichen wird, keine Emoji-Überschriften, keine Füllsätze.

## Nicht machen

- Weiche Schatten, Glas, Blur, Transparenzkarten.
- Verläufe jeder Art, auch im Hero. Wo ein Übergang nötig ist, nimm ein Halbtonraster.
- Schwarze harte Schatten mit dicken Rändern und Gelb (Neo-Brutalismus-Vorlage).
- Creme mit Serife und Rostrot, Navy mit Bernstein, Graphit mit Gold, Lila-Blau-Verläufe.
- Fraunces mit Inter als Hausschrift.
- Abgerundete, halbtransparente Karten, Ticket-Kerben.
- Gesperrte Versalien, Augenbrauen-Zeilen, Deko-Nummern, Akzentstreifen am Kartenrand.
- Alles zentriert. Text steht linksbündig, auch im Gewinnschein und auf der Marken-Seite.
- Mehr als eine Notiz, mehr als ein Stempel, mehr als eine gelbe Fläche je Bildschirm.
- Icons im Kreis, Reihen gleich großer Kacheln, Preisstufe mit „Beliebt“-Etikett, ausgedachte Kennzahlen.
