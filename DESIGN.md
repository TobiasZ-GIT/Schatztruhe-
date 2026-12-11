# Designsprache: Risodruck

Immersive Ad Experience (Arbeitstitel) ist ein Baukasten für AR-Werbespiele. Die Schatztruhe ist die erste Vorlage, weitere folgen. Alles sieht aus wie ein Risodruck: zwei, drei Druckfarben auf Recyclingpapier, die sich überlagern, nicht ganz passgenau liegen und sichtbares Korn haben. Dazu kommt eine kräftige Grotesk und hier und da eine handschriftliche Notiz. Das gilt für die Spieloberflächen, die Marken-Seite, den Baukasten und die Dokumente. 3D-Szenen, Effekte und Ton der Vorlagen gehören nicht dazu.

Leitgedanke: **gedruckt, nicht gerendert.** Was nach Software-Vorlage aussieht, fliegt raus. Was nach Werkstatt, Papier und Menschenhand aussieht, bleibt.

## Produkt und Vorlagen

- **Produktflächen** (Marken-Seite, Baukasten, Dokumente) drucken immer mit den Hausfarben: `spot-1` Pink, `spot-2` Blau, `spot-3` Gelb. Das ist die Marke des Produkts.
- **Vorlagen** (die Spieloberflächen, etwa die Schatztruhe) drucken mit den Farben der Kundenmarke. Ohne Kampagne nehmen sie die Hausfarben.
- Jede Vorlage nutzt Bogen, Knopf, Eingabefeld, Gewinnschein, Meldung, Fotostreifen und Kleingedrucktes unverändert. Sie bringt höchstens ein eigenes HUD-Element mit, bei der Schatztruhe die Zeichenleiste.
- Jede Vorlage hat einen eigenen Namen in Plakatschrift („Die Schatztruhe“). Der Produktname erscheint in der Vorlage nur im Kleingedruckten.

## Was rausfliegt

Diese Muster stecken in der Version 8 und machen sie austauschbar:

- **Graphit mit Gold** (`#121418` + `#e8b14c`): die Standardfarbe für „edel“. Wird ersetzt durch `paper` + `spot-1` / `spot-2`.
- **Fraunces + Inter**: die häufigste Schriftpaarung generierter Seiten. Wird ersetzt durch Archivo (schmal und normal) mit Gochi Hand für Notizen und Courier Prime für Codes.
- **Abgerundete, halbtransparente Karten mit weichem Schatten.** Wird ersetzt durch Bögen mit geraden Kanten (`radius-0`), deckend und mit Korn.
- **Der Ticket-Kerben-Effekt** am Gewinn wird zum Gewinnschein mit Perforation und Stempel.
- **SaaS-Details der Marken-Seite**: Hero mit Verlauf, Icon-Kreise auf gleich großen Kacheln, Preisstufe mit hervorgehobener Mitte und „Beliebt“-Etikett. Die Kacheln bleiben, aber als gedruckte Karten in gemischten Breiten (siehe Kachel).
- **Parolen**: „Spielen. Gewinnen. Teilen.“, „Geschafft!“, „Jetzt einlösen“. Werden ersetzt durch kurze, konkrete Sätze (siehe „Text und Ton“).
- **Symbole ohne Wort, Emoji, Glow, Verläufe.**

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

Eine Kampagne liefert eine Hauptfarbe und optional eine Zweitfarbe:

| Kampagne (`brand.*`) | ersetzt | Regel |
| --- | --- | --- |
| `color` (Hauptfarbe) | `spot-1` | `on-spot-1` wird aus Schwarz und Weiß berechnet, je nachdem, was mehr Kontrast gibt |
| `color2` (Zweitfarbe, im Baukasten unter Marke) | `spot-2` | erreicht sie keine 4.5:1 auf `paper`, wird sie nur für Kanten und Stempel benutzt, Links und Notizen fallen dann auf `ink` zurück |
| `paper` (neu, optional) | `paper` | nur helle oder sehr dunkle Töne, dazu das passende Thema |

`spot-3` bleibt bei allen Marken Gelb, außer die Marke liefert ausdrücklich eine dritte Farbe.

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

Nicht jede Marke will Zine. Jede Kampagne wählt eine Stufe, gesetzt als `data-hand` auf `<html>`:

| Stufe | für | was passiert |
| --- | --- | --- |
| 0, ruhig | Premium, Finanzen, Pharma | kein Versatz, kein Korn, Notizen werden Textzeilen, der Hauptknopf bekommt einen Rand in `ink` |
| 1, Druck (Standard) | die meisten Marken | alles wie in diesem Leitfaden |
| 2, Zine | Jugendmarken, Events, Streetwear | Versatz `misreg-stark` (4px), stärkeres Korn |

Die Lunea-Vorlage läuft auf Stufe 0, Sprintwerk auf Stufe 2, Röstwerk und die neutrale Vorlage auf Stufe 1.

## Formen, Kanten, Abstände

- Papier ist geschnitten: Bögen, Scheine, Bilder mit `radius-0`. Bedienelemente mit `radius-s`. Rund sind nur Stempel und Rasterpunkte (`radius-rund`).
- Linien sind `strich` (2px) in `ink`, Perforationen gestrichelt.
- Abstände kommen aus `space-1` bis `space-16`. Bogen-Innenabstand `space-6` am Handy, `space-8` ab 700px. Abschnitte der Marken-Seite `space-12` / `space-16`.
- Fokus: Ring 3px in `focus` mit 2px Abstand, auf jeder Fläche mindestens 5:1.

## Bewegung

- Bewegung zeigt Druck: Ein gedrückter Knopf rutscht um den Versatz in Passer (80ms). Eine Meldung fährt in einem Schritt herein (120ms). Der Haken zeichnet sich (250ms).
- Bögen kommen von unten herein, ohne Federn und ohne Überschwingen (200ms, ease-out).
- Kein Schweben, kein Pulsieren, kein Parallax. Bei `prefers-reduced-motion` gibt es nur Ein- und Ausblenden.

## Zeichen und Bilder

- Die drei Spielzeichen Sonne, Mond und Stern sind gefüllte Flächen, keine Linien-Icons. Sie stehen in `on-spot-3` auf `spot-3`.
- Weitere Zeichen nur, wo ein Wort nicht reicht, und immer mit Wort daneben. Keine Icon-Bibliothek, kein Emoji.
- Screenshots auf der Marken-Seite stehen im Duoton (`spot-2` in den Tiefen, `spot-1` in den Lichtern) oder unbearbeitet mit dünnem Rand. Nie im Handy-Rahmen-Mockup.
- Fiktive Marken in Beispielen tragen einen Stempel „fiktive Marke“.

## Text und Ton

Verspielt und handgemacht, aber markentauglich: freundlich, klar und mit einem leisen Augenzwinkern. Es muss auch unter dem Logo einer Bank funktionieren. Das Spielerische steckt in der Gestaltung, der Text bleibt ruhig.

- Spielerinnen und Spieler werden geduzt. Marken auf der Marken-Seite und im Baukasten werden gesiezt.
- Sätze statt Parolen. Kein Ausrufezeichen, außer einem einzigen Mal, wenn der Deckel aufgeht.
- Keine Lautmalerei („Klack“, „Wow“) und keine Umgangssprache („aufkriegen“). Höchstens ein Wortspiel je Kampagne, und das liefert die Marke.
- Knöpfe: Verb zuerst, höchstens drei Wörter, ohne „Jetzt“.
- Zahlen als Ziffern, Daten ausgeschrieben („30. Juni 2027“).
- Ehrlich über Grenzen: „Ohne AR-Tracking wird der Boden geschätzt.“ statt Versprechen.
- Verboten: Erlebnis, immersiv (außer im Produktnamen), magisch, nahtlos, next level, ganz einfach, revolutionär, „Tauche ein“, Dreiklänge mit Punkt.

| vorher (Version 8) | nachher |
| --- | --- |
| Finde die drei Zeichen, knack das Schloss und öffne die Truhe. Darin wartet dein Gewinn. | An der Truhe sind drei Zeichen versteckt. Finde sie, stell das Schloss ein, dann öffnet sich der Deckel. |
| Geschafft! | Die Truhe ist offen! |
| Die Truhe ist offen. Das hier gehört dir: | Darin lag dein Gewinn: |
| Jetzt einlösen | Code einlösen |
| Zur Website | Zu {brand} |
| Danke fürs Spielen! / Schön, dass du dabei warst. | Danke fürs Mitspielen. / Schön, dass du die Truhe geöffnet hast. |
| Ich habe die Schatztruhe von {brand} geknackt! | Ich habe die Schatztruhe von {brand} geöffnet. |
| Teilen geht in diesem Browser leider nicht. | Teilen geht in diesem Browser nicht. |

Auf der Marken-Seite gilt dasselbe in Sie-Form: Belege statt Behauptungen: eine Zahl nur, wenn sie aus einer echten Kampagne stammt, sonst weglassen. Keine erfundenen Kennzahlen, keine Kundenlogos ohne Kunden.

## Je Fläche

- **Spiel**: Kamerabild randlos, darüber nur Zeichenleiste, Werkzeug-Chips und ein Bogen unten. Start, Gewinn, Formular und Abschluss sind Bögen. Der Hauptknopf ist immer unten, mit dem Daumen erreichbar.
- **Marken-Seite**: ein Kachelraster auf `paper-sunk` (siehe Kachel), sechs Spalten ab 640px, am Handy einspaltig. Jede Reihe mischt Breiten (4 + 2, 3 + 3, 2 + 4). Drei gleich breite Kacheln gibt es nur bei den Paketen, und auch dort ohne hervorgehobene Mitte. Höchstens eine farbige Kachel je Reihe. Das Spiel läuft live in der ersten großen Kachel. Echte Screenshots stehen im Duoton.
- **Baukasten**: Werkbank-Optik. Links Formular-Bögen mit `etikett` und `tr-feld`, rechts das Handy mit der Vorschau. Zahlen im Funnel stehen in `zahl`. Kontrastwarnungen sind Stempel, keine roten Banner.
- **Dokumente** (README, MARKETING.md): kurze Absätze, Tabellen statt Aufzählungen, wo verglichen wird, keine Emoji-Überschriften.

## Nicht machen

- Weiche Schatten, Glas, Blur, Transparenzkarten.
- Verläufe jeder Art. Wo ein Übergang nötig ist, nimm ein Halbtonraster.
- Schwarze harte Schatten mit dicken Rändern und Gelb (Neo-Brutalismus-Vorlage).
- Creme mit Serife und Rostrot, Navy mit Bernstein, Lila-Blau-Verläufe.
- Gesperrte Versalien, Augenbrauen-Zeilen, Deko-Nummern, Akzentstreifen am Kartenrand.
- Alles zentriert. Text steht linksbündig, auch im Gewinnschein und auf der Marken-Seite.
- Mehr als eine Notiz, mehr als ein Stempel, mehr als eine gelbe Fläche je Bildschirm.
- Kacheln mit Icon im Kreis, Kachelreihen in gleicher Breite und Farbe, ausgedachte Kennzahlen in Kacheln.
