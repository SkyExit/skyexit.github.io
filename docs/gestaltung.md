# SkyExit

Die Projektübersicht verbindet eine eigene Pixelart-Landschaft mit einer ruhigen
Liste aus Projektname, einem kurzen Hinweis und einem Richtungszeichen. Die drei
Bereiche stehen am Desktop nebeneinander, damit alle Kategorien auf den ersten
Blick erreichbar sind. Auf schmalen Displays folgen sie untereinander.

```text
Wolke  SkyExit                                   GitHub   DE EN   Mond
Meine Projekte                                      Insel mit Hütte
[ Projekt suchen                             / ]
Webentwicklung           Minecraft                  Apps
Symbol  Projekt     ↗    Symbol  Projekt      ›     Symbol  Projekt     ›
```

Die Alternative mit einem eigenen Abschnitt voller Kacheln pro Kategorie
hätte die Apps auf dem Desktop unter den sichtbaren Bereich verschoben.
Alle Titel und Einträge sind links ausgerichtet. DM Sans trägt sowohl
Überschriften als auch Fließtext. Die Basisfarben sind Himmel #ACDDFC,
Tinte #122440, Schnee #F6F8FC, Weiß #FFFFFF, Blau #185BC3 und Nacht #0C1222.

## Dateien

- [DM Sans](../assets/dm-sans.woff2) aus Fontsource mit [SIL Open Font License](../assets/dm-sans-license.txt).
- [Projekt-Sprites](../assets/projects.svg), [Wolke](../assets/skyexit.svg)
  und [Bedienelemente](../assets/ui.svg) als SVG.
- [Tag](../assets/day.webp) und [Nacht](../assets/night.webp) mit dem integrierten
  Bildgenerator imagegen erstellt und lokal als WebP gespeichert. Die Tagansicht
  diente als Bildreferenz für die Nachtansicht.

### Prompt für die Tagansicht

Ultra wide 3:1 panoramic 2D pixel art landscape banner background, a beautiful hand-crafted 16-bit pixel art game scene, horizontal composition. View over a vast valley in the sky in daylight. A single charming compact little wooden cabin with terracotta orange sloping roof and a tiny chimney with white pixel smoke, a fluttering red pennant, two lush green deciduous trees, tiny flowers and a small wood fence atop a grassy floating rocky island with vines, and a narrow sparkling waterfall dropping off the left edge of the island, falling out of the picture. The entire island scene is ONLY on the RIGHT third centered at x=75%, about 25% of image width. Roof top and canopy start at y=24%, grass line at y=58%. A couple of much smaller distant floating grassy islets here and there on right and near center. A few dark pixel birds high near the main island. Distant layered dusty blue and cyan mountains appearing through billowing ivory pixel clouds low along the bottom edge. Big negative space: keep the entire left half and upper center open, very pale light clear powder sky BLUE with just a couple wispy white pixel cloud streaks, no objects, absolutely quiet for dark text to be added later. Distant clouds framing extreme left only and along bottom. No foreground across bottom left. Strong sense of scale, airy, whimsical, nostalgic. Clean intentional hard square pixel clusters, visible pixels like 540x180 pixel art enlarged nearest neighbor, rich detailed sprite work, saturated grass, teal cool shadows, clear lighting and limited harmonious palette. Wide full-bleed illustration only, no typography, no lettering, no icons, no UI elements, no logo, no frame, no people.

### Prompt für die Nachtansicht

Recolor this EXACT same ultra-wide 3:1 pixel art panorama as a dark mode night variant. Change ONLY time of day to deep midnight. Keep framing, aspect ratio, scale, negative space, cabin, birds, mountains and island in precisely the same location and shape, retain all crisp pixels and fine detail. The sky at the top and left is deep dark navy blue with scattered tiny pixel stars, sparse and not distracting, gradually blending toward a beautiful indigo at the bottom. No moon. Gorgeous cool blue-purple moonlight on the treetops and mountains, subtle teal waterfall reflecting stars, and a cozy warm golden glow from inside the cabin windows and lamp onto the ground. Keep the left half quite dark for white text later. No text or UI anywhere.
