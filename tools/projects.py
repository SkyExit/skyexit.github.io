"""Public catalog. Each pair is German first, then English."""

CATEGORIES = {
    "web": ("Webentwicklung", "Web development"),
    "minecraft": ("Minecraft", "Minecraft"),
    "apps": ("Apps", "Apps"),
}

WEB = {
    "geocheat": ("GeoCheat MK2", "https://skyexit.github.io/GeoCheat/",
                 ("Länderwissen für GeoGuessr", "Country clues for GeoGuessr")),
    "gradevision-web": ("GradeVision Web & iOS", "https://skyexit.github.io/NotensichtApp/",
                        ("Studienplaner im Browser", "Study planner in your browser")),
    "sbcalc": ("Skyblock Calculator", "https://skyexit.github.io/sbcalc/",
               ("Rezepte und Schmiedezeiten", "Recipes and forge times")),
}

SOFTWARE = {
    "survivalfriend": (
        "SurvivalFriend", "minecraft",
        ("Helfer für Survival-Server", "Tools for survival servers"),
        ("SurvivalFriend schützt Felder vor Trampelschäden und lässt dich einstellen, ob Creeper Blöcke zerstören oder Spieler verletzen können. Mit /tpa fragst du andere Spieler, ob du dich zu ihnen teleportieren darfst.",
         "Protect farmland from trampling and choose whether creepers can destroy blocks or hurt players. Use /tpa to ask another player for permission to teleport to them."),
        ("Lege die JAR-Datei in den Ordner plugins deines Servers und starte ihn neu. Passe die Schutzregeln in der Konfiguration an.",
         "Put the JAR in your server’s plugins folder and restart the server. Adjust the protection rules in the configuration file."),
    ),
    "skystats": (
        "SkyStats", "minecraft",
        ("Statistiken und Ranglisten", "Player stats and rankings"),
        ("Wer hat am meisten Erz abgebaut? SkyStats liest die Statistiken deiner Minecraft-Welt und macht die Werte der Spieler direkt im Spiel vergleichbar.",
         "Who has mined the most ore? SkyStats reads the statistics from your Minecraft world so you can compare players in game."),
        ("Kopiere die JAR-Datei in den Ordner plugins und starte deinen Server neu. Die Werte stammen aus den vorhandenen Minecraft-Statistiken.",
         "Copy the JAR to the plugins folder and restart your server. SkyStats uses the statistics Minecraft already records."),
    ),
    "joefireworks": (
        "JoeFireworks", "minecraft",
        ("Feuerwerk für deinen Server", "Fireworks for your server"),
        ("Mit JoeFireworks inszenierst du Feuerwerk mit Partikelspuren und Soundeffekten. Die Show verändert keine Blöcke und verletzt niemanden. Zuschauer brauchen nur den normalen Minecraft-Client.",
         "Put on a fireworks show with particle trails and layered sound effects. The effects leave blocks and players unharmed. Spectators can watch with a standard Minecraft client."),
        ("Installiere das Plugin auf einem Paper-, Folia- oder Canvas-Server. Für die Steuerung der Show brauchst du die Berechtigung firework.admin.",
         "Install the plugin on Paper, Folia or Canvas. You need the firework.admin permission to control the show."),
    ),
    "skys-map-exposer": (
        "Sky’s Map Exposer", "minecraft",
        ("BlueMap auf deiner Minimap", "BlueMap on your minimap"),
        ("Diese Fabric-Mod zeigt die BlueMap deines Servers in Xaero’s World Map und Minimap. So siehst du Gelände und Weltgrenzen und kannst Markierungen als Wegpunkte speichern.",
         "This Fabric mod brings your server’s BlueMap into Xaero’s World Map and Minimap. See terrain and world borders and save markers as waypoints."),
        ("Wähle die Datei für deine Minecraft-Version. Installiere sie mit Fabric und der passenden Karten-Mod im Ordner mods auf deinem Rechner.",
         "Pick the file for your Minecraft version. Install it with Fabric and a compatible map mod in your local mods folder."),
    ),
    "gradevision": (
        "GradeVision", "apps",
        ("Studium, Noten und Termine", "Grades and study planner"),
        ("Plane Prüfungen, verwalte Noten und behalte Aufgaben und Termine im Blick. Auf dem Android-Smartphone kannst du offline arbeiten und bei Bedarf über Neon synchronisieren.",
         "Plan exams, track your grades and keep tabs on tasks and deadlines. Work offline on your Android phone and sync through Neon when you need to."),
        ("Installiere GradeVision über Google Play auf deinem Smartphone oder deiner Wear-OS-Uhr. Für den Webzugriff auf dem iPhone benötigst du ein Neon-Konto.",
         "Install GradeVision from Google Play on your phone or Wear OS watch. To use the web app on iPhone, you’ll need a Neon account."),
    ),
    "skynotes": (
        "SkyNotes", "apps",
        ("Handschriftliche Notizen", "Handwritten notes"),
        ("Schreibe mit dem Stift, zeichne Skizzen und ergänze PDFs direkt in deinen Notizen. Du kannst deine Notizbücher auf Android und am Desktop verwenden.",
         "Write with a pen, draw sketches and annotate PDFs in your notes. Use your notebooks on Android and desktop."),
        ("Öffne ein leeres Notizbuch oder importiere vorhandene Notizen aus Notewise. Für mehrere Geräte kannst du die Synchronisierung mit Google Drive einschalten.",
         "Start with a blank notebook or import existing notes from Notewise. Enable Google Drive sync to use your notes across devices."),
    ),
    "skyvideograbber": (
        "SkyVideoGrabber", "apps",
        ("Videos abspielen und speichern", "Play and save videos"),
        ("SkyVideoGrabber erkennt Medien beim Surfen. Du kannst Videos im eingebauten Player ansehen, ohne erneutes Kodieren speichern und geeignete Livestreams aufnehmen.",
         "SkyVideoGrabber detects media as you browse. Play videos with the built-in player, save them without re-encoding and record supported live streams."),
        ("Wähle das Paket für dein Betriebssystem und deine Prozessorarchitektur. Entpacke es und starte SkyVideoGrabber. Unter Linux nutzt die App die Medienbibliotheken des Systems.",
         "Choose the package for your operating system and processor. Extract it and launch SkyVideoGrabber. On Linux the app uses your system’s media libraries."),
    ),
    "ti-respire": (
        "TI-ReSpire", "apps",
        ("Editor für TI-Nspire", "Editor for TI-Nspire"),
        ("Schreibe TI-Basic am Computer, prüfe die Syntax und teste Funktionen im integrierten Rechner. Deine .tns-Dokumente lassen sich offline bearbeiten und per USB auf einen TI-Nspire CX II übertragen.",
         "Write TI-Basic on your computer, check syntax and test functions in the built-in calculator. Edit .tns documents offline and transfer them to a TI-Nspire CX II over USB."),
        ("Installiere das Paket für dein System. Öffne ein .tns-Dokument oder lege eine neue Bibliothek an. Einen angeschlossenen Taschenrechner brauchst du erst für die Übertragung.",
         "Install the package for your system. Open a .tns document or create a library. You only need to connect your calculator when you want to transfer files."),
    ),
}
