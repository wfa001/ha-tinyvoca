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

Modell und Inferenzcode stammen von [SebastianBodza](https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-Small/tree/8999dbabae6f518ec075b91fc05e408ffce8c69a) und stehen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Die App überträgt Mono-Audio mit 24 kHz und 16 Bit über [Wyoming](https://www.home-assistant.io/integrations/wyoming/).

## Modellversionen

Öffne **Einstellungen → Apps → Kartoffel TinyVoca → Weboberfläche öffnen**. Oben siehst du die tatsächlich aktive Modellversion, das Repository, die Revision und den gekürzten Commit. Die App bringt Modell 0.6 mit. Die bisherige Standardquelle wird auf `SebastianBodza/Kartoffel-TinyVoca-Small` und `main` umgestellt. Individuelle Quellen bleiben erhalten.

1. Gib ein öffentliches Hugging-Face-Repository im Format `Anbieter/Name` und einen Branch, Tag oder Commit ein.
2. **Quelle prüfen** prüft Erreichbarkeit, Metadaten und Konfiguration. Die Gewichte werden dabei noch nicht geladen.
3. **Modell aktivieren** nutzt nach der Onlineprüfung eine passende lokale Kopie oder lädt das Modell herunter. Für eine ältere Version wie `v0.4` musst du die Rückstufung für diesen Wechsel bestätigen.
4. **Erneut herunterladen** lädt die Gewichte auch bei vorhandenem Cache neu. **Standard wiederherstellen** aktiviert den aktuellen Stand von `main` aus der Standardquelle. Beide Aktionen prüfen das Modell vor dem Wechsel.

Die App hält bis zu vier Downloads zusätzlich zum mitgelieferten Modell vor. Sie prüft Größe, SHA-256, Kompatibilität und eine Probesynthese. Bei Fehlern bleibt das laufende Modell aktiv. Details stehen im Dialog und im App-Protokoll. Die App startet mit dem gespeicherten Modell auch offline. Verwende vertrauenswürdige Quellen mit kompatibler `config.json` und `model.safetensors`. Die Inferenzsoftware kommt aus der App. Neue Architekturen können ein App-Update erfordern.

Alternativ kannst du unter **Konfiguration** die Startvorgaben `model_repository` und `model_revision` ändern und die App neu starten. Die App übernimmt geänderte Vorgaben einmalig. Die Weboberfläche speichert die aktive Auswahl separat. Unveränderte Startvorgaben überschreiben diese Auswahl beim Neustart nicht. Wyoming und die Assist-Profile bleiben bestehen.

Mit `model_check` prüft die App die aktive Quelle täglich auf Änderungen. Ein Hinweis installiert kein Modell. Bei Verbindungsfehlern folgt nach einer Stunde ein neuer Versuch.


## Eigene Aussprache

Öffne die Weboberfläche der App und dort **Aussprache**. Jeder Eintrag enthält geschriebenen Text, gewünschte Aussprache, optionale Schreibvarianten (mit | getrennt) sowie Aktivierung, Wortgrenzen und Groß-/Kleinschreibung. Speichern gilt sofort für neue Ansagen; laufende Ansagen bleiben unverändert. Die Textvorschau berücksichtigt auch noch nicht gespeicherte Änderungen.

Beim ersten Start werden Home Assistant → Houm Assistent und ID.3 → Eidii drei angelegt, mit den bisherigen Schreibvarianten. Vorhandene Ausspracheliste wird nicht überschrieben; eine leere Liste deaktiviert alle Korrekturen. Standardwerte wiederherstellen ersetzt eigene Einträge erst nach Bestätigung. Maximal 1000 Einträge beziehungsweise 128 KiB, bis zu 200 Zeichen pro Textfeld. Keine regulären Ausdrücke. Regeln beziehen sich auf den Originaltext; an derselben Stelle gewinnt der erste Eintrag. Der Displaytext wird nicht verändert.

Die Datei /data/pronunciation/rules.json gehört zu den persistenten App-Daten und wird mit einer vollständigen Sicherung dieser App erfasst. Schreibfehler lassen die bisher aktiven Regeln unverändert. Beschädigte gespeicherte Listen führen zu einer sichtbaren Startfehlermeldung statt stillschweigendem Zurücksetzen. Für die Wiederherstellung gezielt diese Datei aus einer geprüften App-Sicherung zurückholen.

Seit 0.5.1 liegt die Liste in einem eigenen, nur für den App-Benutzer lesbaren und beschreibbaren Ordner. Die alte Datei aus 0.5.0 wird einmalig übernommen, sofern noch keine neue Liste vorhanden ist; auch eine leere Liste bleibt erhalten. Der App-Prozess arbeitet weiterhin ohne Administratorrechte.
