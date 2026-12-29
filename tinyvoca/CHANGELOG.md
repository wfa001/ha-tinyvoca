# Version 0.5.1

- Ausspracheeinträge können auch nach dem Absenken der App-Rechte gespeichert werden. Eigener geschützter Datenordner, automatische Übernahme bestehender Listen und aussagekräftige Fehlerprotokolle.

# Version 0.5.0

- Ausspracheeinträge direkt in der App-Weboberfläche bearbeiten, aktivieren, löschen und als Textvorschau prüfen. Neue Ansagen übernehmen Änderungen sofort ohne Neustart.
- Die zwei bisherigen Korrekturen für Home Assistant und ID.3 werden beim ersten Start als editierbare Standardwerte angelegt. Eigene Regeln bleiben bei Updates erhalten.
- Dauerhafte, atomare Speicherung in /data/pronunciation.json, mit Schreibvarianten, Wortgrenzen und optionaler Groß-/Kleinschreibung. Keine regulären Ausdrücke oder verketteten Ersetzungen.

# Version 0.4.2

- ID.3, ID3 und ID 3 werden bei der Sprachausgabe als „Eidii drei“ gesprochen. Der angezeigte Text bleibt unverändert.

# Version 0.4.1

- In der Wyoming-Stimmauswahl zeigt Home Assistant für alle 73 Stimmen das jeweilige Kürzel wie `f03` oder `m10` an. Stimmen-IDs und Modell bleiben unverändert.

# Version 0.4.0

- Modellquelle und Revision frei wählen, prüfen, erneut laden und auf den Standard zurücksetzen.
- Aktive Version und Commit in der Weboberfläche sehen. Wechsel ohne Neustart mit Prüfsumme, Probesynthese, lokalem Cache und Bestätigung bei Rückstufungen.
- Neue Standardquelle Kartoffel-TinyVoca-Small auf `main` mit Modell 0.6. Die automatische Prüfung folgt der gewählten Quelle.

# Version 0.3.0

- Ansagen mit bis zu 1.500 Zeichen werden in Abschnitten von höchstens 400 Zeichen erzeugt und als ein Audiostream ausgegeben.
- Kurze Ansagen, Stimmen und Modellversion bleiben unverändert.

# Version 0.2.2

- Für die Sprachausgabe werden „Home Assistant“ und „Home Assistent“ als „Houm Assistent“ gesprochen. Der angezeigte Text bleibt unverändert.

# Version 0.2.1

- Die App meldet neue Modellversionen in Home Assistant. Die Installation bleibt manuell.
- Die abschaltbare Prüfung benötigt Internetzugriff und die Meldung nutzt die Core-API.

# Version 0.2.0

- Kartoffel TinyVoca v0.6 spricht mit neutralem Ausdruck. Deine eingestellte Stimme bleibt erhalten.

# Version 0.1.0

- Wähle aus 73 deutschen Stimmen für Assist und automatische Ansagen.
- Lass häufig verwendete Ansagen im Arbeitsspeicher bereithalten.
- Passe mit einem oder zwei CPU-Threads die Sprachausgabe an deinen Rechner an.
- Aktiviere bei Bedarf den Watchdog, damit Home Assistant die Erreichbarkeit der App überwacht.
