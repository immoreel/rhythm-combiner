"""Reconstruct the physical connectivity of the KiCad 10 RS-274X subset used in this fabrication package."""
import numpy as np, xml.etree.ElementTree as ET, re, csv, itertools, math
from PIL import Image,ImageDraw
from pathlib import Path

assert __debug__
root=Path("fab")
def read(t):
    s=next(root.glob('rhythm-combiner-1u-'+t+'.*')).read_text()
    assert '%FSLAX46Y46*%' in s and '%MOMM*%' in s and s.strip().endswith("M02*")
    return s
xml=ET.parse("net.xml")
net={n.get('ref')+'.'+n.get('pin'):a.get('name') for a in xml.findall('.//net') for n in a.findall('node')}

assert len(net)==50
edge=read("Edge_Cuts")
xy=[(int(x)/1e6,-int(y)/1e6) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)(?:I-?\d+J-?\d+)?D0[12]',edge)]
assert len(xy)==5 and xy[0]==xy[-1] and set(xy)=={(0,0),(80,0),(0,22.15),(80,22.15)}
print("Closed 80 x 22.15 mm profile",min(x for x,y in xy),max(x for x,y in xy),min(y for x,y in xy),max(y for x,y in xy))
drills={};tools={}
for l in (root/'rhythm-combiner-1u.drl').read_text().splitlines():
 if l.startswith('T'):
  if 'C' in l:idx,val=l.split('C');tools[idx]=float(val)
  else:key=l
 if l.startswith('X'):
  x,y=l[1:].split('Y');pos=round(float(x)*1e6),-round(float(y)*1e6)
  assert pos not in drills
  drills[pos]='NPTH' if tools[key]==3.2 else 'PTH'
assert len(drills)==50 and list(drills.values()).count("PTH")==50
S=50
def trans(x,y):return round((x/1e6+1)*S),round((y/1e6+1)*S)
parent={}
def find(x):
    parent.setdefault(x,x)
    while x!=parent[x]:parent[x]=parent[parent[x]];x=parent[x]
    return x
def join(x,y):
    i,j=find(x),find(y)
    if i!=j:parent[max(i,j)]=min(i,j)
for side in ('F','B'):
    cu=read(side+'_Cu');assert '%LPC' not in cu
    im=Image.new('L',(82*S+1,25*S+1));draw=ImageDraw.Draw(im);ap={};pads={};pol=None;nflash=0
    for l in cu.splitlines():
        if l.startswith('%ADD'):
            num,kind,values=re.fullmatch(r'%ADD(\d+)([A-Za-z]+),(.*)\*%',l).groups()
            ap[num]=(kind,list(map(float,values.split('X'))))
        elif l.startswith('%TO.P,'):key='.'.join(l[6:-2].split(',')[:2])
        elif l.startswith('%TO.N,'):n=l[6:-2]
        elif l.startswith('D'):kind,pr=ap[l[1:-1]]
        elif l=='G36*':pol=[]
        elif l=='G37*':draw.polygon(pol,fill=1);pol=None
        elif l.startswith('X'):
            x,y,op=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',l).groups()
            pos=round(int(x),-2),round(-int(y),-2);a,b=trans(*pos)
            if pol is not None:pol.append((a,b))
            elif op=='3':
                assert n==net[key] and drills.get(pos)=="PTH" and pos not in pads,(key,n,net[key]);pads[pos]=key;nflash+=1
                if kind=='C':rx=ry=radius=pr[0]/2
                elif kind=='R':rx,ry=pr[0]/2,pr[1]/2;radius=0
                elif kind=='O':rx,ry=pr[0]/2,pr[1]/2;radius=min(rx,ry)
                else:assert kind=='RoundRect';radius=pr[0];rx=abs(pr[1])+radius;ry=abs(pr[2])+radius
                draw.rounded_rectangle((a-rx*S,b-ry*S,a+rx*S,b+ry*S),radius*S,fill=1)
            elif op=='1':
                assert kind=='C';r=pr[0]*S/2
                draw.line([last,(a,b)],fill=1,width=round(2*r))
                for i,j in [last,(a,b)]:draw.ellipse((i-r,j-r,i+r,j+r),fill=1)
            last=(a,b)
        else:assert l.startswith(('%','G01','G04','0 ','1,','4,','20,','M02')),l
    assert nflash==50 and set(pads.values())==set(net)
    mask=read(side+'_Mask');assert set(drills)=={(round(int(x),-2),round(-int(y),-2)) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D03',mask)}
    rows={}
    for pos,key in pads.items():
        x,y=trans(*pos); rows.setdefault(y,[]).append((x,key))
    previous=[];seq=0;seen=set()
    for y,row in enumerate(np.array(im)):
        ends=np.flatnonzero(np.diff(row));assert len(ends)%2==0 and row[0]==row[-1]==0
        now=[];ii=0
        for L,R in zip(ends[::2],ends[1::2]):
            seq+=1;idx=side+str(seq);now.append((L,R,idx))
            while ii<len(previous) and previous[ii][1]<=L:ii+=1
            j=ii
            while j<len(previous) and previous[j][0]<R:join(previous[j][2],idx);j+=1
            for x,key in rows.get(y,()):
                if L<x<=R:join(idx,key);seen.add(key)
        previous=now
    assert seen==set(net)
    print(side+': 50 X2 pad/net labels, 50 soldermask openings and all drill positions agree')
for a,b in itertools.combinations(net,2):assert (find(a)==find(b))==(net[a]==net[b]),(a,b,net[a],net[b])
print('Physical copper raster 20 um/pixel, connected through PTH centres before drilling: 1225 pad pairs verified; 0 opens, 0 shorts.')
print('Independent check of exported data. No test of finished boards, fabrication tolerances.')
