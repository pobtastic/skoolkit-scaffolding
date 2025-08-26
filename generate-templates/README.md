{{ game }} disassembly
{{ underline }}

A disassembly of the [Spectrum](https://en.wikipedia.org/wiki/ZX_Spectrum) game
[{{ game }}]({{ wiki }}).

Created using [SkoolKit](https://skoolkit.ca).

Browse the latest release:

* [{{ game }} disassembly](https://pobtastic.github.io/{{ machine_name }}/) (hexadecimal; mirror [here](http://skoolkit.arcadegeek.co.uk/{{ machine_name }}/))
* [{{ game }} disassembly](https://pobtastic.github.io/{{ machine_name }}/dec/) (decimal; mirror [here](http://skoolkit.arcadegeek.co.uk/{{ machine_name }}/dec/))

To build the current development version, first either install SkoolKit, or
make a clone of the [SkoolKit repository](https://github.com/skoolkid/skoolkit)
and point the environment variable SKOOLKIT_HOME at it. Then:

    $ utils/mkhtml.py

Disclaimer
----------

You will need to own the original game in order to disassemble the game code.

{{ year }} [{{ manufacturer }}]({{ manufacturer_wiki }})
