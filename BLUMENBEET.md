# Das Blumenbeet: Konzept der zweiten Vorlage

Stand: Spielseite `blumenbeet.html` gebaut, in 3D am Rechner geprüft und von Tobias am 13. Dezember 2026 auf dem Handy mit Kamera getestet: läuft. Auf der Marken-Seite und in den Vertriebsunterlagen als verfügbare Vorlage; noch nicht im Studio. Quelle sind zwei Prompts von Tobias (Game Design und Blender, 12. Dezember 2026). Übernommen ist nur, was eine zweite Vorlage in Admersive braucht. Was wir bewusst anders machen, steht unter „Abweichungen von den Prompts“.

## Spielidee

Ein Beet mit 3 × 3 trockenen Erdfeldern steht im Raum. Du gießt ein Feld nach dem anderen, auf jedem wächst eine Blume. **Drei gleiche Blumen bestimmen deinen Gewinn.** Dauer ab Spielstart: etwa 25 bis 50 Sekunden.

Regel in einem Satz (6 Wörter): „Drei gleiche Blumen bestimmen deinen Gewinn.“

## Was die Vorlage mit der Schatztruhe teilt

Die Vorlage bekommt eine eigene Seite, `blumenbeet.html?c=ID`, so wie die Schatztruhe `index.html?c=ID` hat (Entscheidung vom 12. Dezember 2026). Start, Modi, Bögen, Formular, Messung und Cache-Schutz sind dort dieselben Bausteine. Eine Verbesserung an diesen Bausteinen muss deshalb in beiden Seiten landen; `tests/blumenbeet.test.mjs` prüft, dass sie gleich bleiben.

Laut [DESIGN.md](DESIGN.md) nutzt jede Vorlage Bogen, Knopf, Eingabefeld, Gewinnschein, Meldung und Kleingedrucktes unverändert und bringt höchstens ein eigenes HUD-Element mit. Für das Blumenbeet heißt das:

| Teil | Schatztruhe | Blumenbeet |
| --- | --- | --- |
| Start, Modi (8th Wall, WebXR, Kamera, ohne Kamera), Kleingedrucktes, „Mehr Infos“ | gemeinsam | gemeinsam |
| Platzieren mit Umriss, Ring zum Verschieben, zwei Finger drehen | gemeinsam | gemeinsam (Beet statt Truhe) |
| Spielkarte unten mit einem Satz | gemeinsam | gemeinsam |
| Logo, Ton, Beenden oben | gemeinsam | gemeinsam |
| Eigenes HUD-Element | Zeichenleiste | **Sammelleiste:** 4 Blumen-Silhouetten mit je 3 Punkten |
| Gewinn-Bogen, Verlosung, Danke, Abschluss | gemeinsam | gemeinsam, Gewinnschein zeigt die Stufe der Blume |
| Branding (Farben, Schrift, Logo) | Logo-Schild auf dem Deckel | Logo auf einem kleinen Holzschild am Beetrand |
| Kampagnen-Datei, Baukasten, Messung, Cache-Schutz | gemeinsam | gleiche Bausteine auf eigener Seite |

Admersive erscheint nur im Kleingedruckten, die Vorlage hat ihren eigenen Namen in Plakatschrift: „Das Blumenbeet“. Ohne Kampagne läuft sie neutral wie die Schatztruhe.

## Ablauf

| Schritt | Spieler sieht | Spieler tut | Spiel reagiert | Dauer |
| --- | --- | --- | --- | --- |
| 1. Start | gemeinsamer Startbildschirm, Box „Zu gewinnen“ mit den 4 Blumen und ihrem Gewinn | „Mit Kamera spielen“ | Modus startet wie bei der Truhe | – |
| 2. Platzieren | Umriss des Beets auf dem Boden | stillhalten oder tippen | Beet setzt auf, Erde staubt kurz | 1–3 s |
| 3. Regel | Karte: „Gieß ein Feld. Drei gleiche Blumen gewinnen.“ | – | ein Feld pulsiert sanft (1 Hz) | 2 s |
| 4. Gießen | 9 Felder, Sammelleiste oben | Feld antippen | Wasser, Erde wird dunkel, Keimling, Blume wächst, Punkt in der Sammelleiste | je 2,6 s |
| 5. Ergebnis | dritte gleiche Blume blüht | – (Eingabe gesperrt) | Dreiergruppe jubelt, Rest wird ruhig, Sammelleiste leuchtet | 3,0 s |
| 6. Übergabe | gemeinsamer Gewinn-Bogen | wie bei der Truhe | – | – |

## Kernmechanik: Gießen

- **Eingabe:** Tippen auf ein Feld. Entschieden gegen Gedrückthalten, weil Tippen in WebXR als `select` sicher ankommt und einhändig mit dem Daumen geht. Kein Zielen mit Fadenkreuz, weil das Kippen des Handys verlangt.
- **Feedback unter 100 ms:** Das Feld hebt sich 1 cm und bekommt einen hellen Rand, im selben Frame wie die Berührung.
- **Zeiten:** Wasser 0,5 s (Tropfenbogen von oben, Engine-Effekt), Erde dunkelt in 0,3 s nach, danach Grow-Clip 2,0 s. Das nächste Feld darf schon nach 0,6 s gegossen werden. So bleibt der Rhythmus flott, mehrere Blumen wachsen gleichzeitig.
- **Bereits gegossenes Feld:** Antippen lässt die Blume kurz nicken (0,3 s), sonst passiert nichts.
- **Mehrfach-Tippen:** Ein zweites Tippen auf ein Feld, das gerade gegossen wird, zählt nicht.
- **Neben das Beet getippt:** nichts, kein Fehlerton.
- **Ab dem entscheidenden Feld:** Sobald das N-te Feld gegossen ist, nimmt das Spiel keine Eingabe mehr an, bis der Gewinn-Bogen steht.
- **Beim neunten Mal noch befriedigend:** Jeder Gießton liegt einen Halbton höher als der vorige, jede Blumenart hat ihren eigenen Aufblüh-Ton, und jeder neue Punkt in der Sammelleiste springt kurz auf. Bei einem Paar leuchten die zwei Punkte gemeinsam.

## Ergebnislogik

Das Ergebnis steht beim Spielstart fest: Blumenart (= Gewinnstufe) und Schritt N (3 bis 9). Die Feldwahl bestimmt nur, **wo** etwas blüht, nicht **was**: Das k-te gegossene Feld zeigt die k-te Blume einer vorab erzeugten Reihenfolge.

Weil 4 Arten bei 9 Feldern zwingend eine Dreiergruppe ergeben, endet jede Runde nach 3 bis 9 Feldern. Das erklärt sich von selbst.

```js
// at start: tier = flower type 0..3, n = step 3..9
function revealOrder(tier, n, rand) {
  const others = [0, 1, 2, 3].filter((t) => t !== tier);
  const seq = [tier, tier];                    // the winner shows up twice before step n
  let left = n - 3;                            // remaining slots before step n
  const count = { [others[0]]: 0, [others[1]]: 0, [others[2]]: 0 };
  while (left > 0) {                           // fill with other types, at most 2 each
    const t = others[Math.floor(rand() * 3)];
    if (count[t] < 2) { count[t]++; seq.push(t); left--; }
  }
  shuffle(seq, rand);                          // n-1 flowers, no type three times
  seq.push(tier);                              // step n: the third of its kind
  return seq;
}
```

- Vor Schritt N kommt keine Art dreimal vor, bei Schritt N die Gewinnart zum dritten Mal. Die Schleife endet immer, weil höchstens 6 Plätze mit 3 Arten zu je 2 zu füllen sind.
- **N ist unabhängig von der Stufe** gezogen, eine lange Runde verrät also nichts. Verteilung: 3: 8 %, 4: 14 %, 5: 18 %, 6: 20 %, 7: 18 %, 8: 14 %, 9: 8 %. Die Mitte überwiegt, weil Spannung Paare braucht; N = 3 bleibt selten und dadurch besonders.
- **Paare** entstehen nur so, wie die Zufallsfüllung es ergibt. Es gibt keine gezielt gebauten Beinahe-Gewinne.
- **Nicht gegossene Felder** bleiben nach dem Ergebnis trocken. So kann keine zweite Dreiergruppe entstehen.
- **Woher das Ergebnis kommt:** siehe „Gewinnstufen“ unten.

## Sammelleiste (das eigene HUD-Element)

Oben mittig, wo bei der Truhe die Zeichenleiste sitzt: 4 Felder mit je einer Blumen-Silhouette und 3 Punkten darunter. Ein Punkt füllt sich, sobald die passende Blume aufblüht. Beim dritten Punkt leuchtet das Feld in `spot-3` (die eine gelbe Fläche des Bildschirms). Die Silhouetten machen die Leiste auch ohne Farbe lesbar.

**N = 3 wirkt nicht abrupt:** Die Inszenierung ist bei jedem N gleich lang (3,0 s), und bei N = 3 sagt die Karte „Gleich beim ersten Versuch!“.

## Ergebnis-Inszenierung (3,0 s)

| Zeit | Was passiert |
| --- | --- |
| 0,0 s | dritte Blume erreicht die volle Blüte |
| 0,0–0,4 s | die anderen Blumen werden um 20 % blasser, die drei gleichen bekommen einen hellen Ring am Boden |
| 0,4–2,0 s | die drei spielen nacheinander (0,15 s Versatz) ihren Win-Clip, Blütenblätter regnen (Engine-Effekt) |
| 2,0–3,0 s | Sammelleiste leuchtet, Karte zeigt den Gewinn in einem Satz |
| 3,0 s | Gewinn-Bogen öffnet sich wie bei der Truhe |

Jede Stufe hat dieselbe Inszenierung. Unterschiede liegen nur im Gewinntext, damit keine Stufe enttäuschend wirkt.

## Gewinnstufen

Jede Blume steht für eine Stufe. Die Kampagne legt je Stufe Titel, Text, Gutscheincode und Gewicht fest (`reward.tiers`, 4 Einträge). Die Verlosung bleibt wie bei der Truhe.

**Entschieden (12. Dezember 2026):** Ohne Server zieht der Browser die Stufe beim Start nach den Gewichten. Das ist ehrlich gegenüber den Spielern, aber nicht fälschungssicher: Alle Codes stehen in der Konfiguration, und ein Kontingent („nur 50 Hauptgewinne“) lässt sich nicht garantieren. Für Gutscheine mit kleinem Wert passt das, so wie heute „ein Gutscheincode für alle“. Ein Server, der beim Start nur `{tier, n}` und den Code der gezogenen Stufe liefert, bleibt die Ausbaustufe „Sofortgewinn mit Kontingent“.

## AR-Details

- **Beetgröße:** 3 × 3 Felder zu je 20 cm, also 60 × 60 cm auf dem Boden. Aus 1 m Abstand und Brusthöhe sind alle 9 Felder gleichzeitig sichtbar und antippbar.
- **Tisch:** Unsere Platzierung kennt heute nur den Boden. Ein Tisch-Modus (Beet 36 × 36 cm) ist eine spätere Ausbaustufe. [Annahme]
- **Lesbarkeit von schräg oben:** Die Blütenköpfe neigen sich 30 bis 45° zum Betrachter, jede Art ist allein an der Silhouette erkennbar.
- **Tracking-Verlust mitten in einer Animation:** Die Animationen laufen nach Zeit weiter, das Beet wird wie die Truhe ausgeblendet und mit gleichem Stand wieder eingeblendet.
- **Weit weg vom Beet:** Bei mehr als 2,5 m sagt die Karte: „Geh näher ans Beet.“

## Barrierefreiheit und Technik

- Ohne Ton voll spielbar, Haptik nur als Bonus. Blumen an der Silhouette unterscheidbar. Kein Blinken über 3 Hz. „Bewegung reduzieren“ kürzt Grow auf eine Überblendung und lässt den Jubel weg.
- 3D-Modus mit Tastatur: Pfeiltasten wählen ein Feld, Enter gießt.
- Bis zu 9 Blumen mit Skelett-Animation gleichzeitig. Unser eigener GLB-Leser kann heute nur starre Modelle. Er wird um Skins und Animationen erweitert (three.js r128 hat `SkinnedMesh` und `AnimationMixer` schon an Bord), statt den GLTFLoader nachzuladen.
- Ergebnis und Reihenfolge stehen beim Start fest, während des Spiels ist keine Verbindung nötig.

## Assets (Vorgabe für Blender)

Fertig in `assets/beet/`, Maße, Clips und Hinweise für den Einbau stehen in [assets/beet/ASSET_SPEC.md](assets/beet/ASSET_SPEC.md). Ein Test (`tests/beet.test.mjs`) prüft Budget, Clips und Material jeder Datei.

| Asset | Clips (30 fps) | Loop | Grenzen |
| --- | --- | --- | --- |
| `FLW_Sunflower`, `FLW_Tulip`, `FLW_Bellflower`, `FLW_Daisy` | Grow 60 Frames, Idle 90/102/111/120 Frames, Win 45–60 Frames | nur Idle | ≤ 6.000 Dreiecke (hart 8.000), 1 Mesh, ≤ 2 Materialien, Atlas 1024², ≤ 50 Knochen, ≤ 2 MB |
| `SOIL_Cell` | keine (nass macht die Engine: Basisfarbe abdunkeln, Roughness senken) | – | ≤ 1.500 Dreiecke, 1 Material |
| Beetrahmen mit Logo-Schild | keine | – | wird nach der Stil-Freigabe festgelegt |

Grow endet exakt in der ersten Idle-Pose, Win beginnt und endet in ihr. Effekte (Wasser, Erdkrümel, Blütenregen, Ring) baut die Engine, nicht Blender.

## Zeitbudget (ohne Laden und Scannen)

| | N = 3 | N = 9 |
| --- | --- | --- |
| Platzieren | 2 s | 2 s |
| Regel | 2 s | 2 s |
| Gießen bis zur letzten Blüte | 2 × 1,5 s + 2,6 s = 5,6 s | 8 × 2,5 s + 2,6 s = 22,6 s |
| Ergebnis-Inszenierung | 3 s | 3 s |
| Summe | rund 13 s | rund 30 s |

Mit Lesen, Zögern und Schauen ergibt das erfahrungsgemäß etwa 25 bis 50 Sekunden. Die 30 bis 90 Sekunden aus dem Prompt erreicht N = 3 nur mit Pausen. Wir halten die Runde trotzdem kurz, ein Werbemoment soll nicht gestreckt wirken.

## Abweichungen von den Prompts

- **Kein eigener Server:** Das Ergebnis kommt aus dem Browser (siehe Gewinnstufen). Ein Server ist eine Ausbaustufe.
- **Platzieren, Modi, Fehlerfälle, Gewinn-Bogen** nehmen wir aus dem gemeinsamen Gerüst, statt sie neu zu entwerfen. Das hält beide Vorlagen gleich bedienbar.
- **Kein eigener Ergebnisbildschirm:** Die Übergabe geht in den gemeinsamen Gewinn-Bogen.
- **Spieldauer** kürzer als 30 bis 90 Sekunden bei N = 3 (siehe Zeitbudget).
- **Blender-Lieferung** zusätzlich an unseren Ablauf angepasst: Skripte in `modelle/`, Vorschauen in `modelle/vorschau/` (nicht im Repo), fertige Modelle in `assets/beet/`.

## Entscheidungen und offene Punkte

1. **Entschieden:** eigene Seite je Vorlage (`blumenbeet.html`).
2. **Entschieden:** Gewinnstufen zieht der Browser, ein Server ist die Ausbaustufe.
3. **Offen:** Beispielmarke für die Demo (eine erfundene Gärtnerei) und wann die Vorlage auf Marken-Seite und Vertrieb erscheint. Vorschlag: erst wenn sie spielbar ist, bis dahin „In Arbeit“ wie heute.
4. **Entschieden:** Stil, Größen und Animationen der vier Blumen und des Erdfelds sind freigegeben (13. Dezember 2026).
