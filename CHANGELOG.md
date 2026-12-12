# Changelog

Versionsgeschichte der Schatztruhe und von Admersive. Der aktuelle Stand steht in README.md, GAME_DESIGN.md, MARKETING.md und DESIGN.md.

## Version 21 (12. Dezember 2026): ein Wort, eine Bedeutung

- **Sprache:** „Code“ stand für zwei Dinge. Jetzt heißt der Weg ins Spiel überall „QR-Code“ (oder Link), der Gewinn überall „Gutscheincode“. Gilt für Spiel, Marken-Seite, Baukasten, Vertrieb, Unterlagen und Beispielmarken.
- **Spiel:** Der Shop-Knopf am Gutschein heißt kurz „Einlösen“. Passt eine Beschriftung nicht neben „Link teilen“, bekommt der Knopf eine eigene Zeile, statt umzubrechen.
- **Tests:** Ein Sprachtest verhindert, dass die alten Formulierungen zurückkommen.

## Version 20 (12. Dezember 2026): nie wieder alte Stände aus dem Cache

- **Ursache:** GitHub Pages lässt Browser jede Datei 10 Minuten behalten. Nach einem Update traf eine Seite aus dem Cache auf frische Kampagnendaten, oder eine neue Seite auf alte Bilder. So blitzte kurz der alte Stand auf.
- **Kennungen:** Jeder Link auf Bilder, Modell, Holz, Schriften und Skripte trägt eine Kennung aus dem Inhalt (`?v=…`, gesetzt von `tools/stempel.mjs`). Eine neue Seite bekommt immer die neuen Dateien.
- **Frischeprüfung:** Das Spiel fragt beim Start `version.json` ohne Cache ab. Ist die Seite älter, lädt sie sich neu, solange noch nichts sichtbar ist. Höchstens einmal, ohne Schleife.
- Die Meldung an den Baukasten, dass die Vorschau bereit ist, kommt jetzt sofort und nicht erst nach dem Laden der Truhe.

## Version 19 (12. Dezember 2026): kein Aufblitzen beim Laden

- **Laden:** Das Spiel bleibt unsichtbar, bis Marke, Schriften und Truhe bereit sind (höchstens 3 Sekunden, ohne Skript nach 10 Sekunden). Vorher war kurz der alte Druck-Look zu sehen.
- **Grundwerte:** Ohne Marke gelten jetzt die Farben und Schriften der neutralen Vorlage statt des Admersive-Looks.
- **Truhe:** Die einfache Ersatz-Truhe erscheint nur noch, wenn das Modell nicht laden kann, nicht mehr nach 2,5 Sekunden Wartezeit.
- Betrifft auch die Live-Demo auf der Marken-Seite und die Vorschau im Baukasten.

## Version 18 (12. Dezember 2026): drehen mit zwei Fingern, weniger Text im Bild

- **Drehen:** Zwei Finger drehen die Truhe auf der Stelle, auch in WebXR. Der Ring zum Verschieben bleibt wie er ist.
- **Start:** Unten stehen nur noch Teilnahmebedingungen, Datenschutz und Impressum. Teilnahmeschluss, Veranstalter und der Lizenzhinweis von 8th Wall kommen mit „Mehr Infos“ oder beim Scrollen ans Ende.
- **Gewinn:** Das Fenster ist kompakter und bleibt unter Logo, Knöpfen und Zeichenleiste. Je zwei Knöpfe nebeneinander, darüber die offene Truhe.
- **Foto entfernt:** Kein „Foto mit Truhe“ mehr, auch nicht in Paketen, Unterlagen und Datenschutz. Geteilt wird der Link.

## Version 17 (12. Dezember 2026): Beispielmarken ohne Admersive-Look

- **Beispiele:** Röstwerk Kaffee und Sprintwerk laufen wie Lunea im ruhigen Druckbild, jede Marke mit eigenen Schriften (Montserrat, Inter, Fraunces) statt Archivo. Röstwerk bekommt einen warmen Cremeton statt des Admersive-Papiers.
- **Bilder:** Kaffeepackung im Scan-Bild in der Gestaltung von Röstwerk, Startbilder und Ablaufbilder neu aufgenommen.
- **Spiel:** Text im Preisfeld folgt der Tintenfarbe, damit er auch auf dunklem Grund lesbar bleibt.
- **Marken-Seite:** Bildunterschriften und Anpassungsliste ohne Druck-Begriffe.

## Version 16 (12. Dezember 2026): die neue Truhe im Spiel

- **Truhe:** das Modell aus Blender ersetzt die Truhe aus Grundformen. Holz unregelmäßiger (dunklere Streifen, Äste), gebacken in eine Textur, Münzberg für schnelles Laden vereinfacht. Logoschild als helle Emaille-Fläche, Holz- und Metallvarianten wie bisher. Fällt das Modell aus, bleibt die alte Truhe.
- **Bilder:** Startbilder, Spielbild im Baukasten und Ablaufbilder neu aufgenommen.

## Version 15 (12. Dezember 2026): schlichtere Vorlage

- **Vorlage ohne Marke:** ruhiges Druckbild als Standard. Neutrale Farben, Inter, runde Ecken, kein Korn, keine Rasterpunkte, keine Handnotiz. Der Druck-Look bleibt als Stufe 1 und 2 für Marken, die ihn wollen.
- **Spiel:** Ton und Beenden als Icon-Knöpfe oben rechts. Der Knopf „Verschieben“ ist weg. Stattdessen liegt in AR und im Kamerabild ein Ring unter der Truhe, an dem man sie über den Boden zieht.
- **Truhe:** neues Modell in Blender (`modelle/`), ab Version 16 im Spiel.

## Version 14 (12. Dezember 2026): was Marken und Agenturen fragen

Nach einer Durchsicht aus Sicht von Marken und Agenturen.

- **Marken-Seite:** Basis ab 500 € netto je Laufzeit, Pilot zum halben Preis mit klaren Bedingungen, Vorlauf etwa drei Wochen, Gerätetest auch in Basis. Neu: „Für Agenturen“ (White Label, Kundenschutz), Ansprechpartner (noch Platzhalter), Fragen zu Ausfällen, Vorlauf, Codes, Verlosung und der Zeit nach der Laufzeit.
- **Spiel:** Links mit `#cfg=` wirken nur noch in Demos. Am Laptop ein QR-Code fürs Handy statt der AR-Engine. Ganz per Tastatur spielbar. Quelle aus dem Link und eine Sitzungs-Kennung an jedem Ereignis und jeder Teilnahme, neues Ereignis `truhe_ar_fail`. White-Label-Option, auch im Baukasten. Klarere Hinweise, wenn AR ausfällt.
- **Vertrieb:** Österreichische Umsatzsteuer (20 %, Reverse Charge), Pilot-Nachlass im Angebot, Zusagen und Bedingungen im Verkaufsleitfaden, keine Links auf interne Unterlagen in One-Pager und Angebot.
- **Recht:** Checkliste zuerst für Österreich, Deutschland als Zusatz. Datenschutzerklärung.
- **Bilder:** Startbild und alle vier Ablaufschritte zeigen echte Räume: die Packung mit dem Code auf einer Küchentheke, die Truhe im Wohnzimmer (Stockfotos von Pexels, Quellen im Footer).

## Version 13 (12. Dezember 2026): klares Angebot

- **Leitfaden:** LEITFADEN.md legt fest, was Admersive anbietet. Ein Produkt mit Laufzeit, das Marken und Agenturen in ihre eigene Kampagne einbauen. Admersive stellt ein, betreibt und berät, plant aber keine Kampagne.
- **Pakete** heißen Basis, Plus und Eigenes Spiel. „Kampagne“ meint nur noch die Werbekampagne der Marke.
- **Marken-Seite:** neuer Abschnitt „Ihre Kampagne, unser Spiel.“ (Sie und Wir), Pilot-Angebot bei den Paketen, „Pilot anfragen“ als Kontakt (Adresse noch Platzhalter), neue Fragen zu Kampagne und Domain.
- **Impressum** nach österreichischem Recht, mit Platzhaltern.
- **Datenschutzerklärung** für Seiten und Demo, mit Platzhaltern. Die Demo verlinkt Datenschutz und Impressum, solange die Einstellung keine eigenen nennt.
- **Vertrieb:** One-Pager, Angebot und Verkaufsleitfaden auf die neuen Pakete und Rollen umgestellt.

## Version 12 (11. Dezember 2026): Ergänzung statt Ersatz

- **Positionierung:** Das Spiel ergänzt die Kampagne der Marke um eine Ebene im Raum, es ersetzt nichts. Keine Vergleiche mehr, die andere Werbung schlechtreden. Neuer Wirkung-Abschnitt mit zwei Ebenen: Kampagne trägt den Code, das Spiel steht im Raum.
- **Vorlagen:** Die Schatztruhe ist eine Vorlage von mehreren. Karte „Eine Vorlage in Ihrem Branding“ mit Liste (Schatztruhe verfügbar, weitere in Arbeit), Paket Start „eine Vorlage, heute die Schatztruhe“.
- **Spielstart:** nur noch zwei Knöpfe, „Mit Kamera spielen“ (wählt die beste Technik) und „Ohne Kamera spielen“. Foto als Hintergrund entfällt.
- **Ablauf-Bilder:** eigene Szenen, die zum Text passen: Packung mit QR-Code im Sucher, die echte Truhe in einem gezeichneten Wohnzimmer, offene Truhe, Gutschein.

## Version 11 (11. Dezember 2026): einfacher erklärt

- **Marken-Seite neu sortiert:** Ablauf, dann zwei Wege. „Individuell“ stand vorher an drei Stellen mit drei Rahmungen; jetzt steht es einmal, gleich aufgebaut wie die Vorlage (Sie liefern, Wir, Paket). Die leere Karte „Die nächste Vorlage“ ist weg.
- **Ablauf als Schritt-Player:** Handy mit echtem Screenshot neben vier Schritten. Schaltet sich weiter, solange er sichtbar ist, mit Knopf zum Anhalten, ohne Autoplay bei reduzierter Bewegung.
- **Zeitstrahl** Briefing, Konzept, Prototyp, Live für das individuelle Spiel, mit einem Beispiel in einem Satz.
- **Screenshots neu aufgenommen** mit den aktuellen Texten. Der Ton-Knopf im Spiel ist im Normalzustand ruhig und wird durchgestrichen, wenn der Ton aus ist.
- **Schluss** ohne Verweis auf einen Kontakt, den es noch nicht gibt.

## Version 10 (11. Dezember 2026): einheitliches Narrativ

- **Narrativ:** Admersive ist die Firma, Immersive Ad Experience das Produkt (Singular, kein Arbeitstitel), die Schatztruhe die erste Vorlage. Ein Claim: „Werbung, die im Raum steht.“ Admersive baut die Kampagnen als Dienstleister, kein Self-Service.
- **Unslop** von Marken-Seite, Vertriebsunterlagen, Spiel, Baukasten und Dokumenten: keine Kicker, keine Versalien mit Sperrung, keine Deko-Nummern, Icons nur mit Funktion, keine unbelegten Wirkungsbehauptungen. Ein Label je Absicht („Demo spielen“, „Konzept anfragen“, „Code einlösen“).
- **Marken-Seite** statt Pitch-Seite. Pakete Start, Kampagne, Individuell einheitlich, Ausbaustufen getrennt.
- **Baukasten** als internes Werkzeug: nicht verlinkt, `noindex`.
- **Spiel:** Im Demo-Modus gehen keine Ereignisse mehr nach außen, nur ein lokaler Zähler. Platzhalter `{brand}`, `{prize}` und `{end}` gelten in allen Texten.
- **Geräte:** AR mit der 8th-Wall-Engine ist auf dem iPhone getestet und funktioniert.
- **Dokumente:** Rollen getrennt (README Einstieg, MARKETING Betrieb und Vertrieb, GAME_DESIGN aktueller Stand, DESIGN Regelwerk). Lizenz-Zielkonflikt und offener Netzwerk-Prüfpunkt der Engine in MARKETING.md. Dieses Changelog neu.
- **Test:** `tests/copy.test.mjs` prüft Benennung, Ton und Slop-Muster.

## Version 9: Risodruck

Alle Oberflächen außer der Truhe selbst bekamen eine eigene Gestaltung nach dem Vorbild des Risodrucks: Papier, zwei Druckfarben mit leichtem Versatz, Korn, eine handschriftliche Notiz je Bildschirm.

- **Spiel:** Bögen statt halbtransparenter Karten, Gewinnschein mit Perforation, Fotostreifen statt Rahmen, ruhigere Texte („Die Truhe ist offen!“ statt „Geschafft!“).
- **Marken:** Zweitfarbe (`brand.color2`) und Druckbild (`brand.hand`, 0 bis 2). Das Spiel berechnet daraus alle Farben, prüft jede Textpaarung auf Kontrast und weicht bei zu schwachen Farben auf Schwarz aus. Der Lichtkegel (`bg2`) entfiel.
- **Marken-Seite:** Kachelraster mit gemischten Breiten (in Version 10 durch Bänder ersetzt).
- **Baukasten:** Hausfarben, Felder für Zweitfarbe und Druckbild, Kontrastprüfung mit Stempeln.
- **Schriften:** Archivo, Gochi Hand für Notizen, Courier Prime für Codes. Alle lokal und frei lizenziert.

### Was mit Version 9 rausflog

Diese Muster steckten in Version 8 und machten sie austauschbar:

| Muster | Ersatz |
| --- | --- |
| Graphit mit Gold (`#121418` + `#e8b14c`) | `paper` mit `spot-1` / `spot-2` |
| Fraunces + Inter | Archivo, dazu Gochi Hand und Courier Prime |
| Abgerundete, halbtransparente Karten mit weichem Schatten | Bögen mit geraden Kanten, deckend, mit Korn |
| Ticket-Kerben am Gewinn | Gewinnschein mit Perforation und Stempel |
| Hero mit Verlauf, Icon-Kreise auf gleich großen Kacheln, Preisstufe mit „Beliebt“-Etikett | gedruckte Karten in gemischten Breiten |
| Parolen („Spielen. Gewinnen. Teilen.“, „Geschafft!“, „Jetzt einlösen“) | kurze, konkrete Sätze |
| Symbole ohne Wort, Emoji, Glow, Verläufe | entfernt |

### Texte vorher und nachher

| Version 8 | Version 9 |
| --- | --- |
| Finde die drei Zeichen, knack das Schloss und öffne die Truhe. Darin wartet dein Gewinn. | An der Truhe sind drei Zeichen versteckt. Finde sie, stell das Schloss ein, dann öffnet sich der Deckel. |
| Geschafft! | Die Truhe ist offen! |
| Die Truhe ist offen. Das hier gehört dir: | Darin lag dein Gewinn: |
| Jetzt einlösen | Code einlösen |
| Zur Website | Zu {brand} |
| Danke fürs Spielen! / Schön, dass du dabei warst. | Danke fürs Mitspielen. / Schön, dass du die Truhe geöffnet hast. |
| Ich habe die Schatztruhe von {brand} geknackt! | Ich habe die Schatztruhe von {brand} geöffnet. |
| Teilen geht in diesem Browser leider nicht. | Teilen geht in diesem Browser nicht. |

## Version 8: Marketing-Produkt

Das Spiel wurde zur White-Label-Vorlage für Marken-Gewinnspiele.

- Kampagnen-Konfiguration, neutrales Platzhalter-Branding, Marken-Truhe (Holz, Metall, Logo-Plakette).
- Nach dem Öffnen: Gutschein, Verlosung mit Einwilligungen, Foto im Markenrahmen, Teilen, Abschluss-Bildschirm.
- Ereignisse für den Funnel.
- Baukasten und Marken-Seite.
- **Beenden:** fragt mitten in der Runde nach, stoppt Kamera, AR-Engine und WebXR-Sitzung zentral, zeigt einen Abschluss-Bildschirm und hält die Render-Schleife an. Fehler aus der Engine führen verzögert zum Startbildschirm statt mitten in ihrem Callback.

## Version 7: 8th-Wall-Engine für alle Handys

- **Warum:** Auf dem Testhandy meldete ARCore auch bei gutem Licht 0 Flächen, selbst das offizielle WebXR-Beispiel zeigte keinen Ring. Auf dem iPhone gibt es im Browser kein ARKit. Die 8th-Wall-Engine (Niantic Spatial) ist seit 2026 kostenlos als Binärdatei verfügbar und bringt eigenes SLAM mit, das nur Kamerabild und Bewegungssensoren nutzt.
- **Platzierung:** Boden ist die Ebene y = 0, das Handy startet 1,35 m darüber. Blickstrahl geschnitten mit der Ebene, gültig 0,5 bis 4 m. Goldener Umriss, Abstellen nach 1,1 s Stillhalten oder Tippen. Ohne normales Tracking wird nicht abgestellt.
- **Rückfälle:** „Mit Kamera“, wenn die Engine nicht lädt. WebXR bleibt als „ARCore (Android)“.
- **Lizenz:** Engine unverändert in `external/xr/` mit Lizenztext, Namensnennung auf dem Startbildschirm und in der README.

## Version 6: Boden selbst einstellen

- **Befund:** Bei gutem Licht meldete ARCore 0 Flächen, auch die offizielle Testseite der WebXR-Arbeitsgruppe zeigte keinen Ring. Die Bewegungserkennung funktionierte.
- **Neu:** Findet ARCore nach 6 s keinen Boden, erscheint „Boden selbst einstellen“. Man stellt einen goldenen Umriss mit „Tiefer“ und „Höher“ (je 5 cm) auf den Boden und tippt. Die Truhe bekommt einen freien WebXR-Anker. Findet ARCore den Boden später, wechselt das Spiel zurück.

## Version 5: Ebenenerkennung

- **Befund aus der Diagnose:** Tracking ok, Anker aktiv, Abweichung 0 mm. Der Boden lag aber nur 0,99 m unter dem Handy, kein Strahl traf auf dem Teppich eine Fläche, der Raum war dunkel.
- **Neu:** Mit `plane-detection` gilt die tiefste große waagerechte Fläche (ab 1 m²) als Boden. Couchtische und Sofas fallen raus. Ohne große Fläche kein automatisches Abstellen.
- Diagnose zeigt Anzahl der Ebenen, Größe der Boden-Ebene und Lichtschätzung.

## Version 4: ruhige Truhe

- Die Truhe bewegt sich nie mehr von selbst. Das Aufmerksamkeits-Wackeln rüttelt nur den Deckel, weil ein hüpfender Körper in AR wie ein Tracking-Fehler aussah.
- Beim Platzieren folgt nur ein goldener Umriss dem Blick.
- Leichtere Schatten in AR für stabile Bildrate.
- Diagnose-Anzeige mit `#diag`.

## Version 3: Platzierung auf dem Fußboden

- **Problem in Version 2:** Als Boden galt der einzelne tiefste Messpunkt. Ein Ausreißer reichte, um den echten Boden abzulehnen. Die Truhe übernahm jede verrauschte Höhe und lief dem Blick nach.
- **Neu (WebXR):** 5 Messstrahlen, Höhen-Histogramm mit 2-cm-Schritten, Boden mindestens 85 cm unter dem Handy, Stabilitätsprüfung (0,35 s, 1,5 cm, 0,6 bis 3,2 m), selbstständiges Abstellen nach 1,1 s, feste Höhe, WebXR-Anker mit Glättung, Ausblenden bei Tracking-Verlust, Doppeltipp als Notausgang.
- **Simulation** (±8 mm Rauschen, 3 % Ausreißer, Tisch im Bild): abgestellt nach 1,1 bis 1,5 s, Höhenfehler 1 mm, Tische abgelehnt.

## Version 2

Erste AR-Platzierung über WebXR mit einem Messstrahl.
