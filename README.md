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

## Wie erfahre ich von neuen Sprachmodellen?

Beim ersten Start und danach alle 24 Stunden prüft die App, ob SebastianBodza auf Hugging Face eine neue stabile Modellversion veröffentlicht hat. Für jede neue Version erscheint einmalig eine Benachrichtigung in Home Assistant. Im App-Protokoll siehst du, welche Version installiert und welche verfügbar ist.

Die Meldung bedeutet, dass ein neues Modell vorliegt. Bis es eine passende App-Version gibt, kannst du die bisherige Stimme wie gewohnt verwenden. Wenn du selbst entscheiden möchtest, wann das Modell wechselt, deaktiviere automatische App-Updates und installiere die passende Version im App-Store.

**Datenschutz** – Die App fragt nur den öffentlichen Modellkatalog ab. Deine Texte, Audiodaten und der Home-Assistant-Zugriffsschlüssel bleiben lokal. Für die Benachrichtigung nutzt die App die Core-API von Home Assistant.

**Prüfung abschalten** – Setze in der App-Konfiguration `model_check: false` und starte die App neu. Die [Sprachausgabe funktioniert weiterhin offline](tinyvoca/DOCS.md#modellversionen).

[Anleitung und Einstellungen](tinyvoca/DOCS.md) · [Versionshinweise](tinyvoca/CHANGELOG.md)

## Sprachmodell und Stimmen

Alle 73 deutschen Stimmen sprechen mit neutralem Ausdruck. Wähle mit `voice` eine Standardstimme wie `f01` oder `m10`. Wenn du im Assist-Profil eine andere Stimme auswählst, hat diese Vorrang.

Die App verwendet [Kartoffel-TinyVoca v0.6 von SebastianBodza](https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-v0.6) unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
