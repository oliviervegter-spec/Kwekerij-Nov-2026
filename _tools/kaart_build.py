"""Maakt de sectie 'Herkomst op de kaart' en zet die in index.html, vlak voor de rassen.
Gebruik: python3 kaart_build.py provincie_2024.geojson index.html   (grenzen: CBS/Kadaster, via cartomap/nl, map rd)"""
import json,re,sys
geo,page=sys.argv[1:3]
px=lambda X,Y:(round((X-118774)/200,1),round((619172-Y)/200,1))
prov={}
for f in json.load(open(geo))["features"]:
    n=f["properties"]["statnaam"]
    if n in("Groningen","Fryslân","Drenthe"):
        g=f["geometry"];P=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
        prov[n]="".join("M"+"L".join("%g %g"%px(*c[:2]) for c in r)+"Z" for p in P for r in p)
# nr, plaats + jaar, rijksdriehoek, rassen, naamlabel (x,y,anker), nummer (x,y)
PL=[
(1,"rond Loppersum, 1910–1920",(245650,594765),[("valkappel","Valkappel")],(634,18,"middle"),(625,24)),
(2,"Holwierde, ca. 1918",(254084,597942),[("groninger-pippeling","Groninger Pippeling")],(812,52,"start"),(695,38)),
(3,"Schildwolde, ca. 1930",(250058,583686),[("rode-pippeling","Rode Pippeling")],(812,106,"start"),(775,66)),
(4,"Noordbroek, ca. 1870 en 1875",(254234,579716),[("zoete-winterkroon","Zoete Winterkroon"),("groninger-kroon","Groninger Kroon")],(812,160,"start"),(790,122)),
(5,"Midwolde (Oldambt), ca. 1930",(263764,580081),[("willem-iii","Willem III")],(812,234,"start"),(800,178)),
(6,"Winschoten, ca. 1930",(265168,574198),[("veendammer-glorie","Veendammer Glorie")],(812,288,"start"),(800,236)),
(7,"Woudbloem, jaren tachtig",(245476,582116),[("woudbloemreinet","Woudbloem Renet")],(812,342,"start"),(800,300)),
(8,"Eelde, ca. 1875",(233740,572246),[("judine","Judine")],(588,250,"start"),(612,290)),
(9,"Bergum, 1943",(195391,578838),[("schone-van-iephof","Schone van Iephof")],(383,170,"middle"),(383,258)),
]
land="".join(f'<path class="pv pv{i}" d="{prov[n]}"/>' for i,n in enumerate(("Fryslân","Groningen","Drenthe")))
def town(n,X,Y,dx,dy,a):
    x,y=px(X,Y);return f'<circle class="st" cx="{x}" cy="{y}" r="3"/><text class="stt" x="{x+dx}" y="{y+dy}" text-anchor="{a}">{n}</text>'
towns=town("stad Groningen",233900,582000,-9,5,"end")+town("Assen",233900,556600,9,5,"start")
kx,ky=px(229083,573922)
def kw(lbl,s=1):
    t=f'<text class="kwt" x="{kx-6}" y="{ky+25}" text-anchor="end">Mijn kwekerij, Peize</text>' if lbl else ""
    return f'<rect class="kw" x="{kx-6*s}" y="{ky-6*s}" width="{12*s}" height="{12*s}" rx="2" transform="rotate(45 {kx} {ky})"/>{t}'
namen=nums=""
for nr,pl,rd,rs,(lx,ly,an),(nx,ny) in PL:
    x,y=px(*rd)
    if an=="middle": ld=f'<path class="ld" d="M{x} {y}L{lx} {ly+30}"/>'
    elif lx>800: ld=f'<path class="ld" d="M{x} {y}L{lx-8} {ly-5}"/>'
    else: ld=""
    t="".join(f'<a href="rassen/{i}/"><text class="rn" x="{lx}" y="{ly+k*21}" text-anchor="{an}">{n}</text></a>' for k,(i,n) in enumerate(rs))
    namen+=f'<g class="pl">{ld}<circle class="pt" cx="{x}" cy="{y}" r="6"/>{t}<text class="pn" x="{lx}" y="{ly+len(rs)*21-3}" text-anchor="{an}">{pl}</text></g>'
    nums+=f'<path class="ld" d="M{x} {y}L{nx} {ny}"/><circle class="pt" cx="{x}" cy="{y}" r="9"/><circle class="nb" cx="{nx}" cy="{ny}" r="25"/><text class="nt" x="{nx}" y="{ny+10}" text-anchor="middle">{nr}</text>'
# letter, plaats, rijksdriehoek, letter groot (x,y), letter klein (x,y), tekst
PK=[
("A","Leeuwarden",(182500,579400),None,(285,255),'Hovenier Johann Hermann Knoop legde hier de tuin Mariënburg aan en schreef er in 1758 zijn <i>Pomologia</i>, met 125 appelrassen. De <a href="rassen/princesse-noble/">Princesse Noble</a> staat er al in. <a href="blog/johann-hermann-knoop/">Lees zijn verhaal</a>'),
("B","Uithuizen",(241238,602854),None,(540,48),'In de borgtuin van de Menkemaborg staan Zijden Hempjes uit het tuinontwerp van 1923. Dat is de familie van het <a href="rassen/herfst-zijdenhempje/">Herfst Zijdenhempje</a>.'),
("C","Frederiksoord",(208845,539958),None,(454,396),'De Fruithof bewaart ongeveer 550 oude fruitrassen, waaronder de <a href="rassen/groninger-pippeling/">Groninger Pippeling</a> en de <a href="rassen/willem-iii/">Willem III</a>. Je kunt er vrij wandelen.'),
("D","Blauwestad",(264100,577000),(706,216),(700,350),'Het Park van Pomona heeft een boomgaard met zo’n 200 hoogstammen. Het park is genoemd naar een appel die ik ook kweek: de <a href="rassen/oranje-reinette-van-pomona/">Oranje Reinette van Pomona</a>.'),
]
# streken met van oudsher veel fruit; laatste veld = stralen van het gekleurde gebied
TE=[
("E","Het Bildt",(173100,587200),None,(215,128),'Hier wordt al sinds de zeventiende eeuw fruit geteeld. Sint Annaparochie was zo’n tweehonderd jaar de fruitplaats van Friesland. In het naburige Berlikum kwam in 1899 een veiling.',(34,26)),
("F","Loppersum",(245650,594765),(600,142),(490,112),'Rond 1875 was hier zo’n 50 hectare fruit: hoogstammen met bessenstruiken eronder. Veiling Pomona begon in 1902 in Eenum, vlakbij, en stond vanaf 1922 bij het spoor in Loppersum. Dit is ook de streek van de <a href="rassen/valkappel/">Valkappel</a>.',(34,26)),
("G","Paterswolde",(233489,574761),(612,212),(520,305),'Op de zandgrond bij Paterswolde en Eelde lag tussen 1885 en 1950 zo’n 40 hectare aardbeien. Ze gingen naar Groningen en Haren, en in tonnen naar de jamfabriek.',(24,18)),
("H","Ruinerwold",(214000,526800),None,(500,470),'Langs de Dokter Larijweg werden in 1928 zo’n 2000 perenbomen geplant. Er staan er nog ruim 1000, over een lengte van zeven kilometer.',(22,13)),
]
vlek="".join('<ellipse class="tv" cx="%g" cy="%g" rx="%d" ry="%d"/>'%(*px(*t[2]),*t[6]) for t in TE)
def letters(k,rad,fs):
    o=""
    for l,n,rd,g,kl,*_ in PK+TE:
        x,y=px(*rd);p=(g,kl)[k]
        if p: o+=f'<path class="ld" d="M{x} {y}L{p[0]} {p[1]}"/><circle class="st" cx="{x}" cy="{y}" r="{(3,7)[k]}"/>'
        a,b=p or (x,y)
        o+=f'<circle class="lk" cx="{a}" cy="{b}" r="{rad}"/><text class="lt" style="font-size:{fs}px" x="{a}" y="{b+fs*.36:.1f}" text-anchor="middle">{l}</text>'
        if k==0 and l not in "DFG": o+=f'<text class="stt" x="{a-15}" y="{b+5}" text-anchor="end">{n}</text>'
    return o
teelt="".join(f'<li><span>{t[0]}</span><div><b>{t[1]}</b><p>{t[5]}</p></div></li>' for t in TE)
plek="".join(f'<li><span>{l}</span><div><b>{n}</b><p>{t}</p></div></li>' for l,n,_,_,_,t in PK)
weet="".join(f"<li><div><b>{a}</b><p>{t}</p></div></li>" for a,t in [
("De Veendammer Glorie komt niet uit Veendam",'Boomkweker Kuiper kweekte de <a href="rassen/veendammer-glorie/">Veendammer Glorie</a> rond 1930 in Winschoten.'),
("Twee kronen uit één dorp",'De <a href="rassen/zoete-winterkroon/">Zoete Winterkroon</a> en de <a href="rassen/groninger-kroon/">Groninger Kroon</a> komen allebei uit een tuin in Noordbroek en werden door S.H. Brouwer verspreid. <a href="blog/twee-kronen-uit-noordbroek/">Lees het verhaal</a>'),
("Eén boom aan de Esweg",'De <a href="rassen/judine/">Judine</a> bleef bewaard dankzij één oude boom in Eelde, hemelsbreed zo’n vijf kilometer van mijn kwekerij. <a href="blog/judine-uit-een-pitje/">Lees het verhaal</a>'),
("In het Noorden heet hij anders",'De Princesse Noble heet in Groningen en Friesland Franse Kroon. De Bramley’s Seedling heet in Groningen en Drenthe <a href="rassen/bramleys-seedling/">Zedeling</a>.'),
])
lijst="".join(f'<li><span>{nr}</span><div>{" en ".join(f"""<a href="rassen/{i}/">{n}</a>""" for i,n in rs)}<small>{pl}</small></div></li>' for nr,pl,_,rs,_,_ in PL)
L=lambda xs:"".join(f'<li><a href="rassen/{i}/">{n}</a>{" <small>"+h+"</small>" if h else ""}</li>' for i,n,h in xs)
elders=L([("notarisappel","Notarisappel","Lunteren, Gelderland"),("glorie-van-holland","Glorie van Holland","Rockanje, Zuid-Holland"),("beurre-hardy","Beurré Hardy","Boulogne-sur-Mer, Frankrijk"),("bramleys-seedling","Zedeling (Bramley’s Seedling)","Southwell, Engeland"),("packhams-triumph","Packham’s Triumph","Molong, Australië")])
onb=L([(i,n,"") for i,n in(("bloemzoete","Bloemzoete"),("herfst-zijdenhempje","Herfst Zijdenhempje"),("koningspeer","Koningspeer"),("oranje-reinette-van-pomona","Oranje Reinette van Pomona"),("princesse-noble","Princesse Noble"),("winterrietpeer","Winterrietpeer"))])
html=f'''<!--KAART--><style>
.kaartvak{{margin-top:32px;background:var(--paper);border-radius:24px;padding:clamp(14px,2.5vw,28px)}}
.kaartvak svg{{display:block;width:100%;height:auto}}
.kaartvak text{{font-family:var(--body);fill:var(--ink)}}
.pv{{stroke:#fff;stroke-width:2;stroke-linejoin:round}}.pv0{{fill:#cfe0c6}}.pv1{{fill:#b7d1ab}}.pv2{{fill:#c3d9b8}}
.kaartvak .pvn{{font-size:19px;font-weight:700;fill:#47684d}}
.st{{fill:#47684d}}.kaartvak .stt{{font-size:14px;fill:#3d5a44}}
.kw{{fill:var(--accent);stroke:#fff;stroke-width:2}}.kaartvak .kwt{{font-size:14px;font-weight:700;fill:var(--accent)}}
.ld{{stroke:var(--ink);stroke-width:1;opacity:.5;fill:none}}
.pt{{fill:#c8355f;stroke:#fff;stroke-width:2}}
.kaartvak .rn{{font-size:17px;font-weight:700}}.kaartvak .pn{{font-size:14px;fill:var(--muted)}}
.kaartvak a:hover .rn{{text-decoration:underline}}
.nb{{fill:#c8355f;stroke:#fff;stroke-width:3}}.kaartvak .nt{{font-size:29px;font-weight:700;fill:#fff}}
.tv{{fill:#2f6b42;opacity:.24}}
.lk{{fill:var(--accent);stroke:#fff;stroke-width:2}}.kaartvak .lt{{font-weight:700;fill:#fff}}
.plek{{list-style:none;margin:16px 0 0;padding:0;display:grid;gap:18px}}
.plek li{{display:flex;gap:12px}}.plek span{{flex:none;width:26px;height:26px;border-radius:50%;background:var(--accent);color:#fff;font-weight:700;font-size:.85rem;display:grid;place-items:center}}
.plek p{{color:var(--muted);margin-top:2px}}.plek a{{color:var(--accent);font-weight:700;text-underline-offset:3px}}
.kaart-klein,.kaartlijst{{display:none!important}}
.kaartlijst{{list-style:none;margin:20px 0 0;padding:0;gap:12px}}
.kaartlijst li{{display:flex;gap:12px;align-items:flex-start}}
.kaartlijst span{{flex:none;width:26px;height:26px;border-radius:50%;background:#c8355f;color:#fff;font-weight:700;font-size:.85rem;display:grid;place-items:center}}
.kaartlijst a,.elders a{{font-weight:700;text-underline-offset:3px}}
.kaartlijst small{{display:block;color:var(--muted);font-size:.9rem}}
.elders{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:28px 48px;margin-top:32px}}
.elders h3{{font-size:1.3rem;font-weight:700;letter-spacing:-.02em}}
.elders ul:not(.plek){{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:6px}}
.elders small{{color:var(--muted);font-size:.95rem;margin-left:4px}}
@media (max-width:900px){{.kaartvak .kaart-groot{{display:none}}.kaartvak .kaart-klein{{display:block!important}}.kaartlijst{{display:grid!important}}}}
</style>
  <section id="herkomst">
    <div class="wrap">
      <span class="eyebrow">Herkomst op de kaart</span>
      <h2>Waar de rassen vandaan komen</h2>
      <p class="lead" style="margin-top:14px">Tien van de {21} rassen zijn in het Noorden gevonden, gekweekt of voor het eerst verspreid: acht in Groningen, één in Drenthe en één in Friesland. De donkere vlekken op de kaart zijn streken waar van oudsher veel fruit werd geteeld.</p>
      <div class="kaartvak">
        <svg class="kaart-groot" viewBox="-6 -8 1034 542" role="group" aria-label="Kaart van Groningen, Friesland en Drenthe met de plaats van herkomst van tien rassen">{land}{vlek}<text class="pvn" x="265" y="290" text-anchor="middle">Friesland</text><text class="pvn" x="512" y="135" text-anchor="middle">Groningen</text><text class="pvn" x="590" y="410" text-anchor="middle">Drenthe</text>{towns}{kw(1)}{letters(0,11,14)}{namen}</svg>
        <svg class="kaart-klein" viewBox="-6 -8 840 542" role="img" aria-label="Kaart van Groningen, Friesland en Drenthe. De nummers verwijzen naar de lijst eronder.">{land}{vlek}{kw(0,1.7)}{letters(1,25,29)}{nums}</svg>
        <ol class="kaartlijst">{lijst}<li><span style="background:var(--accent);border-radius:5px;transform:rotate(45deg) scale(.6)"></span><div>Mijn kwekerij<small>Peize</small></div></li></ol>
      </div>
      <div class="elders">
        <div><h3>Ook op de kaart</h3><ul class="plek">{plek}</ul></div>
        <div><h3>Oude fruitstreken</h3><ul class="plek">{teelt}</ul></div>
        <div><h3>Leuk om te weten</h3><ul class="plek">{weet}</ul></div>
      </div>
      <div class="elders" style="margin-top:44px">
        <div><h3>Van buiten het Noorden</h3><ul>{elders}</ul></div>
        <div><h3>Precieze herkomst onbekend</h3><ul>{onb}</ul></div>
      </div>
      <p class="source">Provinciegrenzen: CBS/Kadaster, vereenvoudigd.</p>
    </div>
  </section>
<!--/KAART-->
'''
s=open(page).read()
# miniatuur zonder tekst bovenaan de voorpagina, link naar de kaart
kort=lambda d:re.sub(r"-?\d+\.\d+",lambda m:"%d"%round(float(m[0])),d)
mini='<!--KAART-MINI--><a class="kaartmini" href="#herkomst" aria-label="Naar de kaart met de herkomst van de rassen"><svg viewBox="-6 -4 806 534" aria-hidden="true">'
mini+="".join(f'<path class="pv pv{i}" d="{kort(prov[n])}"/>' for i,n in enumerate(("Fryslân","Groningen","Drenthe")))
mini+=vlek+"".join('<circle class="st" cx="%s" cy="%s" r="6"/>'%px(*c) for c in ((233900,582000),(233900,556600)))
mini+="".join('<circle class="lk" cx="%s" cy="%s" r="12"/>'%((700,222) if q[0]=="D" else q[3] or px(*q[2])) for q in PK+TE)
mini+="".join('<circle class="pt" cx="%s" cy="%s" r="12"/>'%px(*q[2]) for q in PL)+kw(False,2)+'</svg></a><!--/KAART-MINI-->'
s,nm=re.subn(r'<!--KAART-MINI-->.*?<!--/KAART-MINI-->',lambda m:mini,s,flags=re.S)
if nm!=1: sys.exit("Markering <!--KAART-MINI--> niet gevonden in index.html")
s=re.sub(r'<!--KAART-->.*?<!--/KAART-->\n','',s,flags=re.S)
a='  <section id="rassen">'
assert s.count(a)==1
open(page,"w").write(s.replace(a,html+a))
