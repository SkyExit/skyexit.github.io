# Machbarkeitsstudie für SkyExit

## Ergebnis

Der Hub passt auf GitHub Pages. Die Apps können eine statische JSON-Datei je
Projekt und Plattform abfragen, die Versionsnummer lokal vergleichen und die
Datei von derselben Website laden. Eine Live-Abfrage bei jedem Besuch oder ein
authentifizierter Download-Proxy würde einen zusätzlichen Dienst erfordern.
[Pages liefert statische Inhalte aus](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages).

## Abgleich mit den Projekten

Die drei Webziele GeoCheat, NotensichtApp und sbcalc antworteten beim Test mit
HTTP 200. Bei fünf von acht Softwareprojekten liefert GitHub ein Latest Release.
Die aktuellen Pakete von GradeVision, TI-ReSpire, SurvivalFriend, SkyStats und
Sky’s Map Exposer zusammen liegen unter 100 MB. Der Beitrag verweist auf das
Originalprojekt von SkyStormer1, dessen Release neuer als das des Forks ist.
SkyNotes, SkyVideoGrabber und JoeFireworks haben noch kein veröffentlichtes Release.

Der [Pages-Grenzwert](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
liegt bei 1 GB pro Website, das weiche Transferlimit bei 100 GB pro Monat.
Schon 1.000 Downloads zu 100 MB erreichen diese Größenordnung. Die großen
Desktop-Pakete von SkyVideoGrabber müssen beim ersten Release besonders
beobachtet werden. Der Build zählt die Bytes und bricht vor dem Limit ab.
Bei Wachstum wäre ein separates öffentliches Release-Repository für ausschließlich
freigegebene Binärdateien eine Option. Dann ändert sich die Download-Domain.

## Veröffentlichung

GitHub Actions fragt [Latest](https://docs.github.com/en/rest/releases/releases#get-the-latest-release)
periodisch ab und veröffentlicht nur ausgewählte [Release-Anhänge](https://docs.github.com/en/rest/releases/assets#get-a-release-asset)
und selbst erzeugte JSON-Felder. Die Website und die Downloads bilden einen gemeinsamen
Stand. Die GitHub-Markierung entscheidet über Vorabversionen. Ein Tag mit dem
Suffix BETA kann als reguläres Release veröffentlicht sein.
[Geplante Läufe](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
können sich verzögern und werden in öffentlichen Repositories nach 60 Tagen
ohne Aktivität deaktiviert. Auch CDN-Caches verzögern die Sichtbarkeit.

## Grenze der Vertraulichkeit

Der [Workflow-Token](https://docs.github.com/en/actions/concepts/security/github_token)
gilt nur für das aktuelle Repository. Für private Projekte braucht der Build
separaten Lesezugriff auf die ausgewählten Repositories. GitHub koppelt das
Lesen privater Releases an die Berechtigung **Contents: read**. Diese erlaubt
auch den Zugriff auf Code. Änderungen am Workflow und am Build müssen daher
genauso sorgfältig wie der Zugriff auf die privaten Repositories geprüft werden.
Keine Ausführung mit Secrets aus Pull Requests und kein Token im Browser.

Die [automatischen Quellarchive](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
liegen außerhalb der Liste hochgeladener Anhänge. Auch bei hochgeladenen
Dateien gilt eine Positivliste. Ein pauschaler Filter gegen „source“ reicht
bei einem versehentlich als Paket hochgeladenen Quellarchiv nicht aus.
Binärdateien sind öffentlich, können eingebettete Ressourcen enthalten und
teilweise dekompiliert werden. Niemals Schlüssel oder vertraulichen Code in
auszuliefernde Pakete einbauen. Bestehende öffentliche Repositories bleiben
öffentlich. Ein Seitenwechsel ändert auch keine früheren Veröffentlichungen
oder die Git-Historie.
