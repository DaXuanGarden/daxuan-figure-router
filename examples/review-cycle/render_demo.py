#!/usr/bin/env python3
"""Render protocol examples from supplied tables, without statistical fitting.

Default data are explicitly synthetic. --input uses a caller-owned accepted
table; never copy private research inputs into a public Skill distribution.
Dependencies: matplotlib, numpy. The workflow tools use the standard library.
"""
from pathlib import Path
import argparse
import csv
import importlib.util
import json
import shutil

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.colors import to_rgba
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('comparison_demo_tools', ROOT / 'scripts/comparison.py')
cm = importlib.util.module_from_spec(spec);spec.loader.exec_module(cm)
COLORS = ['#E7EAED', '#55758D', '#B8757E', '#507C70']


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def read(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter='\t' if path.suffix in {'.tsv', '.txt'} else ','))


def figure(rows, kind, variant, refined, stem):
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'pdf.fonttype': 42, 'svg.fonttype': 'none'})
    fig = plt.figure(figsize=(183 / 25.4, 115 / 25.4))
    audit = {'kind': kind, 'variant': variant, 'refined': refined, 'source_row_count': len(rows)}
    if kind == 'forest':
        intervals = [(float(r['estimate']), float(r['lower']), float(r['upper'])) for r in rows]
        cohort = list(dict.fromkeys(r['cohort'] for r in rows))
        method = list(dict.fromkeys(r['method'] for r in rows))
        xlim = (min(-0.02, min(v[1] for v in intervals) - .04), max(v[2] for v in intervals) + .05)
        ax = fig.add_axes([.34, .23 if refined else .20, .60, .64 if refined else .70])
        observed = []
        for i, (r, (x, lo, hi)) in enumerate(zip(rows, intervals)):
            y = i if variant != 'C' else method.index(r['method']) + cohort.index(r['cohort']) * .23
            color = ['#55758D', '#B8757E'][cohort.index(r['cohort']) % 2]
            artist = ax.errorbar(x, y, xerr=[[x-lo], [hi-x]], fmt='s', ms=4, color=color, lw=.9, capsize=2)
            point = float(artist.lines[0].get_xdata()[0])
            segment = artist.lines[2][0].get_segments()[0]
            actual = [point, float(segment[0, 0]), float(segment[1, 0])]
            assert np.allclose(actual, [x, lo, hi], atol=1e-14, rtol=0)
            observed.append(actual)
            if variant == 'B':
                ax.text(xlim[1], y - .17, f'{x:.3f} ({lo:.3f}, {hi:.3f})', ha='right', va='bottom', fontsize=6.5)
        if variant != 'C':
            ax.set_yticks(range(len(rows)), [r['cohort']+' / '+r['method'] for r in rows])
        else:
            ax.set_yticks(np.arange(len(method)) + .115, method)
        ax.invert_yaxis()
        if variant != 'C':ax.set_ylim(len(rows)-.55,-.60)
        ax.set_xlim(xlim);ax.axvline(0, color='#8F9DA7', lw=.7, ls='--')
        ax.set_xlabel('Genetic correlation (supplied estimate and 95% CI)')
        handles = [Line2D([], [], color=['#55758D', '#B8757E'][i % 2], marker='s', lw=.8, label=c) for i, c in enumerate(cohort)]
        audit['observed_estimate_and_interval'] = observed
        audit['xlim'] = list(ax.get_xlim())
    else:
        genes = list(dict.fromkeys(r['gene'] for r in rows))
        tissues = list(dict.fromkeys(r['tissue_label'] for r in rows))
        assert len({(r['gene'], r['tissue_label']) for r in rows}) == len(rows)
        def flag(x):
            assert x.upper() in {'TRUE', 'FALSE'}
            return x.upper() == 'TRUE'
        flags = [(flag(r['twas_flag']), flag(r['smr_flag'])) for r in rows]
        values = np.full((len(tissues), len(genes)), np.nan)
        for r, (tw, sm) in zip(rows, flags):values[tissues.index(r['tissue_label']), genes.index(r['gene'])] = int(tw) + 2 * int(sm)
        ax = fig.add_axes([.26, .25 if refined else .20, .69, .63 if refined else .70])
        if variant == 'B':
            image = ax.pcolormesh(np.arange(len(genes)+1)-.5, np.arange(len(tissues)+1)-.5,
                                 values, cmap=ListedColormap(COLORS), norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],4), rasterized=False)
            ax.invert_yaxis()
            assert np.array_equal(np.ma.filled(image.get_array(), np.nan).reshape(values.shape), values, equal_nan=True)
        else:
            for r, (tw, sm) in zip(rows, flags):
                x, y = genes.index(r['gene']), tissues.index(r['tissue_label'])
                if variant == 'A':
                    expected_color=COLORS[int(tw)+2*int(sm)]
                    marker=ax.scatter(x, y, color=expected_color, marker='o', s=19, linewidths=0)
                    assert np.allclose(marker.get_offsets(), [[x,y]])
                    assert np.allclose(marker.get_facecolors(), [to_rgba(expected_color)])
                else:
                    expected_colors=[COLORS[1] if tw else COLORS[0],COLORS[2] if sm else COLORS[0]]
                    marker=ax.scatter([x-.13,x+.13], [y,y], color=expected_colors, marker='s', s=11, linewidths=0)
                    assert np.allclose(marker.get_offsets(), [[x-.13,y],[x+.13,y]])
                    assert np.allclose(marker.get_facecolors(), [to_rgba(c) for c in expected_colors])
            ax.set_xlim(-.5,len(genes)-.5);ax.set_ylim(len(tissues)-.5,-.5)
        ax.set_xticks(range(len(genes)), genes, rotation=65, ha='right', fontsize=7 if refined else 6.5)
        ax.set_yticks(range(len(tissues)), tissues, fontsize=7)
        ax.tick_params(length=0);ax.spines[['left','bottom']].set_visible(False)
        handles = [Patch(color=c, label=s) for c,s in zip(COLORS,['Neither','TWAS','SMR','Both'])] if variant != 'C' else [Patch(color=COLORS[1],label='TWAS'),Patch(color=COLORS[2],label='SMR')]
        audit['display_cells'] = [{'gene':r['gene'],'tissue':r['tissue_label'],'TWAS':tw,'SMR':sm} for r,(tw,sm) in zip(rows,flags)]
        audit['support_counts'] = {'TWAS':sum(tw for tw,sm in flags),'SMR':sum(sm for tw,sm in flags)}
        audit['artist_mapping_checked'] = True
    if refined:
        fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(.58,.99), frameon=False, ncol=len(handles), fontsize=7)
    else:
        ax.legend(handles=handles, loc='upper left', bbox_to_anchor=(0,1.15), frameon=False, ncol=1, fontsize=7)
    for ext in ['png','svg','pdf']:
        fig.savefig(stem.with_suffix('.'+ext), dpi=300, facecolor='white')
    plt.close(fig)
    write(stem.with_suffix('.artists.json'),audit)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path);p.add_argument('--kind',choices=['forest','evidence'],default='forest')
    p.add_argument('--outdir',type=Path,required=True)
    p.add_argument('--refine-run',type=Path,help='Rerender candidate A from its frozen comparison input')
    args=p.parse_args();out=args.outdir.resolve();out.mkdir(parents=True,exist_ok=False)
    if args.refine_run:
        run=args.refine_run.resolve();_,plan=cm.read_plan(run/'plan.json')
        source=cm.run_file(run,plan['input_file']);kind=plan['data_contract']['kind']
    else:
        kind=args.kind
        source=args.input.resolve() if args.input else out/'synthetic.tsv'
        if not args.input:
            assert kind=='forest','Supply an accepted evidence table for evidence mode'
            with source.open('w',newline='') as f:
                w=csv.writer(f,delimiter='\t');w.writerow(['cohort','method','estimate','lower','upper'])
                w.writerows([['Discovery','Method A',.24,.10,.38],['Discovery','Method B',.21,.14,.28],['Validation','Method A',.42,.16,.68],['Validation','Method B',.34,.19,.49]])
    suffix=source.suffix
    copied=out/('accepted'+suffix);shutil.copy2(source,copied);rows=read(copied)
    science={'input_state':'accepted_results','analysis_effect':'none','kind':kind,'row_count':len(rows),'rows':rows,
             'interpretation':'Supplied intervals' if kind=='forest' else 'Supplied TWAS/SMR flags; no recomputed FDR or evidence strength ranking'}
    analysis=out/'analysis.json';write(analysis,science)
    if not args.refine_run:
        forms={'A':('point_interval','grouped_rows'),'B':('point_interval','estimate_table'),'C':('point_interval','method_rows')} if kind=='forest' else {'A':('point','matrix'),'B':('tile','matrix'),'C':('point','two_method_tracks')}
        variants=[{'id':k,'title':v[1].replace('_',' ').title(),'form':v[0]+' '+v[1], 'style_family':'restrained-manuscript',
                   'rationale':'Compare supplied values using a different arrangement; preserve every source row',
                   'primary_skill':None,'helpers':[],'entry_point':'examples/review-cycle/render_demo.py',
                   'encoding':{'mark':v[0],'layout':v[1],'statistic':'effect_estimate' if kind=='forest' else 'matrix_values','uncertainty':'supplied_interval' if kind=='forest' else 'not_applicable'}} for k,v in forms.items()]
        brief={'schema_version':1,'title':('Caller-supplied accepted results' if args.input else 'Synthetic protocol example')+' / '+kind,
               'input_file':copied.name,'analysis_file':analysis.name,'language':'python','canvas_mm':[183,115],
               'data_contract':{'kind':kind,'data_origin':'caller_supplied' if args.input else 'synthetic','analysis_effect':'none','records':'all supplied rows','ordering':'source order','units':'genetic correlation' if kind=='forest' else 'gene by tissue support flags','reference':0 if kind=='forest' else None},
               'comparison_mode':'alternative_forms','variants':variants}
        write(out/'brief.json',brief);cm.plan_command(out/'brief.json',out/'comparison');run=out/'comparison';_,plan=cm.read_plan(run/'plan.json')
    variants=['A'] if args.refine_run else ['A','B','C'];receipts=[]
    for variant in variants:
        stem=out/('refined-'+variant if args.refine_run else variant)
        figure(rows,kind,variant,bool(args.refine_run),stem)
        receipt={'id':variant,'status':'rendered','preview':stem.with_suffix('.png').name,'svg':stem.with_suffix('.svg').name,'pdf':stem.with_suffix('.pdf').name,
                 'code':str(Path(__file__).resolve()),'analysis_file':analysis.name,'language':'python','canvas_mm':[183,115],
                 'data_sha256':plan['data_sha256'],'science_sha256':plan['science_sha256'],
                 'qa':{'status':'unreviewed','notes':'Artist/source checks passed; actual visual and native-export review still required'},
                 'note':'Shared legend moved to its own upper band; source rows and units preserved' if args.refine_run else 'Initial candidate',
                 'render_parameters':{'kind':kind,'variant':variant,'refined':bool(args.refine_run)}}
        receipts.append(receipt)
    write(out/'results.json',{'variants':receipts})
    if args.refine_run:write(out/'revision-receipt.json',receipts[0])
    else:cm.assemble_command(run/'plan.json',out/'results.json')
    print(json.dumps({'comparison_run':str(run),'output':str(out),'rows':len(rows),'synthetic':plan['data_contract'].get('data_origin')=='synthetic'}))


if __name__=='__main__':main()
