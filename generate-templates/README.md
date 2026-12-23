{{ game }} disassembly
{{ underline }}

A disassembly of the [Spectrum](https://en.wikipedia.org/wiki/ZX_Spectrum)
version of [{{ game }}]({{ wiki }}), created
using [SkoolKit](https://skoolkit.ca).

Decide which number base you prefer and then click the corresponding link below
to browse the latest release:

* [{{ game }} disassembly](https://{{ github_user }}.github.io/{{ machine_name }}/) (hexadecimal; mirror [here]({{ site_url }}/{{ machine_name }}/))
* [{{ game }} disassembly](https://{{ github_user }}.github.io/{{ machine_name }}/dec/) (decimal; mirror [here]({{ site_url }}/{{ machine_name }}/dec/))

To build the current development version of the disassembly, first obtain
[SkoolKit](https://github.com/skoolkid/skoolkit). Then:

    $ skool2html.py -H sources/{{ machine_name }}.skool

This builds the hexadecimal version. For decimal, use `-D` instead of `-H`.

To build an assembly language source file that can be fed to an assembler:

    $ skool2asm.py -H sources/{{ machine_name }}.skool > {{ machine_name }}.asm

Disclaimer
----------

You will need to own the original game in order to disassemble the game code.

{{ year }} [{{ manufacturer }}]({{ manufacturer_wiki }})
