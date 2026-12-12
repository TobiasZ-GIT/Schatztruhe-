# Die Schatztruhe

Ein AR-Werbespiel im Browser für Marken. Man stellt eine Truhe mit dem Logo der Marke auf den Boden, findet drei Zeichen, stellt das Würfelschloss ein und stemmt den Deckel hoch. In der Truhe liegt ein Gutschein. Danach folgen eine Verlosung und ein Abschluss-Bildschirm.

Ohne Einstellungen zeigt das Spiel ein neutrales Platzhalter-Branding.

## Namen

- **Admersive** ist die Firma. Sie bietet das Spiel an; Marken und Agenturen buchen es für eine Laufzeit und setzen es in ihrer eigenen Kampagne ein. Was genau dazugehört: LEITFADEN.md.
- **Immersive Ad Experience** ist das Produkt: AR-Werbespiele aus Vorlagen oder als eigenes Spiel.
- **Die Schatztruhe** ist die erste Vorlage. Technisch heißt eine Spiel-Einstellung „Kampagne“ (Ordner `campaigns`): Vorlage + Marke. Nach außen meint „Kampagne“ nur die Werbekampagne der Marke.

## Seiten

| Seite | Wofür |
|---|---|
| `index.html` | Das Spiel. `?c=ID` lädt `campaigns/ID.json`. |
| `studio.html` | Baukasten, **intern**. Admersive stellt damit Kampagnen ein. Nicht verlinkt, für Suchmaschinen gesperrt (`noindex`). |
| `marken.html` | Marken-Seite von Admersive: Ablauf, zwei Wege, Zusammenarbeit, spielbare Demo, Pakete, Pilot. |
| `impressum.html` | Impressum nach österreichischem Recht, noch mit Platzhaltern. |
| `datenschutz.html` | Datenschutzerklärung für die Seiten und die Demo, noch mit Platzhaltern. Die Demo verlinkt sie automatisch. |
| `vertrieb/` | Vertriebsunterlagen zum Drucken: One-Pager, Leitfaden (intern), Angebotsvorlage. |
| `campaigns/` | Eine JSON-Datei je Kampagne, dazu vier fiktive Beispielmarken. |

## Spielmodi

| Knopf | Gerät | Was passiert |
|---|---|---|
| „Mit Kamera spielen“ | iPhone (Safari), Android (Chrome) | nimmt die beste verfügbare Technik: 8th-Wall-Engine, sonst WebXR (ARCore), sonst Kamerabild mit Gyroskop. Lädt die Engine nicht, startet der nächste Tipp das Kamerabild. |
| „Ohne Kamera spielen“ | überall | 3D-Szene, Truhe mit dem Finger drehen |

Mehr Knöpfe gibt es auf dem Start nicht. In einer eingebetteten Vorschau ist die Kamera gesperrt, dort erscheint nur „Ohne Kamera spielen“.

## Lokal starten

```sh
python -m http.server 8000
```

Dann `http://localhost:8000/index.html` öffnen. Am Rechner reicht das. Auf dem Handy brauchen Kamera und AR **HTTPS**, also die Seiten über einen HTTPS-Server oder einen Tunnel aufrufen.

## Neue Version veröffentlichen

GitHub Pages lässt Browser jede Datei 10 Minuten zwischenspeichern. Damit nach einem Update nie Altes aufblitzt:

1. Nach jeder Änderung an Bildern, Modell oder Schriften `node tools/stempel.mjs` ausführen. Es hängt an jeden Datei-Link eine Kennung aus dem Inhalt (`?v=…`).
2. Bei jeder neuen Version die Nummer in `index.html` (`verNo`) und in `version.json` gleich erhöhen. Ein Spiel aus dem Browser-Cache sieht dann die neuere Nummer und lädt sich unsichtbar neu.

Die Tests prüfen beides.

## Test

```sh
node --test tests/*.test.mjs
```

`tests/model.test.mjs` liest das Truhenmodell (`assets/truhe/truhe.glb`) und prüft Drehpunkt des Deckels, Lage der Würfel, Logoschild, Materialnamen und Dateigrößen.

`tests/copy.test.mjs` prüft Benennung und Ton (verbotene Wörter, alte Produktnamen, „Jetzt“ in Knöpfen, Versalien, Kicker), dass der Baukasten nicht verlinkt und `noindex` ist, den Claim und die Kampagnen-JSONs.

## Weitere Dokumente

| Datei | Inhalt |
|---|---|
| [MARKETING.md](MARKETING.md) | Positionierung, Pakete, Einrichtung, Datenformat, Ereignisse, Recht, Lizenz, Vertrieb |
| [GAME_DESIGN.md](GAME_DESIGN.md) | Spielidee, Rätsel, Modi, kritische Selbstprüfung |
| [BLUMENBEET.md](BLUMENBEET.md) | Konzept der zweiten Vorlage „Das Blumenbeet“: Regel, Ergebnislogik, Assets, Entscheidungen |
| [DESIGN.md](DESIGN.md) | Gestaltungsregeln: Risodruck, Farben, Schrift, Text und Ton |
| [CHANGELOG.md](CHANGELOG.md) | Versionsgeschichte |
| [tools/stempel.mjs](tools/stempel.mjs) | Setzt die Kennungen `?v=…` an alle Datei-Links der Seiten |
| [modelle/](modelle/) | Truhe in Blender: `truhe_bauen.py` baut sie, `truhe_render.py` rendert Ansichten, `truhe_export.py` backt das Holz und schreibt `assets/truhe/` |

**Vor dem ersten bezahlten Auftrag:** Die Lizenz der AR-Engine schränkt kommerzielle Nutzung ein. Details in MARKETING.md, Abschnitt „Lizenz“.

## Drittsoftware

**8th Wall XR Engine** (`external/xr/`)
- Copyright © 2026 Niantic Spatial, Inc. All rights reserved.
- Unverändert weitergegeben unter dem [XR Engine License Agreement](https://github.com/8thwall/engine/blob/main/LICENSE). Der Lizenztext liegt auch in `external/xr/LICENSE`.
- Die Software wird ohne Gewährleistung bereitgestellt („AS IS“). Siehe den Haftungsausschluss in der Lizenz.
- Quelle: npm-Paket `@8thwall/engine-binary` 1.0.0.

**three.js** r128 (`external/three/`): MIT-Lizenz, © three.js authors.

**qrcode-generator** (`external/qrcode/`): MIT-Lizenz, © 2009 Kazuhiko Arase.

**Schriften** (`assets/fonts/`): Archivo, Gochi Hand und Courier Prime für die Oberfläche, dazu Inter, Fraunces, Montserrat, Nunito und Pirata One als wählbare Markenschriften. SIL Open Font License 1.1, Lizenztexte liegen bei. Alle Schriften werden lokal geladen, nicht von Google Fonts.
