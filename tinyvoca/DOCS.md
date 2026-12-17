# Kartoffel TinyVoca 0.1.0

Deutsche Sprachausgabe für Assist über Wyoming. Nur für amd64. Die App verarbeitet Klartext mit 1 bis 400 Zeichen und berechnet eine Ansage zur Zeit. Audio beginnt nach vollständiger Berechnung. Keine Spracherkennung.

## Installation als lokale App

1. Freien Arbeitsspeicher innerhalb der HA-VM prüfen. Der lokale Testprozess erreichte etwa 630 MiB für kurze Ansagen. Container, längere Texte, parallele Dienste und Installation können mehr benötigen. Bei knappen Ressourcen vorerst nicht starten.
2. ZIP entpacken und den gesamten Ordner tinyvoca in die Freigabe local_apps kopieren. Bei älteren Installationen heißt die Freigabe addons. Die Datei config.yaml liegt direkt unter local_apps/tinyvoca/. Keine Dateien in der HA-Konfiguration ersetzen.
3. Unter Einstellungen → Apps den App-Store öffnen, im Menü nach Updates suchen und bei den lokalen Apps Kartoffel TinyVoca installieren. Für den Build werden Internetzugriff und freier Plattenplatz für Python, PyTorch und Modell benötigt. Die erste Installation kann mehrere Minuten dauern.
4. App manuell starten, Protokoll auf die Meldung über 73 Stimmen prüfen. Autostart und Watchdog erst nach erfolgreichem Test einschalten. Die TCP-Prüfung prüft die Erreichbarkeit des Ports.
5. Unter Einstellungen → Geräte & Dienste die Integration Wyoming Protocol hinzufügen. Als Host den auf der App-Infoseite angegebenen internen Hostnamen verwenden (üblicherweise local-tinyvoca), Port 10250. Keine Portfreigabe im LAN erforderlich.
6. In einem separaten Assist-Profil Deutsch und TinyVoca für die Sprachausgabe auswählen. Eine Ansage testen. Erst anschließend bei Bedarf dem Voice PE zuweisen. Das bisherige Profil behalten.

## Einstellungen

- voice wählt die Standardstimme. m10 ist voreingestellt. Eine ausdrücklich im Assist-Profil gewählte Stimme hat Vorrang.
- threads begrenzt PyTorch auf einen oder zwei Rechenthreads. Mit einem beginnen.
- cache_mib begrenzt die gespeicherten PCM-Audiodaten im RAM auf 0 bis 32 MiB. Standard 0. Bei aktivem Cache bleiben Texte und Ton bis zur Verdrängung oder zum Neustart im Prozess. Keine Speicherung auf Platte. Änderungen nach Speichern und Neustart wirksam.
- log_level wählt INFO, WARNING oder ERROR. Der Server protokolliert keine Ansagetexte.

## Rückweg

Vorheriges Assist-Profil auswählen, nur den neuen Wyoming-Eintrag entfernen und die App stoppen. Bei Bedarf deinstallieren. Andere Wyoming-Dienste unverändert lassen.

## Herkunft und Teststand

[Modell und Inferenzcode von SebastianBodza](https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-v0.4/tree/951ac56bb006e0b549ef8c0e214736c2d6c1a023), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Der Build lädt diese feste Revision. Ausgabe als 24 kHz Mono-PCM mit 16 Bit. Der Betrieb ist lokal. Kein HA-API-Token erforderlich.

Die Python-Anwendung wurde mit echtem Modell über eine lokale Wyoming-Verbindung getestet. Containerbau, Supervisor-Start und Voice PE sind noch offen. [Lokale Apps](https://contributors.home-assistant.io/apps/first-app/) und [Wyoming](https://www.home-assistant.io/integrations/wyoming/).
