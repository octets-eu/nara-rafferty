NARA RAFFERTY TOPPLES THE EMPIRE
Version 0.1.1, a tech pilot. An unofficial fan project.

WITHOUT THE BOUGHT GAME NOTHING WORKS. You must own Star Wars Jedi Knight: Jedi Academy and have its files on this Mac, for example installed with Steam.

You need: a Mac with an Apple chip (M1 or newer), macOS 11 or newer, about 2 GB of room.

1. Drag "Nara Rafferty" into the folder Applications.
2. Open it. If macOS says it cannot check the app: close the message, open System Settings, Privacy & Security, scroll down and click "Open Anyway". Only the first time.
3. It looks for your Jedi Academy in the usual folder of Steam. If it does not find it, it asks for the folder with these four files of Jedi Academy: assets0.pk3, assets1.pk3, assets2.pk3, assets3.pk3. In the game's own folder they are in GameData/base. They are copied, nothing is changed there. The original game does not have to run on this Mac.
4. Choose a chapter in the book.

EMPIRE DAY DOES NOT WORK YET. The soldiers of the parade and the Grand Moff are made from the figures of your Jedi Academy, and the app cannot do that by itself yet. If you build the project yourself, setup.sh makes them (see the web page). "tools/installer/make_installer.sh --parts <folder>" puts them as dv_parade.pk3 beside the four files, and the app takes them from there.

THE PAGE "WORKSHOP", right after the first page of the book, belongs to the test versions. "Measure this Mac" walks through all levels by itself and shows how many pictures per second your Mac makes. Your checkpoints stay as they are. "Show the logs" opens the folder with the results. Nothing is sent anywhere.

Settings, checkpoints and logs: ~/Library/Application Support/Nara Rafferty
To remove everything: put the app and that folder into the Trash.

THE VOICE OF NARA IS AI-GENERATED, with ElevenLabs and ByteDance Seed Audio. Play it with the game and pass it on with the game. Do not use the recordings to train or develop AI models. The makers of these models have nothing to do with this project.

Source code, licences and changes: https://github.com/octets-eu/nara-rafferty
The engine is OpenJK (GPL version 2, github.com/JACoders/OpenJK) with our changes, which lie inside the app, Contents/Resources/licences. Our artwork, maps and texts: CC BY-NC-SA 4.0, copyright octets.eu.
Star Wars, Jedi Knight and Jedi Academy belong to Lucasfilm and its licensors, who did not make, support or approve this.
