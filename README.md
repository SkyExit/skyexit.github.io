# SkyExit Pages

[SkyExit](https://skyexit.github.io/) verbindet drei unabhängig gehostete
Webprojekte mit acht Softwareseiten. Der Generator erzeugt sofort lesbare
HTML-Seiten für Deutsch und Englisch, Downloads und eine statische JSON-API.
Suche, gespeicherte Sprache und Farbschema verwenden JavaScript. Alle
Schriften und Grafiken liegen lokal.

[Machbarkeitsstudie und Grenzen](docs/machbarkeit.md) · [Gestaltung und Bildquellen](docs/gestaltung.md)

## Lokal starten

Python 3.14 genügt für den Offline-Build. Der Live-Build braucht zusätzlich
die GitHub CLI mit Leserecht für die ausgewählten Projekte.

```sh
python -m unittest discover -s tests -v
python tools/build.py --live
python -m http.server 8080 --bind 127.0.0.1 --directory _site
```

[Lokale Vorschau](http://127.0.0.1:8080/) öffnen. Für reine Layoutarbeit
`python tools/build.py` ohne `--live` ausführen. Dabei bleiben die Releases leer.
Nur `_site` ausliefern. Dieses Verzeichnis wird beim nächsten erfolgreichen
Build ersetzt. Absolute API-Downloadadressen zeigen auch in der Vorschau auf
die Produktionsdomain. HTML-Downloads verwenden relative Pfade zur Domain.

## Einmalige Einrichtung auf GitHub

1. Im Repository `SkyExit/skyexit.github.io` ist **Settings → Pages → GitHub Actions**
   bereits aktiv. Der Workflow läuft auf `main`.
2. Im Konto SkyExit einen [feingranularen Token anlegen](https://github.com/settings/personal-access-tokens/new).
   Unter **Only select repositories** ausschließlich `NotensichtApp`, `SkyNotes`,
   `SkyVideoGrabber`, `TI-ReSpire` und `JoeFireworks` auswählen. Unter
   **Repository permissions → Contents** nur **Read-only** erlauben. GitHub
   ergänzt den Metadatenzugriff. Ein Ablaufdatum wählen und den Token rechtzeitig
   ersetzen. Öffentliche Releases brauchen keine zusätzliche Freigabe.
3. Den Wert als [Actions-Secret](https://github.com/SkyExit/skyexit.github.io/settings/secrets/actions)
   mit dem Namen `RELEASES_READ_TOKEN` hinterlegen. Niemals ins Repository,
   in eine App, in ein Chatfenster oder in den Browsercode kopieren. Der
   [Standardtoken ist auf das eigene Repository begrenzt](https://docs.github.com/en/actions/concepts/security/github_token).
4. Änderungen an `main` und den Build-Skripten schützen. Wer den Workflow mit
   dem Secret ändern und ausführen kann, kann grundsätzlich auch private Quellen
   lesen. Nach dem Push auf `main` den Lauf **Build releases and publish Pages**
   und die JSON-Adressen unten kontrollieren. Über **Run workflow** ist ein
   manueller Neuaufbau möglich.

GitHub dokumentiert die [Token-Berechtigungen](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens),
[Actions-Secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)
und [Pages-Deployments](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
Die Action-Versionen sind an [vollständige Commit-IDs](https://docs.github.com/en/actions/reference/security/secure-use) gebunden.

## Automatischer Abgleich

Der Workflow prüft stündlich zu Minute 17 und 47 das jeweilige GitHub Latest
Release. Entwürfe und als Prerelease markierte Versionen sind ausgeschlossen.
Bei identischem Stand entfällt der erneute Paketdownload samt Deployment.
Zeitpläne können sich verzögern. Nach 60 Tagen ohne Repository-Aktivität
kann GitHub sie in öffentlichen Repositories deaktivieren.

Fehlende Leserechte, ein defektes Paket, ein unerwarteter Versions-Tag oder
mehr als 950 MB stoppen den neuen Build. Die letzte erfolgreiche Veröffentlichung
bleibt online. Beim Zurückziehen einer Datei deshalb den Erfolg des nächsten
Deployments prüfen. Eine bereits öffentlich verteilte Datei lässt sich nicht
zurückholen.

| Projekt-ID | Beispiel für eine Plattform | Besonderheit |
| --- | --- | --- |
| `survivalfriend` | `minecraft` | SurvivalFriend.jar |
| `skystats` | `minecraft` | SkyStats.jar |
| `joefireworks` | `minecraft` | Firework oder JoeFireworks |
| `skys-map-exposer` | `minecraft-26.3` | Originalprojekt von SkyStormer1 |
| `gradevision` | `android`, `wearos` | Nur Google Play. Keine APKs oder AABs |
| `skynotes` | `android`, `windows-x64` | Android und Desktop |
| `skyvideograbber` | `macos-arm64`, `linux-ubuntu-x64` | Distribution und Architektur beachten |
| `ti-respire` | `windows-x64`, `windows-arm64`, `linux-arch-x64`, `linux-fedora-x64`, `linux-ubuntu-x64` | Getrennte Installer |

## Update-API v1

```http
GET https://skyexit.github.io/api/v1/ti-respire/windows-x64.json
GET https://skyexit.github.io/api/v1/ti-respire/latest.json
GET https://skyexit.github.io/api/v1/gradevision/android.json
```

Die Apps rufen `/api/v1/<projekt>/<plattform>.json` ohne Zugangsdaten ab.
`latest.json` enthält alle freigegebenen Pakete eines Projekts. Jede Datei in
`files` nennt `platform`, `name`, `size` in Bytes, `url` und `sha256`.
Der plattformspezifische Endpunkt ergänzt `downloadUrl` und `sha256` auf der
obersten Ebene für eine eindeutige Auswahl. Sammelziele wie `windows` oder
`linux` können mehrere Pakete liefern. Eine unbekannte URL liefert HTTP 404.

Beispiel für GradeVision mit gekürzter Antwort

```json
{
  "project": "gradevision",
  "platform": "android",
  "status": "published",
  "version": "3.0.17.8",
  "downloadUrl": null,
  "storeUrl": "https://play.google.com/store/apps/details?id=com.notensicht.app",
  "files": []
}
```

1. HTTP-Status und JSON prüfen. Nur bei `status == "published"` und einer
   gültigen `version` fortfahren. `no-release` bezeichnet ein Projekt ohne
   Release, `no-package` eine Plattform ohne passendes Paket. `unavailable`
   kennzeichnet die Offline-Vorschau. Bei Fehlern später erneut versuchen.
2. Die App vergleicht lokal nach ihrem Versionsschema. Zahlenblöcke numerisch
   vergleichen, Vorabkennungen beachten und Downgrades verhindern. `version`
   entfernt das führende v und bei GradeVision den CI-Zusatz. `tag` enthält
   den Originaltag, `publishedAt` den ISO-Zeitstempel. Die GitHub-Version von
   GradeVision muss nicht bereits für jedes Konto bei Google Play verfügbar sein.
3. Bei einer neueren Version `storeUrl` im Store öffnen oder das Paket für
   exakt die gewünschte Architektur aus `files` wählen. Bei mehreren passenden
   Dateien bleibt `downloadUrl` leer. Für Updates nur HTTPS von
   `skyexit.github.io/downloads/` akzeptieren. Bei einer veralteten URL nach
   einem Release-Wechsel das Manifest erneut holen.
4. Vor der Installation den SHA-256-Wert und die Signatur des Herausgebers
   prüfen. Eine Prüfsumme von derselben Website schützt allein nicht vor
   Manipulation des Servers. Die Apps selbst werden in ihren eigenen
   Repositories auf diese API umgestellt.

## Katalog und Freigabe

- [tools/projects.py](tools/projects.py) enthält Links und Texte, jeweils Deutsch und Englisch.
- [tools/releases.py](tools/releases.py) definiert die feste Repository-Liste,
  zulässige Paketnamen und Ziele. Bei neuen Formaten zuerst die Regeln und
  Tests erweitern. GitHub-Quellarchive, beliebige ZIPs, Release-Texte und
  unbekannte Anhänge werden nie gespiegelt. Prüfsummen werden neu berechnet.
- ZIP, APK, AAB, JAR und Tar-Pakete werden auf verdächtige Eintragsnamen
  und erwartete Binärdateien geprüft. Für andere Installer wird die
  Dateisignatur im Header geprüft. Das ist keine umfassende Inhaltsprüfung.
  Vor jedem Release die eigenen Builds auf Quelltext, Schlüssel und
  Debug-Daten prüfen. Veröffentlichte Binärdateien können analysiert werden.
- [tools/page.html](tools/page.html) und [tools/pages.py](tools/pages.py)
  erzeugen die Website. Die frühere Adresse `/GradeVision/` leitet weiter
  zum unabhängigen Webclient. Die neue App-Seite liegt unter `/projects/gradevision/`.
