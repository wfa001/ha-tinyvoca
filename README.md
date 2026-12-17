# Kartoffel TinyVoca für Home Assistant

Lokale deutsche Sprachausgabe für Assist über Wyoming. Die App für amd64 bietet 73 Stimmen, einen optionalen RAM-Cache und einstellbare CPU-Threads.

**Testversion 0.1.0** – Die Python-Anwendung wurde mit zwei Stimmen über Wyoming geprüft. Der Container-Build und der Test mit Home Assistant Voice PE stehen noch aus.

## Installation

Sobald das Repository öffentlich erreichbar ist, im Home-Assistant-App-Store unter **Repositories** die Adresse `https://github.com/wfa001/ha-tinyvoca` hinzufügen. Danach Kartoffel TinyVoca installieren. Für private Kopien die lokale Installation verwenden.

Die [Anleitung](tinyvoca/DOCS.md) beschreibt die Einrichtung, den Speicherbedarf und den Rückweg. Bei Installation über ein Repository den tatsächlichen Hostnamen der App für Wyoming verwenden. Port 10250 bleibt intern.

## Modell

Das Projekt verwendet [Kartoffel-TinyVoca v0.4 von SebastianBodza](https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-v0.4) unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Modell und Inferenzcode werden beim Containerbau aus einer festgelegten Revision geladen.
