#!/usr/bin/env python3
"""translator_saviansk.py
Tradutor básico entre Português <-> Saviansk (word-by-word com regras simples de plural e tempos).
Uso:
  - python3 translator_saviansk.py --mode pt2sav "eu fazer#past fogo"
  - python3 translator_saviansk.py --mode sav2pt "Ia drianuli krosk"
  - python3 translator_saviansk.py          # modo interativo
Notas importantes:
  - O tradutor faz mapeamento palavra-a-palavra baseado em dicionário (CSV).
  - Para indicar tempo ao traduzir PT->Saviansk, marque o verbo com sufixo:
        #past   -> passado (saviansk: +uli)
        #future -> futuro (saviansk: +x)
    Ex.: "fazer#past" -> "drianuli"
  - Plural PT->Sav: se a palavra em português terminar em 's' e o singular existir, será aplicada a regra de plural do Saviansk.
  - Para Saviansk->PT, o script detecta sufixos 'uli' (passado), 'x' (futuro) e plural 'l'.
  - Limitações: não é um tradutor sintático; frases complexas podem ficar incorretas. Use como ferramenta para aprender e padronizar o idioma.
"""

import argparse
import csv
import re
from pathlib import Path

# Paths padrão (espera-se que o CSV tenha sido criado em /mnt/data)
BASE_DIRS = [Path('./'), Path('/mnt/data')]
DICT_CSV = None
for d in BASE_DIRS:
    p = d / 'saviansk_dictionary_100.csv'
    if p.exists():
        DICT_CSV = p
        break

# Fallback dictionary embutido (se CSV não existir)
FALLBACK = {
    'eu':'ia','você':'koe','nós':'iany','ele':'on','ela':'on','vocês':'vy','eles':'ony',
    'ser':'prot','estar':'prot','ter':'instan','ir':'tuvan','fazer':'drian',
    'sol':'lonion','lua':'vitra','água':'nitxina','fogo':'krosk','terra':'gaska','guerra':'kroskion','paz':'lani'
}

# Carregar dicionário CSV (saviansk,português)
pt_to_sav = {}
sav_to_pt = {}
if DICT_CSV:
    with open(DICT_CSV, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sav = row['saviansk'].strip().lower()
            pt = row['português'].strip().lower()
            # normalizar pt: retirar explicações entre parênteses
            pt_norm = re.sub(r"\s*\(.*\)", '', pt).strip()
            pt_to_sav[pt_norm] = sav
            sav_to_pt[sav] = pt_norm
else:
    # usa fallback
    for k,v in FALLBACK.items():
        pt_to_sav[k] = v
        sav_to_pt[v] = k

# Mapas de verbos (a partir da conjugação CSV se existir)
CONJ_CSV = None
for d in BASE_DIRS:
    p = d / 'saviansk_conjugation.csv'
    if p.exists():
        CONJ_CSV = p
        break

verb_map_pt_to_sav = {}
verb_map_sav_to_pt = {}
if CONJ_CSV:
    with open(CONJ_CSV, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sav = row['verbo'].strip().lower()
            pt = row['significado_pt'].strip().split('/')[0].strip().lower()
            verb_map_sav_to_pt[sav] = pt
            # registrar infinitivo PT -> SAV (apenas uma vez)
            verb_map_pt_to_sav[pt] = sav
else:
    # fallback for main verbs
    for pt,sav in FALLBACK.items():
        if sav in ['prot','instan','tuvan','drian']:
            verb_map_pt_to_sav[pt] = sav
            verb_map_sav_to_pt[sav] = pt

# Regras de plural e tempos do Saviansk
def sav_pluralize(word: str) -> str:
    """Aplica regra de plural do Saviansk: se termina em 'n' substitui por 'u', depois adiciona 'l'."""
    if word.endswith('n'):
        base = word[:-1] + 'u'
    else:
        base = word
    return base + 'l'

def sav_is_plural(word: str) -> bool:
    return word.endswith('l')

def sav_depluralize(word: str) -> str:
    """Remove plural Saviansk: se termina em 'l', remove e, se a nova forma terminar em 'u' e não existir no dicionário, tenta converter 'u'->'n'."""
    if not word.endswith('l'):
        return word
    core = word[:-1]
    if core.endswith('u'):
        cand = core[:-1] + 'n'
        return cand
    return core

# Tempos: passado = +uli, futuro = +x
def sav_apply_tense(root: str, tense: str) -> str:
    if tense == 'past':
        return root + 'uli'
    if tense == 'future':
        return root + 'x'
    return root

# Tradução PT -> Sav (word-by-word). Para indicar tempo em verbos use token#past ou token#future
import string

def translate_pt_to_sav(phrase: str) -> str:
    tokens = phrase.strip().split()
    out_tokens = []
    for t in tokens:
        # remover pontuação nas bordas
        prefix = ''
        suffix = ''
        m = re.match(r'(^[^\w]*)([\w#-]+)([^\w]*$)', t)
        if m:
            prefix, core, suffix = m.groups()
        else:
            core = t
        core_low = core.lower()
        # tratar marcação de tempo no token (ex: fazer#past)
        tense = None
        if '#' in core_low:
            parts = core_low.split('#')
            core_low = parts[0]
            if len(parts) > 1:
                if parts[1] in ('past','future'):
                    tense = parts[1]
        # tentativa direta
        sav = None
        if core_low in pt_to_sav:
            sav = pt_to_sav[core_low]
        else:
            # tentativas simples: singularizar (remover 's')
            if core_low.endswith('s') and core_low[:-1] in pt_to_sav:
                sav = pt_to_sav[core_low[:-1]]
                sav = sav_pluralize(sav)
            else:
                # verbo infinitivo mapping
                if core_low in verb_map_pt_to_sav:
                    sav = verb_map_pt_to_sav[core_low]
                else:
                    # tentar eliminar terminações portuguesas comuns para lematização muito simples
                    lem = re.sub(r'(o|a|os|as|ei|i|u|am|em|es|e)$','',core_low)
                    if lem and lem in pt_to_sav:
                        sav = pt_to_sav[lem]
        if sav is None:
            # não encontrado
            sav = f'[{core}]'
        # aplicar tempo se verbo e correspondente
        if tense and sav.startswith('[') is False:
            sav = sav_apply_tense(sav, tense)
        out_tokens.append(prefix + sav + suffix)
    return ' '.join(out_tokens)

def translate_sav_to_pt(phrase: str) -> str:
    tokens = phrase.strip().split()
    out_tokens = []
    for t in tokens:
        # extrair pontuação
        prefix = ''
        suffix = ''
        m = re.match(r'(^[^\w]*)([\w-]+)([^\w]*$)', t)
        if m:
            prefix, core, suffix = m.groups()
        else:
            core = t
        core_low = core.lower()
        # detectar tempo
        tense = None
        if core_low.endswith('uli'):
            tense = 'past'
            core_low = core_low[:-3]
        elif core_low.endswith('x') and not core_low.endswith('ox'):
            tense = 'future'
            core_low = core_low[:-1]
        # detectar plural
        is_pl = False
        if core_low.endswith('l'):
            is_pl = True
            core_low = sav_depluralize(core_low)
        # lookup
        pt = sav_to_pt.get(core_low)
        if not pt:
            pt = f'[{core}]'
        else:
            if is_pl:
                # forma plural simples (PT): adiciona 's' (padrão)
                pt = pt + 's'
            if tense == 'past':
                pt = pt + ' (passado)'
            if tense == 'future':
                pt = pt + ' (futuro)'
        out_tokens.append(prefix + pt + suffix)
    return ' '.join(out_tokens)

# Interface simples de linha de comando
def main():
    parser = argparse.ArgumentParser(description='Tradutor Saviansk <-> Português (básico)')
    parser.add_argument('--mode', choices=['pt2sav','sav2pt'], default='pt2sav', help='Direção da tradução')
    parser.add_argument('text', nargs='*', help='Texto a traduzir (entre aspas)')
    args = parser.parse_args()

    if not args.text:
        # modo interativo
        print('Modo interativo Saviansk Translator. Digite "exit" para sair.')
        while True:
            try:
                line = input('> ')
            except EOFError:
                break
            if not line:
                continue
            if line.strip().lower() in ('exit','quit'):
                break
            if args.mode == 'pt2sav':
                print(translate_pt_to_sav(line))
            else:
                print(translate_sav_to_pt(line))
        return

    text = ' '.join(args.text)
    if args.mode == 'pt2sav':
        print(translate_pt_to_sav(text))
    else:
        print(translate_sav_to_pt(text))

if __name__ == '__main__':
    main()