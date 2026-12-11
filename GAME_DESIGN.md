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
| **8th-Wall-AR (Standard, ab Version 7)** | iPhone (Safari) und Android (Chrome), über HTTPS | eigene SLAM-Engine im Browser, braucht weder ARKit noch ARCore; Truhe steht auf dem Boden, man läuft herum | echtes AR (6DoF) |
| **WebXR AR („ARCore (Android)“)** | Android + Chrome, über HTTPS | Truhe steht verankert auf dem echten Boden, man läuft herum | echtes AR (6DoF), hängt aber an ARCores Flächenerkennung |
| **Kamera-Modus** | nur als Rückfall, wenn die Engine nicht lädt | Kamerabild + Gyroskop; die Truhe dreht man mit dem Finger | „AR light“ (3DoF), nicht auf dem Boden verankert |
| **Foto-Modus** | überall, auch in der Claude-Vorschau | eigenes Foto als Hintergrund, Truhe steht darauf | Fake-AR, aber teilbar |
| **Ohne Kamera** | überall | 3D-Szene | Fallback |

iOS Safari unterstützt WebXR-AR nicht. Seit Version 7 läuft deshalb auf allen Handys die kostenlose 8th-Wall-Engine (siehe unten).

## Platzierung: wirklich auf dem Fußboden (Version 3)
**Was in Version 2 schieflief:** Als Boden galt der *einzelne tiefste* je gemessene Punkt. Ein einziger Ausreißer reichte, und danach wurde der echte Boden als „zu hoch“ abgelehnt. Außerdem übernahm die Truhe die Höhe jedes einzelnen verrauschten Messpunkts (sie schwebte oder versank) und lief dem Blick nach, bis man tippte.

**Das neue System (WebXR, Android):**
1. **5 Messstrahlen statt 1:** Mitte plus Kreuz. Der Boden wird dadurch fünfmal schneller vermessen.
2. **Robustes Bodenmodell:** Alle waagerechten Treffer kommen in ein Höhen-Histogramm mit 2-cm-Schritten, das langsam vergisst.
   - Als Boden gilt der *tiefste Höhenbereich mit genug Messungen*, der mindestens 85 cm unter dem Handy liegt.
   - Einzelne Ausreißer haben zu wenig Messungen und fallen raus. Ein Tisch verliert, weil der Boden tiefer liegt.
   - Als Handyhöhe zählt das Maximum der letzten Sekunden. Kurzes Hinknien wirft den Boden nicht weg.
3. **Stabilitätsprüfung:** Abgestellt wird erst, wenn die Bodenhöhe 0,35 s lang auf 1,5 cm genau ruhig ist und die Stelle 0,6–3,2 m entfernt liegt.
4. **Selbstständiges Abstellen:** Hält man das Handy 1,1 s ruhig, stellt sich die Truhe selbst ab (Fortschrittsbalken). Mit Tippen geht es sofort.
5. **Feste Höhe:** Die Truhe steht auf der geglätteten Bodenhöhe, nicht auf dem verrauschten Einzelpunkt.
6. **Anker mit Glättung:** Nach dem Abstellen folgt die Truhe einem WebXR-Anker auf der erkannten Bodenfläche.
   - Verfeinert ARCore den Boden, folgt sie weich.
   - Zittern unter 4 mm wird ignoriert.
   - Sprünge über 25 cm (Neu-Lokalisierung) werden sofort übernommen.
   - Ohne Anker-Unterstützung korrigiert das Bodenmodell die Höhe.
7. **Tracking-Verlust** (`emulatedPosition`): Die Truhe wird ausgeblendet, statt sichtbar wegzurutschen, und ein Hinweis erklärt das.
8. **Notausgang:** Ein doppeltes Tippen stellt die Truhe trotzdem auf eine abgelehnte waagerechte Fläche, z. B. beim Spielen im Knien.

**Geprüft in einer Simulation** mit verrauschten Messungen (±8 mm), 3 % Ausreißern, Tisch im Bild, Anker-Zittern, Boden-Verfeinerung, Neu-Lokalisierung und Tracking-Verlust:
- Abgestellt nach 1,1–1,5 s, Höhenfehler 1 mm.
- Bei 3 mm Anker-Zittern bewegt sich die Truhe nur 1,5 mm.
- Tische werden abgelehnt.

Auf echten Geräten ist das noch ungetestet.

**Grenzen, die kein Code löst:** ARCore braucht Licht und Struktur. Auf einfarbigen Fliesen, glänzendem Boden oder im Dunkeln dauert die Erkennung länger.

**Version 4:**
- Die Truhe bewegt sich nie mehr von selbst. Das Aufmerksamkeits-Wackeln rüttelt jetzt nur den Deckel, denn ein hüpfender Körper sah in AR aus wie ein Tracking-Fehler.
- Beim Platzieren folgt nur ein goldener Umriss dem Blick. Die Truhe erscheint erst beim Abstellen.
- Leichtere Schatten in AR, damit die Bildrate stabil bleibt.
- Diagnose-Anzeige mit `#diag`: Bildrate, Tracking-Status, Bodenmessung, Anker-Status und Abweichung.

**Version 5 (nach erstem Diagnose-Screenshot):**
- **Befund:** Das Tracking war „ok“, der Anker aktiv und die Abweichung zwischen Truhe und Anker 0 mm. Der Code hielt die Truhe also exakt fest. Aber:
  - Der „Boden“ lag nur 0,99 m unter dem Handy.
  - Kein Strahl traf auf dem Teppich eine Fläche.
  - Der Raum war dunkel.
- **Neu:** Bietet das Handy die ARCore-Ebenenerkennung (`plane-detection`) an, gilt als Boden die tiefste *große* waagerechte Fläche (≥ 1 m²). Couchtische und Sofas bleiben darunter. Solange keine große Fläche erkannt ist, wird nicht automatisch abgestellt (Tippen geht weiterhin).
- **Diagnose zeigt zusätzlich:** Anzahl der Ebenen, Größe der Boden-Ebene und die Lichtschätzung (`light-estimation`).

**Version 6 (nach zweitem Screenshot und Gegenprobe):**
- **Befund:** Bei gutem Licht meldete ARCore **0 Flächen**. Auch die offizielle Testseite der WebXR-Arbeitsgruppe zeigte auf demselben Handy keinen Ring. Die Flächenerkennung von ARCore fällt auf diesem Gerät also aus. Die Bewegungserkennung („Tracking ok“) funktioniert dagegen.
- **Neu:** Findet ARCore nach 6 s keinen Boden, erscheint „Boden selbst einstellen“.
  - Der Spieler stellt einen goldenen Umriss mit „Tiefer“ und „Höher“ (je 5 cm) auf den Boden. Prüfen lässt sich das mit einem Schritt zur Seite: Der Umriss darf nicht über den Boden rutschen.
  - Antippen stellt die Truhe ab, mit einem freien WebXR-Anker.
  - Findet ARCore den Boden später doch noch, wechselt das Spiel automatisch zurück.
- Damit funktioniert das Spiel auf jedem Android-Handy mit WebXR, solange wenigstens die Bewegungserkennung arbeitet.

**Verschieben:** Funktioniert jederzeit über den Button, ohne dass der Spielstand verloren geht. In AR wird das gleiche System wie beim ersten Abstellen genutzt.

**Kamera-Modus (iPhone):** Ohne AR-Tracking gibt es keine Bodenerkennung. Der Boden wird geschätzt (Handy ca. 1,30 m hoch) und die Truhe lässt sich per Finger verschieben. Beim Herumgehen bleibt sie aber nicht verankert. Das ist eine technische Grenze von Safari.

## Version 7: 8th-Wall-Engine für alle Handys
**Warum:** Auf dem Testhandy meldete ARCore auch bei gutem Licht 0 Flächen und 0 Treffer; selbst das offizielle WebXR-Beispiel zeigte keinen Ring. Auf dem iPhone gibt es im Browser gar kein ARKit. Eine eigene Tracking-Engine zu schreiben wäre Jahre an Arbeit. Die 8th-Wall-Engine (Niantic Spatial) ist seit 2026 kostenlos als Binärdatei verfügbar und bringt ihr eigenes SLAM mit, das nur Kamerabild und Bewegungssensoren nutzt.

**Wie die Truhe ihren Platz findet:**
- In der Welt der Engine ist der Boden per Definition die Ebene y = 0. Das Handy startet 1,35 m darüber.
- Es gibt keine Flächensuche. Der Blickstrahl des Handys wird mit dieser Ebene geschnitten. Gültig ist ein Punkt 0,5 bis 4 m vor dem Spieler.
- Ein goldener Umriss zeigt die Stelle. Nach 1,1 s Stillhalten (oder Antippen) steht die Truhe dort fest.
- Solange das Tracking nicht „normal“ meldet, wird nichts abgestellt. Stattdessen sagt das Spiel, was fehlt: Start, zu schnelle Bewegung oder zu wenig Struktur im Bild.

**Ehrliche Grenzen:**
- Die Größe stimmt nur, wenn man beim Start ungefähr auf Brusthöhe hält. Sitzt man, wirkt die Truhe größer.
- Die Engine wiegt beim ersten Laden ca. 6 MB.
- Auf echten Geräten ist das noch nicht von mir getestet, nur im Browser mit simulierter Kamera.

**Rückfälle:** Lädt die Engine nicht oder wird das Gerät nicht unterstützt, erscheint „Mit Kamera“. WebXR bleibt als Knopf „ARCore (Android)“ erhalten.

**Lizenz:** XR Engine License Agreement von Niantic Spatial.
- Kostenlos nutzbar und weitergebbar, aber nur unverändert.
- Nicht erlaubt in einem kostenpflichtigen Produkt, dessen Wert im Wesentlichen aus der Engine kommt.
- Die Engine liegt unverändert in `external/xr/`, mit Lizenztext.
- Die Namensnennung steht auf dem Startbildschirm und in der README.
- Für eine spätere kommerzielle Nutzung muss die Lizenz erneut geprüft werden.

## Version 8: Marketing-Produkt
Das Spiel ist jetzt eine White-Label-Vorlage für Marken-Gewinnspiele.
- **Gerüst:** Kampagnen-Konfiguration, neutrales Platzhalter-Branding und Marken-Truhe (Holz, Metall, Logo-Plakette).
- **Ablauf nach dem Öffnen:** Gutschein, Verlosung mit Einwilligungen, Foto im Markenrahmen, Teilen, Abschluss-Bildschirm.
- **Messung:** Ereignisse für den Funnel.
- **Weitere Seiten:** Kampagnen-Baukasten und Pitch-Seite.

Details in MARKETING.md.

**Fehlerbehebung „Beenden“:**
- Beenden fragt mitten in der Runde nach.
- Es schaltet Kamera, AR-Engine und WebXR-Sitzung hart ab: Alle Kamera-Streams werden zentral erfasst und gestoppt, auch wenn die Engine hängt.
- Danach zeigt es einen Abschluss-Bildschirm und stoppt die Render-Schleife, damit der Akku geschont wird.
- Fehler aus der Engine führen verzögert zum Startbildschirm, statt mitten in ihrem eigenen Callback.

## Version 9: Risodruck
Alle Oberflächen außer der Truhe selbst haben eine eigene Gestaltung bekommen. Vorbild ist der Risodruck: Papier, zwei Druckfarben mit leichtem Versatz, Korn, eine handschriftliche Notiz je Bildschirm. Die Regeln stehen in DESIGN.md.
- **Spiel:** Bögen statt halbtransparenter Karten, Gewinnschein mit Perforation, Fotostreifen statt Rahmen, ruhigere Texte („Die Truhe ist offen!“ statt „Geschafft!“).
- **Marken:** Neben der Hauptfarbe gibt es eine Zweitfarbe (`brand.color2`) und das Druckbild (`brand.hand`, 0 bis 2). Das Spiel berechnet daraus alle Farben und prüft jede Textpaarung auf Kontrast. Ist eine Farbe zu schwach, weicht es auf Schwarz aus. Der Lichtkegel (`bg2`) entfällt.
- **Marken-Seite:** Kachelraster mit gemischten Breiten, eine farbige Kachel je Reihe, keine hervorgehobene Preisstufe.
- **Baukasten:** Hausfarben, Felder für Zweitfarbe und Druckbild, Kontrastprüfung mit Stempeln.
- **Schriften:** Archivo (schmal für Überschriften), Gochi Hand für Notizen, Courier Prime für Codes. Alle lokal und frei lizenziert.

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
