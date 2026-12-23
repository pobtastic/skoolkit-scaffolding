# Copyright {{ this_year }} {{ author }} ({{ email }})
import art
import sys
import os

{{ machine_name.upper() }}_HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
{{ machine_name.upper() }}_SKOOL = '{}/sources/{{ machine_name }}.skool'.format({{ machine_name.upper() }}_HOME)

SKOOLKIT_HOME = os.environ.get('SKOOLKIT_HOME')
SKOOLKIT_TOOLS = "{}/tools".format(SKOOLKIT_HOME)
if SKOOLKIT_HOME:
    if not os.path.isdir(SKOOLKIT_HOME):
        sys.stderr.write('SKOOLKIT_HOME={}: directory not found\n'.format(SKOOLKIT_HOME))
        sys.exit(1)
    sys.path.insert(0, SKOOLKIT_HOME)
    from skoolkit import skool2asm, skool2html
else:
    try:
        from skoolkit import skool2asm, skool2html
    except ImportError:
        sys.stderr.write('Error: SKOOLKIT_HOME is not set, and SkoolKit is not installed\n')
        sys.exit(1)

sys.stderr.write("Found SkoolKit in {}\n".format(skool2html.PACKAGE_DIR))

def run_skool2asm():
    skool2asm.main(['-H'] + sys.argv[1:] + [{{ machine_name.upper() }}_SKOOL])

def run_skool2html():
    options = "-c Config/InitModule={}:publish -d {}/build/html".format(SKOOLKIT_TOOLS, {{ machine_name.upper() }}_HOME)
    art.tprint("{{ game }}")
    hex = '-H --ini ListRefs=2 -c Config/GameDir={{ machine_name }} --var pub=2'
    dec = '-D --ini ListRefs=2 -c Config/GameDir={{ machine_name }}/dec --var pub=4'
    skool2html.main(options.split() + hex.split() + sys.argv[1:] + [{{ machine_name.upper() }}_SKOOL])
    skool2html.main(options.split() + dec.split() + sys.argv[1:] + [{{ machine_name.upper() }}_SKOOL])
