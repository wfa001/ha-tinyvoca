# Kartoffel TinyVoca für Home Assistant

Wähle aus 73 deutschen Stimmen die passende für dein Zuhause. Kartoffel TinyVoca liest Antworten von Assist vor und spricht auch die Texte deiner Automationen – vom Wetterbericht am Morgen bis zur Nachricht „Die Waschmaschine ist fertig“.

Die Sprache entsteht direkt auf deinem Home-Assistant-System. Nach der Installation funktioniert die Sprachausgabe auch ohne Internet. Eine Grafikkarte brauchst du dafür nicht.

Eine Ansage darf bis zu 1.500 Zeichen lang sein. TinyVoca teilt längere Texte automatisch auf und gibt sie mit kurzen Pausen als eine Ansage aus.

## So hörst du die erste Ansage

1. Öffne in Home Assistant **Einstellungen → Apps → App-Store** und wähle im Menü **Repositories**.
2. Füge `https://github.com/wfa001/ha-tinyvoca` hinzu.
3. Installiere **Kartoffel TinyVoca** und starte die App.
4. [Verbinde TinyVoca mit Assist und wähle deine Stimme](tinyvoca/DOCS.md#mit-assist-verbinden).

## Passt TinyVoca zu deinem System?

Die App läuft auf Home-Assistant-Systemen mit App-Store und einem 64-Bit-Prozessor von Intel oder AMD (`amd64`). Sie verbindet sich über das Wyoming-Protokoll mit Home Assistant. Deine bisherige Spracherkennung kannst du weiterverwenden.

Für häufige Ansagen lässt sich ein Zwischenspeicher aktivieren. Dann kann TinyVoca denselben Satz mit derselben Stimme erneut abspielen, ohne ihn noch einmal zu berechnen.

## Wie wechsle ich das Sprachmodell?

Öffne unter **Einstellungen → Apps → Kartoffel TinyVoca → Weboberfläche öffnen** die Modellverwaltung. Dort siehst du die geladene Version, kannst eine Quelle prüfen und das Modell ohne Neustart wechseln. Standard ist `SebastianBodza/Kartoffel-TinyVoca-Small` auf `main`.

Die tägliche Prüfung meldet neue kompatible Revisionen. Du entscheidest, wann du sie aktivierst. Die Sprachausgabe läuft lokal. Bei Prüfungen und Downloads erhält Hugging Face Angaben zur Modellquelle. Texte und Audiodaten bleiben lokal.

[Anleitung und Einstellungen](tinyvoca/DOCS.md) · [Versionshinweise](tinyvoca/CHANGELOG.md)

## Wie verbessere ich die Aussprache?

Öffne die Weboberfläche der App und ergänze unter **Aussprache** geschriebenen Text und gewünschte Aussprache. Änderungen gelten nach dem Speichern sofort für neue Ansagen, ohne Update oder Neustart. Die beiden bisherigen Korrekturen für Home Assistant und ID.3 sind als editierbare Standardwerte vorhanden. Eine Textvorschau zeigt das Ergebnis, während der Displaytext unverändert bleibt. [Ausführliche Anleitung](tinyvoca/DOCS.md#eigene-aussprache).

## Sprachmodell und Stimmen

Alle 73 deutschen Stimmen sprechen mit neutralem Ausdruck. Wähle mit `voice` eine Standardstimme wie `f01` oder `m10`. Wenn du im Assist-Profil eine andere Stimme auswählst, hat diese Vorrang.

Die App verwendet [Kartoffel-TinyVoca v0.6 von SebastianBodza](https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-Small) unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
