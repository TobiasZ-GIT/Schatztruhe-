# Die Schatztruhe – AR

Ein kurzes AR-Rätsel im Browser: Truhe im Raum platzieren, drei leuchtende Zeichen an ihren Seiten finden, Würfelschloss einstellen, schweren Deckel hochstemmen.

**Spielen:** über die GitHub-Pages-Adresse dieses Repos auf dem Handy öffnen (HTTPS ist Pflicht für Kamera und AR).

| Gerät | Modus |
|---|---|
| iPhone (Safari) + Android (Chrome) | „In AR spielen“: echtes AR mit der 8th-Wall-Engine, Truhe steht auf dem Boden |
| Android mit funktionierendem ARCore | „ARCore (Android)“: WebXR-AR |
| Rückfall | „Mit Kamera“ (erscheint, wenn die Engine nicht lädt) |
| überall | „Foto als Boden“ oder „Ohne Kamera spielen“ |

Das Spiel steckt in einer Datei (`index.html`) und nutzt three.js r128 von cdnjs. Die AR-Engine liegt in `external/xr/`.

## Drittsoftware

**8th Wall XR Engine** (`external/xr/`)
- Copyright © 2026 Niantic Spatial, Inc. All rights reserved.
- Unverändert weitergegeben unter dem [XR Engine License Agreement](https://github.com/8thwall/engine/blob/main/LICENSE). Der Lizenztext liegt auch in `external/xr/LICENSE`.
- Die Software wird ohne Gewährleistung bereitgestellt („AS IS“). Siehe den Haftungsausschluss in der Lizenz.
- Quelle: npm-Paket `@8thwall/engine-binary` 1.0.0.

**three.js** r128: MIT-Lizenz, © three.js authors. Konzept und kritische Bewertung: [GAME_DESIGN.md](GAME_DESIGN.md).
