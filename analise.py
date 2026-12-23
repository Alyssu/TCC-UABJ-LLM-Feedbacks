from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import os
os.chdir(Path(__file__).resolve().parent)
d=pd.read_csv('dados/notas.csv')
rows=['Utilidade','Clareza','Adequação','Especificidade','Aprendizagem','Solução']
keys=[c for c in d if c.startswith('nota_')]
assert len(d)==120 and d[keys].isin(range(1,6)).all().all()
assert d.groupby(['avaliador','modelo','prompt']).size().tolist()==[15]*8
assert d.groupby(['questao','modelo','prompt']).feedback.nunique().eq(1).all()
assert d.questao.nunique()==15
X,Y=[v.set_index('feedback').sort_index()[keys] for _,v in d.groupby('avaliador')]
assert X.index.equals(Y.index) and X.index.nunique()==60
Path('resultados').mkdir(exist_ok=True)
os.chdir('resultados')
def export(t,name):
    t.to_csv(name+'.csv',decimal=',',sep=';',float_format='%.4f')
export(d.groupby('avaliador')[keys].agg(['mean','std']),'tabela3')
for campo,nome in [('modelo','tabela4'),('prompt','medias_prompts')]:
    m=d.groupby(['avaliador',campo])[keys].mean()
    m['media_geral']=m[keys[:5]].mean(axis=1)
    export(m,nome)
export(d.groupby(['avaliador',d.nota_solucao.ge(2).rename('solucao_ge_2')])[keys[:5]].mean(),'tabela5')
D=(X-Y).abs()
c=pd.DataFrame({'exata_pct':100*D.eq(0).mean(),'aproximada_pct':100*D.le(1).mean(),'divergencia_pct':100*D.ge(2).mean(),'diferenca_absoluta':D.mean()})
export(c,'indicadores')
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':11})
fig,ax=plt.subplots(figsize=(10,4))
x=np.arange(6)
for j,(col,label,color) in enumerate([('exata_pct','Concordância exata','#4472c4'),('divergencia_pct','Divergência ≥ 2 pontos','#ed7d31')]):
    v=c[col]
    bars=ax.bar(x+(j-.5)*.36,v,.36,label=label,color=color)
    ax.bar_label(bars,labels=[f'{z:.1f}%'.replace('.',',') for z in v],fontsize=9,padding=2)
ax.set_xticks(x,rows,rotation=18,ha='right')
ax.set(ylim=(0,100),ylabel='Percentual de pares (%)')
t=ax.twinx()
t.plot(x,D.mean(),'o-',color='#683a78',label='Diferença média absoluta')
t.set(ylim=(0,4),ylabel='Diferença (pontos)')
fig.legend(loc='upper center',ncol=3,fontsize=10)
fig.subplots_adjust(top=.84)
fig.savefig('concordancia.pdf',bbox_inches='tight')
plt.close()
fig,axes=plt.subplots(2,1,figsize=(10,7.7))
fig.subplots_adjust(hspace=.43,top=.87,left=.08,right=.99,bottom=.06)
cores=['#ce922f','#f1d49e','#c3c9cd','#90cfc9','#248e86']
for i,(ax,x) in enumerate(zip(axes,[X,Y]),1):
    assert x.isin(range(1,6)).all().all()
    counts=np.array([np.bincount(x[c].astype(int),minlength=6)[1:] for c in keys])
    assert (counts.sum(axis=1)==60).all()
    for j,color in enumerate(cores):
        bars=ax.bar(np.arange(6)+(j-2)*.171,counts[:,j],.164,color=color,label=f'Nota {j+1}')
        ax.bar_label(bars,padding=2,fontsize=10)
    ax.set(ylim=(0,60),xlim=(-.51,5.51),ylabel='Quantidade de avaliações')
    ax.set_xticks(range(6),rows,fontsize=11)
    ax.set_title(f'Avaliador {i}',loc='left',fontweight='bold',pad=11)
    ax.grid(axis='y',lw=.6,color='#d8dfe3')
    ax.set_axisbelow(True)
    ax.spines[['right','top']].set_visible(False)
    ax.tick_params(length=0,pad=6)
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=5,frameon=False,fontsize=12)
fig.savefig('distribuicao_vertical.pdf',bbox_inches='tight',pad_inches=.08)
