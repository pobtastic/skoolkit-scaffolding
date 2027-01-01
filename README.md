# SkoolKit-Scaffolding

This is a small script that I use, which sets up a default/ basic "starter" structure for a [SkoolKit][1] disassembly.

It is particularly specific for my own needs (for a start, every page loads `assets/analytics.js` from the site set in the config file; remove that line from `generate-templates/analytics.ref` if you don't have one).
If you're interested in using it, I suggest forking this repository and modifying it to meet your needs, deleting any unnecessary content (e.g. the GoCD pipelines).

## Setup

Python 3.11 or later is needed, along with SkoolKit and these packages:
```shell
$ pip install art jinja2 requests
```

Copy the example config file, then fill in your own details:
```shell
$ cp config.example.toml config.toml
```

`config.toml` is ignored by git, so your details stay out of the repository. They do appear in the files which are generated for each game.

If you use the GoCD pipelines, set `SKOOLKIT_ARCHIVE` on the agent as well as `SKOOLKIT_HOME`. It's the folder where the release stage puts a copy of the SkoolKit release it builds with.

## Usage

Run this from the root of the repository:
```shell
$ ./generate.py 
usage: generate.py [options] GAME

Creates a sample Skoolkit folder for a given game.

Options:
  -f FILE_DOWNLOAD      Set the file download link for the game.
  -m MANUFACTURER       Set the name of the company who manufactured the game.
  -mw MANUFACTURER_WIKI
                        Set the wiki page of the company who manufactured the game.
  -p POKE_DOWNLOAD      Set a poke file to be parsed.
  -w WIKI               Set the wiki page for the game.
  -y YEAR               Set the release year for the game (default: 1982).

$ ./generate.py -f https://www.worldofspectrum.org//pub/sinclair/games/s/Sherlock.tzx.zip \
    -m "Melbourne House" \
    -mw "https://en.wikipedia.org/wiki/Krome_Studios_Melbourne" \
    -w "https://en.wikipedia.org/wiki/Sherlock_(video_game)" \
    -y 1984 Sherlock
```

[1]: <https://skoolkit.ca/> "SkoolKit is a collection of utilities which can be used to disassemble ZX Spectrum games."
