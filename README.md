# Die Schatztruhe – AR-Gewinnspiel für Marken

Ein kurzes AR-Rätsel im Browser als White-Label-Kampagne:
1. Truhe auf den Boden stellen.
2. Drei Zeichen finden.
3. Würfelschloss einstellen.
4. Deckel öffnen.

In der Truhe wartet ein Gutschein. Danach folgen die Teilnahme an einer Verlosung, ein Foto im Markenrahmen und ein Abschluss-Bildschirm. Ohne Einstellungen zeigt das Spiel ein neutrales Platzhalter-Branding.

**Seiten** (HTTPS ist Pflicht für Kamera und AR):

| Seite | Wofür |
|---|---|
| `index.html` | Das Spiel. `?c=ID` lädt `campaigns/ID.json`. |
| `studio.html` | Kampagnen-Baukasten: erst Vorlage wählen, dann Live-Vorschau, Link, QR-Code und JSON |
| `marken.html` | Verkaufsseite von Admersive (Immersive Ad Experiences), mobil zuerst in sieben klar getrennten Abschnitten: Vorlagen, individuelle Konzepte, die Schatztruhe als erste Vorlage |
| `vertrieb/` | Verkaufsunterlagen zum Drucken: One-Pager, Verkaufsleitfaden, Angebotsvorlage |

**Spielmodi:**

| Gerät | Modus |
|---|---|
| iPhone (Safari) + Android (Chrome) | „In AR spielen“: 8th-Wall-Engine, Truhe steht auf dem Boden |
| Android mit funktionierendem ARCore | „ARCore (Android)“: WebXR |
| überall | „Ohne Kamera spielen“ (3D) oder „Foto als Boden“ |

Einrichtung, Datenformat, Ereignisse, Rechts-Checkliste und Vertrieb stehen in [MARKETING.md](MARKETING.md), Spielkonzept und Technik in [GAME_DESIGN.md](GAME_DESIGN.md), die Gestaltung (Risodruck, Farben, Schrift, Text und Ton) in [DESIGN.md](DESIGN.md).

Die Schatztruhe ist die erste Vorlage für ein geplantes Produkt mit dem Arbeitstitel *Immersive Ad Experience*: ein Baukasten für mehrere AR-Werbespiele.

**Vor dem ersten bezahlten Einsatz:** Die Lizenz der AR-Engine schränkt kommerzielle Nutzung ein (siehe MARKETING.md, Abschnitt „Lizenz“).

## Drittsoftware

**8th Wall XR Engine** (`external/xr/`)
- Copyright © 2026 Niantic Spatial, Inc. All rights reserved.
- Unverändert weitergegeben unter dem [XR Engine License Agreement](https://github.com/8thwall/engine/blob/main/LICENSE). Der Lizenztext liegt auch in `external/xr/LICENSE`.
- Die Software wird ohne Gewährleistung bereitgestellt („AS IS“). Siehe den Haftungsausschluss in der Lizenz.
- Quelle: npm-Paket `@8thwall/engine-binary` 1.0.0.

**three.js** r128 (`external/three/`): MIT-Lizenz, © three.js authors.

**qrcode-generator** (`external/qrcode/`): MIT-Lizenz, © 2009 Kazuhiko Arase.

**Schriften** (`assets/fonts/`): Archivo, Gochi Hand und Courier Prime für die Oberfläche, dazu Inter, Fraunces, Montserrat, Nunito und Pirata One als wählbare Markenschriften. SIL Open Font License 1.1, Lizenztexte liegen bei. Alle Schriften werden lokal geladen, nicht von Google Fonts.

Konzept und kritische Bewertung: [GAME_DESIGN.md](GAME_DESIGN.md).
