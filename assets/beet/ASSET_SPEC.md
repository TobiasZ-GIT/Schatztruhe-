# Das Blumenbeet – Asset-Spezifikation

Quelle: `modelle/blumen/Flowers_Master_v009.blend`, Rig/Export per `modelle/blumen_rig.py`
(`blender -b modelle/blumen/Flowers_Master_v005.blend --python modelle/blumen_rig.py -- export assets/beet`).
Alle Werte unten sind aus den exportierten Dateien bzw. `modelle/vorschau/blumen/rig_check.json` gemessen.

## Dateien

| Datei | Größe | Dreiecke | Materialien | Textur | Joints | Clips |
|---|---|---|---|---|---|---|
| FLW_Sunflower.glb | 1,18 MB | 3.824 | 2 | 1× PNG 1024² (eingebettet) | 40 | Grow, Idle, Win |
| FLW_Tulip.glb | 0,87 MB | 3.708 | 2 | 1× PNG 1024² (eingebettet) | 14 | Grow, Idle, Win |
| FLW_Bellflower.glb | 1,11 MB | 5.044 | 2 | 1× PNG 1024² (eingebettet) | 46 | Grow, Idle, Win |
| FLW_Daisy.glb | 1,03 MB | 3.350 | 2 | 1× PNG 1024² (eingebettet) | 38 | Grow, Idle, Win |
| SOIL_Cell.glb | 0,79 MB | 1.344 | 1 | 1× PNG 1024² (eingebettet) | – | – |

glTF 2.0 binär, keine Extensions, keine Kameras/Lichter. Node-Baum je Blume: Rig-Node (`FLW_<Name>_Rig`, einziger Node ohne Mesh) → Joints + Mesh `FLW_<Name>_Mesh` (1 Skin). Erdfeld: ein Mesh-Node `SOIL_Cell`, ohne Skin/Animation.

## Materialien

| Material | Textur | roughness | metallic | doubleSided | alpha |
|---|---|---|---|---|---|
| MAT_<Blume>_Plant | T_<Blume>_BaseColor | 0,65 | 0 | ja | OPAQUE |
| MAT_Sunflower_Bloom / MAT_Bellflower_Bloom | T_<Blume>_BaseColor | 0,60 | 0 | ja | OPAQUE |
| MAT_Tulip_Bloom | T_Tulip_BaseColor | 0,55 | 0 | ja | OPAQUE |
| MAT_Daisy_Bloom | T_Daisy_BaseColor | 0,65 | 0 | ja | OPAQUE |
| MAT_Soil | T_Soil_BaseColor | 0,75 | 0 | nein | OPAQUE |

Beide Materialien einer Blume nutzen dieselbe Textur (Base Color, sRGB). Kein Normal-/ORM-/Emissive-Map.

## Clips (30 fps)

| Asset | Grow | Idle (Loop) | Win |
|---|---|---|---|
| Sunflower | 60 F / 2,0 s | 90 F / 3,0 s | 54 F / 1,8 s |
| Tulip | 60 F / 2,0 s | 102 F / 3,4 s | 54 F / 1,8 s |
| Bellflower | 60 F / 2,0 s | 111 F / 3,7 s | 54 F / 1,8 s |
| Daisy | 60 F / 2,0 s | 120 F / 4,0 s | 54 F / 1,8 s |

Grow und Win einmal abspielen (`LoopOnce`, `clampWhenFinished`), Idle als Loop. Die unterschiedlichen Idle-Längen sind gewollt (Beet läuft nicht synchron). Jeder Frame ist gebacken (linear), Kanäle: rotation, scale (nur uniform), translation.

Übergänge (max. Kanalabweichung, gemessen): Grow-Ende = Idle-Frame 0, Win-Start = Idle-Frame 0, Win-Ende = Idle-Frame 0, Idle-Frame 0 = Idle-Ende – jeweils < 1·10⁻⁵.

## Maße und Ausrichtung

- Ursprung: Stängelfuß / Mitte Erdfeld bei (0, 0, 0). Beet-Raster 0,20 m (Zellmitte zu Zellmitte), Erdfeld 0,20 × 0,20 m.
- Achsen: glTF +Y oben. Blüten schauen in Blender nach −Y = in glTF nach **+Z** (geprüft am `head`-Joint der Sonnenblume: Richtung (0; 0,62; 0,79) in glTF). Die Kamera/der Spieler steht also auf der +Z-Seite.
- Umrechnung Blender → glTF: (x, y, z) → (x, z, −y).

| Asset | Ruhepose glTF min (m) | Ruhepose glTF max (m) | Höhe max. über alle Clips | Ausdehnung über alle Clips (Blender, cm) |
|---|---|---|---|---|
| Sunflower | −0,078 / 0,000 / −0,062 | 0,073 / 0,257 / 0,053 | 26,4 cm | x −8,6…8,5 · y −7,0…8,3 · z 0…26,4 |
| Tulip | −0,065 / 0,000 / −0,028 | 0,048 / 0,198 / 0,052 | 21,1 cm | x −7,6…6,2 · y −7,7…3,7 · z 0…21,1 |
| Bellflower | −0,050 / −0,012 / −0,058 | 0,087 / 0,205 / 0,054 | 21,4 cm | x −5,3…9,2 · y −5,7…6,1 · z −1,8…21,4 |
| Daisy | −0,055 / −0,012 / −0,054 | 0,055 / 0,164 / 0,054 | 16,7 cm | x −5,8…5,9 · y −5,9…6,0 · z −2,1…16,7 |
| SOIL_Cell | −0,100 / −0,030 / −0,100 | 0,100 / 0,000 / 0,100 | – | – |

Alle Clips bleiben in jedem 5. Frame innerhalb ±9,5 cm, ≤ 0,30 m Höhe und ≥ −0,03 m. Werte unter 0 bei Glockenblume/Margerite: Rosettenblätter folgen der Erdmulde.

## Erdfeld nass (Engine-Shader)

| Parameter | Faktor |
|---|---|
| Base Color × | (0,42; 0,37; 0,32) |
| roughness × | 0,65 |

Environment-Map: `schatztruhe.html` setzt `scene.environment` global. Die Vorschauen ("Spiellicht") sind ohne Environment-Map gerendert; für `MAT_Soil` daher `envMapIntensity` deutlich senken, sonst wirkt die Erde speckig. Ein getesteter Wert existiert nicht.

## Engine-Hinweise

- **Grow-Start:** Frame 0 hat Root-Skalierung 0,02 (Pflanze praktisch unsichtbar), Spross sichtbar ab Frame 2–3. Die Engine muss nicht zusätzlich skalieren; das Modell erst beim Start von Grow sichtbar schalten.
- **Grow → Idle:** direkt nach Grow-Ende Idle ab Frame 0 starten (ohne Blend nahtlos).
- **Win:** setzt an Idle-Frame 0 an und endet dort. Läuft Idle gerade an einer anderen Stelle, kurz überblenden (in `beet_finale.gif`: 6 Frames ≈ 0,2 s). Nach Win Idle ab Frame 0.
- **Minimum-Skalierung** in allen Clips 0,001 (keine 0-Skalierung).
- **Effekte** (Gießwasser, Glitzer, Blütenblatt-Regen, Konfetti) sind nicht in den Assets und werden von der Engine erzeugt.
- three.js-Clipnamen: `Grow`, `Idle`, `Win` (`THREE.AnimationClip.findByName`).
