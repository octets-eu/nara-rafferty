# Nara Rafferty Topples the Empire

A sniping campaign for the single-player game Star Wars Jedi Knight: Jedi Academy (2003), made with own game code on top of [OpenJK](https://github.com/JACoders/OpenJK). An unofficial, non-commercial fan project.

> [!IMPORTANT]
> **Without the bought game nothing works.** You must own Star Wars Jedi Knight: Jedi Academy and have its files on your Mac. You can buy it at [Steam](https://store.steampowered.com/app/6020/), [GOG](https://www.gog.com/game/star_wars_jedi_knight_jedi_academy) or on disc at [Amazon](https://www.amazon.com/Star-Wars-Jedi-Knight-Academy-Pc/dp/B0000A2MCN). Our app is not a game by itself: soldiers, weapons, movements and many sounds come from your copy. Without the four files `assets0.pk3` to `assets3.pk3` it does not start.

![A Rainy Day](docs/pictures/a-rainy-day.jpg)

Nara Rafferty robs the Empire and writes it all down in her journal. The book is the whole menu: chapters, briefings, notes, options.

![The journal](docs/pictures/journal.jpg)

## The chapters

- **Desert Village:** find Mon Mothma in a trading village in the desert, free her and bring her to the Falcon.
- **Night of the Giants:** giants and leaf spirits watch over a valley in the rainforest. The Empire wants them for a collection. Free them and see them home.
- **Empire Day:** thousands march through the rain, and a Grand Moff rides among them. Fight your way up a house, take the shot before he is out of reach, and leave from the roof.
- **A Rainy Day:** a pay ship of the Empire came down in the park of a marble town. Get the commander, clear the park and open the vault, loudly.
- **The Last Books:** the Empire burns books, the people of a green island hide five of them. Find them and get away with a borrowed ship.

## Download

**[Version 0.2.1, a tech pilot](https://github.com/octets-eu/nara-rafferty/releases)**, for Macs with an Apple chip (M1 or newer) and macOS 11 or newer. So far it has run on two Macs only.

0. First of all: buy and install Jedi Academy. Without it the app only asks for it and closes.
   - [Steam](https://store.steampowered.com/app/6020/): install it with Steam for the Mac, or with the Windows version of Steam in CrossOver.
   - [GOG](https://www.gog.com/game/star_wars_jedi_knight_jedi_academy): sold for Windows only. Install it in CrossOver, or with the Heroic Games Launcher.
   - [Disc](https://www.amazon.com/Star-Wars-Jedi-Knight-Academy-Pc/dp/B0000A2MCN), for Windows: install it in CrossOver, then the official update 1.01, which brings `assets3.pk3`.
1. Download `Nara-Rafferty-0.2.1.dmg`, open it, drag the app into Applications. To play you need only this file, the others on that page are for developers.
2. Open the app. macOS says it cannot check it: close the message, then System Settings, Privacy & Security, "Open Anyway". Only the first time.
3. The app looks for your Jedi Academy by itself: Steam, GOG, disc and the Mac App Store version, also in CrossOver, Wine and Heroic and on other disks. If it does not find it, it asks for the folder with `assets0.pk3` to `assets3.pk3`, usually `Jedi Academy/GameData/base`. It copies the files (1.2 GB) and changes nothing there. The original game itself does not have to run on the Mac.

All five chapters and the demo are playable. The thousands of soldiers in Empire Day are made on your Mac at the first start, out of the figures of your own Jedi Academy.

Test versions have a page more, **Workshop**, right after the first page of the book: "Measure this computer" walks through all levels by itself and shows the pictures per second, "Show the logs" opens the folder with the results. Nothing is sent anywhere. If you like to help, attach the file `measure_....txt` to an [issue](https://github.com/octets-eu/nara-rafferty/issues).

The files of Jedi Academy are neither in this repository nor in the download. Our maps only name its models, the game takes them from your copy. No mods are needed.

## Build it, change it

You need a Mac with an Apple chip, the command line tools of Xcode, cmake, Python 3.11 or newer, and here too your bought Jedi Academy: `setup.sh` stops without its files.

    git clone https://github.com/octets-eu/nara-rafferty.git
    cd nara-rafferty
    ./setup.sh <folder with assets0.pk3 to assets3.pk3>
    unzip only-for-developers-maps.zip -d game/base
    ./play.sh
    tools/installer/make_installer.sh <folder for the installer>

The compiled maps are not in the repository but on the [Releases page](https://github.com/octets-eu/nara-rafferty/releases) as `only-for-developers-maps.zip`. Unpack it in `game/base` before you start. To compile a map yourself you need q3map2 for Jedi Academy; `build.sh` shows how we run it in CrossOver.

- `code/openjk.patch` holds our changes to OpenJK. Change the code in `code/OpenJK`, `build_code.sh` and `build_engine.sh` build it, `build_code.sh` also writes the patch
- `docs/JOURNAL.md` holds the texts of the book, `tools/make_menus.py` puts them into the game
- `tools/make_*.py` write the levels, `tools/ui` paints the journal
- `docs/CONTROLS.md`: the keys

Changes are welcome as pull requests. This repository is filled from our workshop with every version, so a change you send appears with the next version and not by a merge. With a pull request you agree that your change comes under the licences below.

## Licences

- Scripts and descriptions: MIT, see `LICENSE`
- Changes to OpenJK in `code`: GNU General Public License 2, see `code/LICENSE.txt`
- Artwork, sounds, maps, story and the texts of the journal: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), copyright octets.eu, see `LICENSE-ART.md`. Name us, do not sell it, pass changes on under the same licence. Many of them build on CC0 material from [Poly Haven](https://polyhaven.com). Screenshots in `docs/pictures` can also show content of the game, which is not covered.
- The sounds of the book are made from recordings by [Kenney](https://www.kenney.nl) (RPG sounds, CC0)
- The voice of Nara Rafferty is AI-generated, with ElevenLabs and ByteDance Seed Audio. It is not in this repository, only in the finished game, and not under this licence: play it with the game and pass it on with it, but do not use it to train or develop AI models. The makers of these models have nothing to do with this project
- Nara Rafferty, Mon Mothma and Old Dougal are our own figures, made from the CC0 body data and pictures of MakeHuman by the scripts in `tools/nara`. Nothing in their files comes from the game; they move with the skeleton and the movements of your copy
- The figures of the giants level are inspired by the art of New Britain, New Ireland, the Sepik region and Vanuatu, see `tools/giants/CREDITS.md`

Jedi Academy was made by Raven Software and published by LucasArts and Activision. Star Wars, Jedi Knight and Jedi Academy belong to Lucasfilm and its licensors. This project is not made, supported or approved by Lucasfilm, Disney, Activision or Raven Software.
