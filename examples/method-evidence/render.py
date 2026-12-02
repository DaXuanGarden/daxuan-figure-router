#!/usr/bin/env python3
"""Render a labelled synthetic membership example from actual count output."""
from pathlib import Path
import json
from html import escape
root=Path(__file__).resolve().parent
result=json.loads((root/'counts.json').read_text())
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="300" viewBox="0 0 860 300">', '<rect width="860" height="300" fill="white"/>', '<g font-family="sans-serif" fill="#303638">']
def text(x,y,s,size=14):
 svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{escape(str(s))}</text>')
def rect(x,y,w,h,c):
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
text(20,25,'SYNTHETIC MEMBERSHIPS | no association tests',15)
text(20,55,'Overlapping method counts')
text(425,55,'Exclusive support-count stack')
mc=['#537E94','#B58454','#5E9387']; grade=['#CCD6D2','#8DB0A4','#3F706A']
for i,g in enumerate(result['groups']):
 y=100+i*85
 text(20,y,g['group'])
 for k,m in enumerate(result['methods']):
  n=g['method_counts'][m];rect(100,y-14+k*19,n*54,13,mc[k]);text(110+n*54,y-3+k*19,n,12)
 x=505
 for k in range(1,4):
  n=g['support_counts'][str(k)];rect(x,y-14,n*65,25,grade[k-1]);text(x+5,y+4,n,12);x+=n*65
 text(425,y,g['group'])
 text(505,y+38,f"union={g['union']}; zero-support={g['support_counts']['0']}",12)
text(20,277,'Counts may overlap; compare from a common baseline.',12)
text(425,277,'Segments: 1, 2, 3 methods; each object counted once.',12)
svg+=['</g>','</svg>'];(root/'preview.svg').write_text(''.join(svg))
