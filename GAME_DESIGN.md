# Die Schatztruhe: Game Design

Aktueller Stand der ersten Vorlage. Die Versionsgeschichte steht in [CHANGELOG.md](CHANGELOG.md).

## Spielidee
Eine alte Truhe steht in deinem Zimmer. Du gehst um sie herum, findest drei Zeichen, stellst das Schloss ein und stemmst den Deckel hoch. Dauer: 2 bis 4 Minuten.

## Warum AR
Was AR besser kann als ein Bildschirm: **den eigenen Körper als Controller benutzen**. Darum ist die zentrale Mechanik das Herumgehen. Die Hinweise sitzen an den Seiten der Truhe und leuchten nur auf, wenn man sie direkt anschaut. Ein Puzzle oder Quiz wäre in AR bloß Deko.

## Kern-Loop
| Akt | Spieler tut | Gefühl | Feedback |
|---|---|---|---|
| 0. Platzieren | auf den Boden zeigen, stillhalten oder tippen | „Da ist sie.“ | goldener Umriss folgt dem Blick, Truhe setzt mit Ton auf |
| 1. Spurensuche | um die Truhe herumgehen | Neugier | Zeichen glimmt beim Hinschauen auf, Glockenspiel, Vibration, Feld in der Zeichenleiste füllt sich |
| 2. Schloss | 3 Würfel antippen, bis sie stimmen | „Aha“ (Punkte = Position) | Ton bei jeder Drehung, Ton beim Öffnen des Schlosses |
| 3. Deckel | Finger auf der Truhe halten | Anstrengung, Spannung | Deckel ruckelt, knarzt, Balken füllt sich. Loslassen: Deckel sackt zurück |
| 4. Belohnung | zuschauen | Triumph | Lichtschein, Münzregen, Spielzeit, danach Gutschein und Verlosung |

## Das Rätsel
- Es gibt vier Zeichen: Sonne, Mond, Stern, Anker. Je Runde kommen drei davon vor.
- Drei Seiten der Truhe (links, hinten, rechts) tragen je ein Zeichen mit 1 bis 3 Punkten.
- Am Schloss sitzen drei Drehwürfel, über denen 1, 2 und 3 Punkte eingeprägt sind. Jeder Würfel kann alle vier Zeichen zeigen.
- Die Punkte verbinden Zeichen und Würfel. Diese Erkenntnis ist der einzige Denk-Moment, und einer reicht.
- Jede Runde wird neu gemischt: welche drei Zeichen, die Lösung und welche Seite welche Punktzahl zeigt.

## Hinweise
| Situation | Hinweis |
|---|---|
| Suche, 20 s ohne Fortschritt | nennt die noch fehlenden Seiten („Schau dir auch die Rückseite an“) |
| Schloss, nach 18 s | erklärt die Punkte-Logik |
| Schloss, nach 45 s | nennt das Zeichen für den linken Würfel |
| Deckel, nur getippt statt gehalten | „Finger auf der Truhe liegen lassen.“ |

Solange noch kein Zeichen gefunden ist, wackelt und knarzt der Deckel alle 7 s. Die Truhe selbst bewegt sich nie von allein, ein hüpfender Körper sähe in AR wie ein Tracking-Fehler aus.

## Modi
| Modus | Gerät | Was passiert | Qualität |
|---|---|---|---|
| **8th-Wall-AR** („In AR spielen“, Standard) | iPhone (Safari) und Android (Chrome), über HTTPS | eigenes SLAM der Engine im Browser, braucht weder ARKit noch ARCore. Auf dem iPhone getestet. | echtes AR (6DoF) |
| **WebXR-AR** („ARCore (Android)“) | Android und Chrome, über HTTPS | Truhe auf dem erkannten Boden verankert | echtes AR (6DoF), hängt an der Flächenerkennung von ARCore |
| **Kamera** („Mit Kamera“) | Rückfall, wenn die Engine nicht lädt | Kamerabild und Gyroskop, Truhe mit dem Finger drehen | 3DoF, nicht auf dem Boden verankert |
| **Foto** („Foto als Boden“) | überall | eigenes Foto als Hintergrund, Truhe steht darauf | kein Tracking, aber teilbar |
| **Ohne Kamera** | überall | 3D-Szene | Rückfall |

iOS Safari unterstützt WebXR-AR nicht. AR auf dem iPhone gibt es deshalb nur mit der 8th-Wall-Engine (zur Lizenzfrage siehe MARKETING.md).

## Platzierung
**8th Wall:** Der Boden ist in der Welt der Engine die Ebene y = 0, das Handy startet 1,35 m darüber. Der Blickstrahl wird mit dieser Ebene geschnitten, gültig sind 0,5 bis 4 m Abstand. Ein goldener Umriss zeigt die Stelle. Nach 1,1 s Stillhalten oder einem Tippen steht die Truhe fest. Meldet die Engine kein normales Tracking, wird nichts abgestellt, und das Spiel sagt, was fehlt.

**WebXR:**
- Fünf Messstrahlen füllen ein Höhen-Histogramm. Als Boden gilt der tiefste Bereich mit genug Messungen, mindestens 85 cm unter dem Handy. Bietet das Gerät Ebenenerkennung, zählt die tiefste große Fläche (ab 1 m²).
- Abgestellt wird, wenn die Bodenhöhe 0,35 s ruhig ist und die Stelle 0,6 bis 3,2 m entfernt liegt.
- Danach folgt die Truhe geglättet einem WebXR-Anker. Bei Tracking-Verlust wird sie ausgeblendet.
- Findet ARCore nach 6 s keinen Boden, stellt man ihn selbst ein („Tiefer“, „Höher“). Ein Doppeltipp stellt die Truhe auch auf eine abgelehnte Fläche.

**Kamera:** Ohne Tracking wird der Boden geschätzt (Handy ca. 1,30 m hoch). Die Truhe lässt sich per Finger verschieben, bleibt beim Herumgehen aber nicht verankert.

**Verschieben** geht jederzeit über den Knopf, ohne den Spielstand zu verlieren. `#diag` zeigt Bildrate, Tracking, Bodenmessung und Anker.

**Grenzen:**
- Die Größe stimmt nur, wenn man beim Start ungefähr auf Brusthöhe hält. Im Sitzen wirkt die Truhe größer.
- Die Engine lädt beim ersten Mal ca. 6 MB.
- ARCore braucht Licht und Struktur. Auf einfarbigen Fliesen, glänzendem Boden oder im Dunkeln dauert die Erkennung länger oder fällt aus.

## Kritische Selbstprüfung
1. **Arm-Ermüdung:** Das Handy hochzuhalten wird nach etwa 3 Minuten anstrengend. Die Runde ist bewusst kurz, ohne Timer-Druck.
2. **Platzbedarf:** Herumgehen braucht etwa 1,5 m² frei. In allen Modi ohne Tracking dreht man die Truhe per Finger. *Offen:* In AR gibt es keinen Dreh-Rückfall.
3. **Schwierigkeit:** 4³ = 64 Kombinationen lassen sich durchprobieren. Für Kinder passt das, für Erwachsene ist es zu leicht. Mögliche Ausbaustufe: vierte Seite, Fehlversuche mit Folgen oder mehr Zeichen je Würfel.
4. **Glimmen beim Hinschauen ist unsichtbar, bis man es einmal erlebt.** Die Zeichen sind deshalb immer schwach sichtbar, und der Deckel wackelt, solange nichts gefunden ist. *Muss im Playtest bestätigt werden.*
5. **Prozedurale Grafik:** Die Truhe ist aus Grundformen gebaut. Für Kampagnen mit hohem Anspruch bräuchte es ein echtes 3D-Modell (glTF) mit PBR-Texturen.
6. **Halten in WebXR:** Bildschirm-Berührungen in AR kommen als `selectstart`/`selectend`. In Chrome funktioniert das, auf Android-Geräten ist es noch nicht bestätigt.
7. **Barrierefreiheit:** Die Zeichen unterscheiden sich in der Form, nicht in der Farbe. Der Ton ist abschaltbar. Haptik gibt es nur auf Android.

## Bewusst weggelassen
Punkte, Highscore, Login, mehrere Level und Erzählertexte. Für den Playtest zählt nur: Macht das Herumgehen und Entdecken Spaß?

## Playtest-Fragen
- Merkt man ohne Hinweis, dass man herumgehen oder drehen soll? (Zeit bis zum ersten Fund messen)
- Wird die Punkte-Logik ohne Tipp verstanden?
- Fühlt sich der schwere Deckel gut oder nervig an? (Ziel: etwa 2 s Halten)
