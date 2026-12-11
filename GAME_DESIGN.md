# Die Schatztruhe – AR Game Design

## Vision in einem Satz
Eine alte Truhe steht plötzlich in deinem Zimmer. Du gehst um sie herum, findest drei Zeichen, knackst das Schloss und stemmst den Deckel hoch. Dauer: 2–4 Minuten.

## Warum AR (und nicht einfach ein 3D-Spiel)?
Die eine Sache, die AR besser kann als ein Bildschirm: **den eigenen Körper als Controller benutzen**. Darum ist die zentrale Mechanik das *Herumgehen*. Die Hinweise sitzen an den Seiten der Truhe und leuchten nur auf, wenn man sie direkt anschaut. Jedes andere Rätsel (Puzzle, Quiz) wäre in AR bloß Deko.

## Kern-Loop (4 Akte)
| Akt | Spieler tut | Gefühl | Feedback |
|---|---|---|---|
| 0. Platzieren | Boden scannen, tippen | „Da ist sie!“ | goldener Ring, Truhe plumpst hin (Thump) |
| 1. Spurensuche | um die Truhe herumgehen | Neugier, Entdecken | Zeichen glimmt beim Hinschauen auf, Glockenspiel, Vibration, Slot im HUD füllt sich |
| 2. Schloss | 3 Würfel antippen, bis sie stimmen | „Aha!“ (Punkte = Position) | Klick-Sound pro Dreh, Truhe „klackt“ beim Öffnen des Schlosses |
| 3. Deckel | Finger auf der Truhe halten | Anstrengung, Spannung | Deckel ruckelt, knarzt, Balken füllt sich. Loslassen = Deckel sackt zurück |
| 4. Belohnung | zuschauen | Triumph | Lichtschein, Münzregen, zufälliger Schatz, Zeit |

### Das Rätsel
- Drei Seiten (links, hinten, rechts) tragen je ein Zeichen (Sonne, Mond, Stern, Anker) plus 1–3 Punkte.
- Am Schloss sitzen drei Drehwürfel, über denen ebenfalls 1, 2 und 3 Punkte eingeprägt sind.
- Die Punkte verbinden Zeichen und Würfel. Diese Erkenntnis ist der einzige „Denk“-Moment, und genau einer reicht.
- Jede Runde wird neu gemischt (Lösung und welche Seite welchen Ring zeigt), damit sich die Runden nicht wiederholen.

### Hinweissystem (gegen Frust)
- Ohne Fortschritt nach ~20 s kommt ein Tipp passend zur Situation („Die Rückseite nicht vergessen“).
- Im Schloss-Akt zuerst ein Hinweis auf die Punkte-Logik, später das konkrete Zeichen für den linken Würfel.
- Beim Deckel, falls nur getippt statt gehalten wird: „Finger liegen lassen.“

## Plattformen & Modi (ehrliche Bestandsaufnahme)
| Modus | Gerät | Was passiert | Qualität |
|---|---|---|---|
| **WebXR AR** | Android + Chrome, über HTTPS | Truhe steht verankert auf dem echten Boden, man läuft herum | echtes AR (6DoF) |
| **Kamera-Modus** | iPhone/Safari, sonst alle Handys | Kamerabild + Gyroskop; die Truhe dreht man mit dem Finger | „AR light“ (3DoF), nicht auf dem Boden verankert |
| **Foto-Modus** | überall, auch in der Claude-Vorschau | eigenes Foto als Hintergrund, Truhe steht darauf | Fake-AR, aber teilbar |
| **Ohne Kamera** | überall | 3D-Szene | Fallback |

iOS Safari unterstützt WebXR-AR nicht. Echtes, verankertes AR auf dem iPhone bräuchte AR Quick Look (USDZ, ohne Spiellogik), eine native App (ARKit) oder eine kommerzielle Web-AR-Engine (8th Wall o. ä.).

## Platzierung: wirklich auf dem Fußboden
- **WebXR (Android):** Ein Treffer der Bodenerkennung zählt nur, wenn alle drei Bedingungen gelten:
  1. Die Fläche ist waagerecht und zeigt nach oben (Neigung unter ca. 23°).
  2. Sie liegt mindestens 80 cm unter dem Handy.
  3. Sie liegt nicht höher als 15 cm über der tiefsten bisher erkannten Fläche.

  Tische, Sofas, Wände und Schrägen werden so abgelehnt: Der Ring wird grau und ein Hinweis sagt, warum. Die Truhe erscheint als Vorschau auf dem Ring und wird per Tippen abgestellt. Danach hängt sie an einem **WebXR-Anker** und bleibt auch beim Herumgehen fest an ihrer Stelle.
- **Verschieben:** Der Button „Verschieben“ funktioniert jederzeit, ohne dass der Spielstand verloren geht.
  - In AR: auf eine neue Bodenstelle zeigen und tippen.
  - In den anderen Modi: die Truhe mit dem Finger über die Bodenebene ziehen, dann „Fertig“.
- **Kamera-Modus (iPhone):** Ohne AR-Tracking gibt es keine Bodenerkennung. Der Boden wird geschätzt (Handy ca. 1,30 m über dem Boden), und die Truhe kann per Finger an die richtige Stelle gezogen werden. Beim Herumgehen bleibt sie aber nicht verankert. Das ist eine technische Grenze von Safari und kein Bug.

## Kritische Selbstprüfung
1. **Arm-Ermüdung:** Das Handy hochzuhalten wird nach ~3 Minuten anstrengend. → Sitzung bewusst kurz gehalten, kein Timer-Druck.
2. **Platzbedarf:** Herumgehen braucht ~1,5 m² frei. Im Sitzen geht es nicht. → In allen Nicht-XR-Modi dreht man die Truhe per Finger, die Mechanik bleibt gleich. *Offen:* In WebXR gibt es noch keinen Dreh-Fallback.
3. **Schwierigkeit:** 4³ = 64 Kombinationen lassen sich durchprobieren. Für Kinder ist das okay, für Erwachsene zu leicht. → Ausbaustufe: vierte Seite (Unterseite oder Deckel), Fehlversuche mit Konsequenz oder Würfel mit 6 Zeichen.
4. **„Leuchtet beim Hinschauen“ ist unsichtbar, bis man es einmal erlebt.** Spieler könnten das schwache Glimmen übersehen. → Zeichen sind immer schwach sichtbar (Neugier) und die Truhe wackelt regelmäßig, um Aufmerksamkeit zu ziehen. *Muss im Playtest bestätigt werden.*
5. **Prozedurale Grafik:** Die Truhe ist aus Grundformen gebaut. Für ein Produkt bräuchte es ein echtes 3D-Modell (glTF) mit PBR-Texturen.
6. **Halte-Mechanik in WebXR:** Bildschirm-Touch in AR liefert `selectstart/selectend`. Das funktioniert in Chrome, ist aber auf echten Geräten noch ungetestet.
7. **Barrierefreiheit:** Zeichen unterscheiden sich in der Form, nicht in der Farbe (farbenblind-sicher). Der Ton ist abschaltbar. Haptik gibt es nur auf Android.

## Was bewusst weggelassen wurde
Punkte/Highscore, Login, mehrere Level und Erzählertexte. Für den ersten Playtest zählt nur: *Macht das Herumgehen und Entdecken Spaß?*

## Playtest-Fragen
- Merkt der Spieler ohne Hinweis, dass er herumgehen bzw. drehen soll? (Zeit bis zum ersten Fund messen)
- Wird die Punkte-Logik ohne Tipp verstanden?
- Fühlt sich der schwere Deckel gut oder nervig an? (Ziel: ~2 s Halten)
