#!/usr/bin/env python3
# Copyright 2027 Paul Maddern (paul@arcadegeek.co.uk)

import argparse
import art
import os
import re
import requests
import stat
import sys
import tomllib
from datetime import date
from functools import reduce
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from skoolkit import tap2sna, error, SkoolKitError

CONFIG_FILE = 'config.toml'
CONFIG_KEYS = (
	'author',
	'email',
	'organisation',
	'company',
	'company_url',
	'site_url',
	'github_user',
	'source_repo',
	'deploy_path',
	'elastic_profile',
)

ENV_OPTIONS = {
	'loader': FileSystemLoader('generate-templates/'),
	'keep_trailing_newline': True,
	'undefined': StrictUndefined,
}
ENV = Environment(**ENV_OPTIONS)
# analytics.ref and bases.ref use {{ and }} for SkoolKit's own templates, so
# their placeholders are written as [[ name ]] instead.
SKOOLKIT_ENV = Environment(
	variable_start_string='[[',
	variable_end_string=']]',
	block_start_string='[%',
	block_end_string='%]',
	comment_start_string='[#',
	comment_end_string='#]',
	**ENV_OPTIONS
)


def load_config():
	try:
		with open(CONFIG_FILE, 'rb') as f:
			config = tomllib.load(f)
	except FileNotFoundError:
		sys.exit(f'{CONFIG_FILE} not found: copy config.example.toml to {CONFIG_FILE} and fill it in')
	except tomllib.TOMLDecodeError as e:
		sys.exit(f'{CONFIG_FILE} is not valid: {e}')
	missing = [key for key in CONFIG_KEYS if not config.get(key)]
	if missing:
		sys.exit(f'{CONFIG_FILE} has no value for: {", ".join(missing)}')
	config['site_url'] = config['site_url'].rstrip('/')
	config['this_year'] = date.today().year
	return config


def run(game, options):
	config = load_config()
	ENV.globals.update(config)
	SKOOLKIT_ENV.globals.update(config)

	art.tprint('Creating...')
	art.tprint(game)

	current_directory = os.getcwd()
	machine_name = reduce(lambda s, char: s.replace(char, ''), [' ', ':', "'", '"', '/'], game.lower())
	repository_name = game.lower().replace(' ', '-')
	game_dir = os.path.join(current_directory, machine_name)
	start_addr = 23296

	directories = []
	directories.append(game_dir)
	directories.append(os.path.join(game_dir, 'utils'))
	directories.append(os.path.join(game_dir, 'sources'))

	for dir in directories:
		try:
			os.mkdir(dir)
		except OSError as e:
			print(e)

	template = ENV.get_template('Makefile')
	filename = os.path.join(game_dir, 'Makefile')
	with open(filename, mode='w', encoding='utf-8') as message:
		message.write(template.render())
		print(f'... wrote {filename}')

	utils = {
		'build-disassembly': 'build-disassembly',
		'mkasm.py': 'mkasm.py',
		'mkhtml.py': 'mkhtml.py',
		'release': f'{machine_name}release',
		'skrunner.py': 'skrunner.py',
	}
	for i, name in utils.items():
		template = ENV.get_template(i)
		filename = os.path.join(game_dir, 'utils', name)
		content = template.render(
			game=game,
			machine_name=machine_name
		)
		with open(filename, mode='w', encoding='utf-8') as message:
			message.write(content)
			print(f'... wrote {filename}')
	for name in utils.values():
		filename = os.path.join(game_dir, 'utils', name)
		st = os.stat(filename)
		os.chmod(filename, st.st_mode | stat.S_IEXEC)

	for i in ['analytics.ref', 'bases.ref', 'pokes.ref']:
		env = ENV if i == 'pokes.ref' else SKOOLKIT_ENV
		filename = os.path.join(game_dir, 'sources', i)
		with open(filename, mode='w', encoding='utf-8') as message:
			message.write(env.get_template(i).render())
			print(f'... wrote {filename}')

	if options.poke_download:
		print()
		poke_file = requests.get(options.poke_download, timeout=5)
		if poke_file.ok:
			print('Poke file exists!')
			print('Parsing...')
			lines = poke_file.text.splitlines()
			output = []
			for line in lines:
				line = line.strip()
				if not line:
					continue
				if line.startswith('Y'):
					break
				if line.startswith('N'):
					output.append('')
					output.append(f'[Poke:{line[1:]}]')
				if line.startswith(('Z', 'M')):
					parts = line.split()
					_, _, poke, value, *_ = parts
					if int(value) <= 0xFF:
						output.append('<div>')
						output.append(f'  <code>POKE #N${int(poke):04X},#N${int(value):02X}</code>')
						output.append('</div>')
					else:
						output.append('<div>')
						output.append(f'  <code>POKE #N${int(poke):04X},<em>nn</em></code>')
						output.append('</div>')
			pokes_file = os.path.join(game_dir, 'sources', 'pokes.ref')
			with open(pokes_file, 'a') as f:
				f.write('\n'.join(output))
			print(f'... appended POKEs to {pokes_file}')
		else:
			print('Poke file not found')
		print()

	template = ENV.get_template('game.pipelines.gocd.txt')
	filename = os.path.join(current_directory, 'game.pipelines.gocd.yaml'.replace('game', machine_name))
	content = template.render(
		game=game,
		machine_name=machine_name
	)
	with open(filename, mode='w', encoding='utf-8') as message:
		message.write(content)
		print(f'... wrote {filename}')

	print()
	filename = os.path.join(game_dir, f'%s.t2s' % machine_name)
	if os.path.exists(filename):
		print(f'%s.t2s already exists ... skipping download' % machine_name)
	else:
		print(f'Trying: https://github.com/skoolkid/t2sfiles/blob/master/t2s/%s/%s.t2s' % (machine_name[0], repository_name))
		t2s_file = requests.get(f'https://raw.githubusercontent.com/skoolkid/t2sfiles/master/t2s/%s/%s.t2s' % (machine_name[0], repository_name), timeout=5)
		if t2s_file.ok:
			print('Download exists!')
			template = ENV.get_template('header.t2s')
			header = template.render(
				game=game,
				machine_name=machine_name
			)
			content = t2s_file.content
			with open(filename, mode='wb') as message:
				message.write(content)
			with open(filename) as old_message:
				t2s_old = old_message.readlines()
			with open(filename, mode='w', encoding='utf-8') as message:
				message.write(header + '\n')
				for line in t2s_old[:1] + [f'%s.z80\n\n' % game.replace(' ', '')] + t2s_old[1:]:
					if line.startswith('--start'):
						start_addr = int(re.search(r'\d+', line).group())
						message.write(re.sub(r'\d+', lambda x: f"0x{start_addr:04X}", line))
					else:
						message.write(line)
		else:
			print('File not found')
			template = ENV.get_template('game.t2s')
			content = template.render(
				file_download=options.file_download,
				game=game,
				machine_name=machine_name
			)
			with open(filename, mode='w', encoding='utf-8') as message:
				message.write(content)
		print(f'... wrote {filename}')

	print()

	for i in ['.dreleaserc', 'README.md']:
		template = ENV.get_template(i)
		filename = os.path.join(game_dir, i)
		content = template.render(
			game=game,
			machine_name=machine_name,
			manufacturer=options.manufacturer,
			manufacturer_wiki=options.manufacturer_wiki,
			start_addr=start_addr,
			underline='='*(len(game)+12),
			wiki=options.wiki,
			year=options.year
		)
		with open(filename, mode='w', encoding='utf-8') as message:
			message.write(content)
			print(f'... wrote {filename}')

	template = ENV.get_template('COPYING')
	filename = os.path.join(game_dir, 'sources', 'COPYING')
	html_writer = f'{machine_name}.py'
	if not os.path.exists(os.path.join(game_dir, 'sources', html_writer)):
		html_writer = ''
	content = template.render(html_writer=html_writer)
	with open(filename, mode='w', encoding='utf-8') as message:
		message.write(content)
		print(f'... wrote {filename}')

	for i in ['changelog.ref', 'game.ref', 'game.ctl']:
		template = ENV.get_template(i)
		filename = os.path.join(game_dir, 'sources', i.replace('game', machine_name))
		content = template.render(
			date=date.today().strftime('%Y%m%d'),
			game=game,
			machine_name=machine_name,
			manufacturer=options.manufacturer,
			start_addr=f"${start_addr:04X}",
			year=options.year
		)
		with open(filename, mode='w', encoding='utf-8') as message:
			message.write(content)
			print(f'... wrote {filename}')

	print()

	try:
		os.chdir(game_dir)
		tap2sna.main([f'@%s/%s.t2s' % (game_dir, machine_name)])
	except SkoolKitError as e:
		error(e.args[0])

	print()
	print('To build use:')
	print(f'sna2skool.py -H --ini ListRefs=2 -c sources/%s.ctl %s.z80 > sources/%s.skool && HTML_OPTS="-T dark -T wide -toOa" make html' % (machine_name, game.replace(' ', ''), machine_name))


###############################################################################
# Begin
###############################################################################
parser = argparse.ArgumentParser(
	usage='generate.py [options] GAME',
	description='Creates a sample Skoolkit folder for a given game.',
	formatter_class=argparse.RawTextHelpFormatter,
	add_help=False
)
parser.add_argument('game', help=argparse.SUPPRESS, nargs='?')
group = parser.add_argument_group('Options')
group.add_argument('-f', dest='file_download', default='',
			help='Set the file download link for the game.')
group.add_argument('-m', dest='manufacturer', default='Ultimate',
			help='Set the name of the company who manufactured the game.')
group.add_argument('-mw', dest='manufacturer_wiki', default='',
			help='Set the wiki page of the company who manufactured the game.')
group.add_argument('-p', dest='poke_download', default='',
			help='Set a poke file to be parsed.')
group.add_argument('-w', dest='wiki', default='',
			help='Set the wiki page for the game.')
group.add_argument('-y', dest='year', type=int, default=1982,
			help='Set the release year for the game (default: 1982).')
namespace, unknown_args = parser.parse_known_args()
if unknown_args or not namespace.game:
	parser.exit(2, parser.format_help())
run(namespace.game, namespace)
