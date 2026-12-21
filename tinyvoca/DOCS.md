# Deine erste Ansage mit Kartoffel TinyVoca

Für den Einstieg reicht die voreingestellte Stimme `m10`. Du kannst sie später jederzeit wechseln. Wenn du bereits einen Sprachassistenten nutzt, lege zum Ausprobieren ein zweites Profil an. So kannst du beide Stimmen direkt vergleichen.

## Mit Assist verbinden

1. Starte **Kartoffel TinyVoca** und öffne das Protokoll. Sobald die App 73 Stimmen meldet, ist sie bereit.
2. Kopiere den **Hostnamen** von der Infoseite der App.
3. Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen** und wähle **Wyoming Protocol**.
4. Trage den kopierten Hostnamen und den Port `10250` ein. Die Verbindung läuft intern. Du brauchst keine Portfreigabe am Router.
5. Öffne unter **Einstellungen → Sprachassistenten** dein neues Profil. Wähle **Deutsch** und unter **Sprachausgabe** die neu hinzugefügte Wyoming-Stimme.
6. Probiere einen kurzen Satz aus, etwa „Guten Morgen! Heute wird es sonnig.“ Wenn dir die Stimme gefällt, kannst du das Profil deinem Home Assistant Voice PE zuweisen.

## Stimme und Leistung anpassen

Öffne in der App den Reiter **Konfiguration**. Speichere deine Änderungen und starte die App anschließend neu.

| Einstellung | Was du damit bestimmst |
| --- | --- |
| Standardstimme (`voice`) | Probiere zum Vergleich `m10` und `f01` aus. Eine im Assist-Profil ausdrücklich gewählte Stimme hat Vorrang. |
| CPU-Threads (`threads`) | Beginne mit einem Thread. Wenn die erste Ansage lange auf sich warten lässt, probiere zwei aus. |
| Zwischenspeicher (`cache_mib`) | Mit 0 bleibt der Speicher aus. Für wiederkehrende Ansagen kannst du bis zu 32 MiB Audiodaten im Arbeitsspeicher halten. |
| Modellprüfung (`model_check`) | Standardmäßig aktiv. Mit `false` und einem Neustart beendest du die tägliche Abfrage bei Hugging Face. |
| Protokoll (`log_level`) | `INFO` zeigt auch den Start der App. Mit `WARNING` oder `ERROR` erhältst du weniger Meldungen. |

Bei aktivem Zwischenspeicher bleiben Text und Ton im Arbeitsspeicher, bis neuere Ansagen sie verdrängen oder du die App neu startest. Die App schreibt die Ansagen weder ins Protokoll noch auf die Festplatte.

## Wenn die Antwort auf sich warten lässt

TinyVoca nimmt bis zu 1.500 Zeichen pro Ansage an. Ab 401 Zeichen teilt die App den Text vorzugsweise zwischen Sätzen auf. Bei langen Sätzen verwendet sie Satzzeichen oder Wortgrenzen. Nur Wörter mit mehr als 400 Zeichen werden getrennt.

Die App sendet die Abschnitte mit kurzen Pausen als einen Wyoming-Audiostream. Wann die Wiedergabe beginnt, hängt auch vom Abspielgerät und dessen Pufferung ab. Überlange Anfragen werden abgelehnt. Eigene Textgrenzen vorgeschalteter Assistenten gelten weiterhin.

Falls gar kein Ton kommt, prüfe zuerst das App-Protokoll und vergleiche den Hostnamen mit dem Eintrag in Wyoming. Der optionale Watchdog prüft, ob der Port erreichbar ist. Ob tatsächlich Ton zu hören ist, prüfst du am besten mit einer kurzen Ansage.

## Installation und Speicherbedarf

Die [Installation über den App-Store](https://github.com/wfa001/ha-tinyvoca#so-hörst-du-die-erste-ansage) benötigt Internetzugriff und kann einige Minuten dauern. Für die spätere Sprachausgabe genügt das lokale Netzwerk.

Für eine manuelle Installation entpackst du das Repository und kopierst den Ordner `tinyvoca` in die Freigabe `local_apps` (bei älteren Systemen `addons`). Die Datei `config.yaml` liegt dann direkt in `local_apps/tinyvoca/`. Suche im App-Store nach Updates und installiere die App unter **Lokale Apps**.

Die App-Version 0.2.1 wurde unter Home Assistant auf einem amd64-System erfolgreich gebaut und gestartet. Alle 73 Stimmen standen zur Verfügung.

Bei einem früheren Test mit zwei Stimmen benötigte der Python-Prozess für kurze Ansagen in der Spitze rund 630 MiB RAM. Der Speicherbedarf kann je nach Modellversion und Textlänge abweichen. Plane zusätzlich Speicher für Home Assistant und andere Apps ein.

## Zur bisherigen Stimme zurückkehren

Wähle dein bisheriges Assist-Profil und stoppe TinyVoca. Wenn du die App entfernen möchtest, lösche den zugehörigen Wyoming-Eintrag und deinstalliere die App. Andere Wyoming-Dienste kannst du behalten.

## Technische Angaben

Modell und Inferenzcode stammen von [SebastianBodza](https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-v0.6/tree/b4eecc2dbec76c85449f85801ef22d60a6b60b71) und stehen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Die App überträgt Mono-Audio mit 24 kHz und 16 Bit über [Wyoming](https://www.home-assistant.io/integrations/wyoming/).

## Modellversionen

Die App fragt beim ersten Start und danach alle 24 Stunden den öffentlichen Modellkatalog von SebastianBodza auf Hugging Face ab. Sie berücksichtigt stabile Versionsnummern wie v0.6 und v0.10. Im Protokoll stehen die installierte und die neueste gefundene Modellversion. Bei Verbindungsfehlern versucht sie es nach einer Stunde erneut. Die Sprachausgabe funktioniert auch offline.

Bei einer neueren Version erscheint einmalig eine dauerhafte Benachrichtigung in Home Assistant. Dafür benötigt die App Zugriff auf die Core-API. Nur der separate Prüfprozess erhält das Supervisor-Token. Die Anfrage an Hugging Face enthält weder das Token noch Sprachdaten. Mit `model_check: false` und einem Neustart schaltest du die Abfrage ab. Die App-Berechtigung bleibt bestehen.

Das Modell ist an die App-Version gebunden. Warte auf eine passende App-Version und installiere sie im App-Store. Lass automatische App-Updates ausgeschaltet, wenn du den Zeitpunkt selbst bestimmen möchtest.
