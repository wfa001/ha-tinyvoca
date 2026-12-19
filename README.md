# Kartoffel TinyVoca für Home Assistant

Wähle aus 73 deutschen Stimmen die passende für dein Zuhause. Kartoffel TinyVoca liest Antworten von Assist vor und spricht auch die Texte deiner Automationen – vom Wetterbericht am Morgen bis zur Nachricht „Die Waschmaschine ist fertig“.

Die Sprache entsteht direkt auf deinem Home-Assistant-System. Nach der Installation funktioniert die Sprachausgabe auch ohne Internet. Eine Grafikkarte brauchst du dafür nicht.

Die App prüft täglich auf neue Modellversionen bei Hugging Face und informiert dich über die Home-Assistant-Core-API. Du kannst die Prüfung [abschalten](tinyvoca/DOCS.md#modellversionen). Das Modell wird nur mit einem App-Update ersetzt.

## So hörst du die erste Ansage

1. Öffne in Home Assistant **Einstellungen → Apps → App-Store** und wähle im Menü **Repositories**.
2. Füge `https://github.com/wfa001/ha-tinyvoca` hinzu.
3. Installiere **Kartoffel TinyVoca** und starte die App.
4. [Verbinde TinyVoca mit Assist und wähle deine Stimme](tinyvoca/DOCS.md#mit-assist-verbinden).

## Passt TinyVoca zu deinem System?

Die App läuft auf Home-Assistant-Systemen mit App-Store und einem 64-Bit-Prozessor von Intel oder AMD (`amd64`). Sie verbindet sich über das Wyoming-Protokoll mit Home Assistant. Deine bisherige Spracherkennung kannst du weiterverwenden.

Für häufige Ansagen lässt sich ein Zwischenspeicher aktivieren. Dann kann TinyVoca denselben Satz mit derselben Stimme erneut abspielen, ohne ihn noch einmal zu berechnen.

[Anleitung und Einstellungen](tinyvoca/DOCS.md) · [Versionshinweise](tinyvoca/CHANGELOG.md)

## Sprachmodell

Die App verwendet [Kartoffel-TinyVoca v0.6 von SebastianBodza](https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-v0.6) unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
