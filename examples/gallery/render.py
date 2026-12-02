#!/usr/bin/env python3
"""Rebuild the five labelled synthetic gallery examples from frozen CSVs.

No inference, new P values, FDR adjustment, clustering or gene annotation.
Dependencies: numpy, matplotlib. Sources use project-relative paths; no Skill
installation or private workspace is needed to reproduce these illustrations.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm, to_rgba
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Wedge
import numpy as np

from data_contract import read

ROOT = Path(__file__).resolve().parent
FONT = 'DejaVu Sans'
INK = '#28333B'
BLUE = '#57768D'
TEAL = '#427F75'
RUST = '#B47C72'
PALE = '#E9EEEF'
METHODS = {'MAGMA': BLUE, 'TWAS': TEAL, 'SMR': '#AD8666'}


def canvas():
    plt.rcParams.update({'font.family': FONT, 'font.size': 9.5, 'axes.labelsize': 10,
                         'axes.edgecolor': INK, 'text.color': INK, 'axes.labelcolor': INK,
                         'xtick.color': INK, 'ytick.color': INK, 'axes.linewidth': .7,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'svg.fonttype': 'none', 'pdf.fonttype': 42,
                         'mathtext.fontset': 'dejavusans', 'savefig.bbox': None})
    return plt.figure(figsize=(160 / 25.4, 100 / 25.4), facecolor='white')


def forest(fig, rows):
    ax = fig.add_axes([.25, .20, .45, .70])
    for y, row in enumerate(rows):
        x, lo, hi = [float(row[k]) for k in ['estimate', 'lower', 'upper']]
        colour = BLUE if row['cohort'] == 'Discovery' else RUST
        artist = ax.errorbar(x, y, xerr=[[x-lo], [hi-x]], fmt='o', ms=4.5, lw=1.2,
                             capsize=2, color=colour)
        assert np.allclose(artist.lines[0].get_xdata(), [x])
        segment = artist.lines[2][0].get_segments()[0]
        assert np.allclose(segment[:, 0], [lo, hi])
        value_label = f'{x:.2f} ({lo:.2f}, {hi:.2f})'.replace('-', '−')
        ax.text(1.10, y, value_label, transform=ax.get_yaxis_transform(),
                ha='left', va='center', fontsize=8.5)
    ax.text(1.10, -.88, 'Estimate (95% CI)', transform=ax.get_yaxis_transform(), fontsize=8.5)
    ax.set_yticks(range(len(rows)), [r['label'] for r in rows])
    ax.set_ylim(len(rows)-.4, -.6)
    ax.set_xlim(-.12, .75)
    ax.axvline(0, color='#A6B0B5', lw=.8, ls=(0, (3, 3)))
    ax.set_xlabel('Supplied effect estimate')
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0, pad=6)
    fig.legend(handles=[Line2D([], [], color=c, marker='o', label=l, lw=1) for c, l in
                        [(BLUE, 'Discovery'), (RUST, 'Validation')]], loc='lower center',
               bbox_to_anchor=(.51, .015), frameon=False, ncol=2, fontsize=8.5)


def enrichment(fig, rows):
    ordered = sorted(rows, key=lambda r: float(r['q']))
    ax = fig.add_axes([.38, .24, .56, .67])
    x = -np.log10([float(r['q']) for r in ordered])
    n = np.array([int(r['genes']) for r in ordered])
    dots = ax.scatter(x, np.arange(len(ordered)), s=n*6, color=TEAL, alpha=.9,
                      edgecolor='white', linewidth=.6)
    assert np.allclose(dots.get_offsets()[:, 0], x)
    assert np.allclose(dots.get_sizes() / 6, n)
    ax.axvline(-np.log10(.05), color='#A6B0B5', ls=(0, (3, 3)), lw=.8)
    ax.set_yticks(range(len(ordered)), [r['term'] for r in ordered])
    ax.set_ylim(len(ordered)-.5, -.8)
    ax.set_xlim(0, max(x)+.7)
    ax.set_xlabel('−log₁₀(supplied q value)')
    ax.tick_params(axis='y', length=0, pad=7)
    ax.spines['left'].set_visible(False)
    handles = [ax.scatter([], [], s=k*6, color=TEAL, edgecolor='white', label=str(k)) for k in [6, 12, 24]]
    fig.legend(handles=handles, title='Gene count', loc='lower center', bbox_to_anchor=(.64, .005),
               ncol=3, frameon=False, fontsize=8, title_fontsize=8, handletextpad=.4, columnspacing=1.4)


def circular(fig, rows):
    genes = list(dict.fromkeys(r['gene'] for r in rows))
    methods = list(METHODS)
    ax = fig.add_axes([.02, .08, .68, .84], aspect='equal')
    for row in rows:
        i, j = genes.index(row['gene']), methods.index(row['method'])
        angle = 90 - i * 360 / len(genes)
        colour = METHODS[row['method']] if int(row['support']) else PALE
        wedge = Wedge((0, 0), .96 + j*.24, angle-15.5, angle+15.5,
                      width=.20, facecolor=colour, edgecolor='white', lw=.6)
        ax.add_patch(wedge)
        assert np.allclose(wedge.get_facecolor(), to_rgba(colour))
    for i, gene in enumerate(genes):
        theta = np.deg2rad(90-i*360/len(genes))
        x, y = 1.59*np.cos(theta), 1.59*np.sin(theta)
        align = 'left' if x > .15 else 'right' if x < -.15 else 'center'
        ax.text(x, y, gene, ha=align, va='center', fontsize=8.8)
    ax.set_xlim(-2.20, 2.20);ax.set_ylim(-1.82, 1.82);ax.axis('off')
    fig.legend(handles=[Patch(facecolor=c, label=m) for m,c in METHODS.items()] +
                       [Patch(facecolor=PALE, label='Not flagged')],
               loc='center left', bbox_to_anchor=(.73, .52), frameon=False,
               labelspacing=1.3, fontsize=9)


def heatmap(fig, rows):
    genes = list(dict.fromkeys(r['gene'] for r in rows))
    tissues = list(dict.fromkeys(r['tissue'] for r in rows))
    values = np.full((len(tissues), len(genes)), np.nan)
    for row in rows:values[tissues.index(row['tissue']), genes.index(row['gene'])] = float(row['score'])
    cmap = LinearSegmentedColormap.from_list('restrained_diverging', ['#52768E', '#F6F5F1', '#B46F68'])
    ax = fig.add_axes([.18, .27, .62, .66])
    image = ax.pcolormesh(values, cmap=cmap, norm=TwoSlopeNorm(0, vmin=-3.5, vmax=3.5),
                         edgecolors='white', linewidth=.7, rasterized=False)
    assert np.allclose(np.array(image.get_array()).reshape(values.shape), values)
    ax.set_xticks(np.arange(len(genes))+.5, genes, rotation=50, ha='right', fontsize=8.5)
    ax.set_yticks(np.arange(len(tissues))+.5, tissues)
    ax.invert_yaxis();ax.tick_params(length=0, pad=5)
    for spine in ax.spines.values():spine.set_visible(False)
    cax = fig.add_axes([.84, .27, .022, .66])
    cb = fig.colorbar(image, cax=cax, ticks=[-3, 0, 3])
    cb.solids.set_rasterized(False);cb.outline.set_visible(False)
    cb.set_label('Supplied Z score', fontsize=9)


def manhattan(fig, rows):
    ax = fig.add_axes([.11, .20, .85, .72])
    chromosomes = sorted({int(r['chromosome']) for r in rows})
    offsets, centers, cursor = {}, [], 0
    for chrom in chromosomes:
        part = [r for r in rows if int(r['chromosome']) == chrom]
        start, stop = min(int(r['position']) for r in part), max(int(r['position']) for r in part)
        offsets[chrom] = cursor-start
        xx = np.array([int(r['position'])+offsets[chrom] for r in part])
        yy = -np.log10([float(r['p']) for r in part])
        scatter = ax.scatter(xx, yy, s=5, linewidths=0, color=BLUE if chrom % 2 else '#A6B1B8')
        assert np.allclose(scatter.get_offsets()[:, 1], yy)
        assert np.allclose(10.0 ** (-np.asarray(scatter.get_offsets()[:, 1], dtype=float)), [float(r['p']) for r in part], rtol=1e-12, atol=0)
        centers.append((xx.min()+xx.max())/2);cursor += stop-start+80000
    for row in rows:
        if row['label']:
            x = int(row['position'])+offsets[int(row['chromosome'])];y = -np.log10(float(row['p']))
            ax.scatter([x], [y], s=18, color=TEAL, linewidths=0, zorder=3)
            ax.annotate(row['label'], (x,y), xytext=(0,8), textcoords='offset points', ha='center', fontsize=8)
    ax.axhline(-np.log10(5e-8), color='#A6B0B5', lw=.8, ls=(0,(3,3)))
    ax.set_xticks(centers, [str(c) for c in chromosomes], fontsize=8)
    ax.set_xlim(-80000, cursor);ax.set_ylim(0, 13.5)
    ax.set_xlabel('Chromosome (illustrative positions)');ax.set_ylabel('−log₁₀(supplied P value)')


DRAW = {'forest': forest, 'enrichment': enrichment, 'circular': circular, 'heatmap': heatmap, 'manhattan': manhattan}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--outdir', type=Path, required=True)
    p.add_argument('--only', choices=list(DRAW), action='append')
    args = p.parse_args(argv);out = args.outdir.resolve();out.mkdir(parents=True, exist_ok=False)
    receipt = {'schema_version': 1, 'data_kind': 'synthetic', 'analysis_effect': 'none',
               'canvas_mm': [160, 100], 'font': FONT, 'examples': []}
    for kind in args.only or DRAW:
        source = ROOT/'data'/(kind+'.csv');before = source.read_bytes();rows = read(kind, source)
        fig = canvas();DRAW[kind](fig, rows)
        for ext in ['png', 'svg', 'pdf']:fig.savefig(out/(kind+'.'+ext), dpi=190.5, facecolor='white')
        assert source.read_bytes() == before
        with (out/(kind+'-displayed.csv')).open('w', newline='') as stream:
            w=csv.DictWriter(stream, fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        receipt['examples'].append({'id': kind, 'rows': len(rows), 'source_sha256': hashlib.sha256(before).hexdigest(),
                                    'artist_values_checked': True, 'qa': 'unreviewed',
                                    'files': {ext: {'path': kind+'.'+ext, 'sha256': hashlib.sha256((out/(kind+'.'+ext)).read_bytes()).hexdigest()} for ext in ['png','svg','pdf']}})
        plt.close(fig)
    (out/'render-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps({'examples': len(receipt['examples']), 'outdir': str(out), 'analysis_effect': 'none'}))


if __name__ == '__main__':main()
