#!/usr/bin/env python3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve(); V28=HERE.parents[1]
T=V28/'tables'; F=V28/'figures'; F.mkdir(exist_ok=True)
d=pd.read_csv(T/'V28_ResolutionRobustness_TargetLevel.csv')

# Main four-panel budget figure: medians above, worst below; resolution varies by column.
fig,axes=plt.subplots(2,2,figsize=(10.5,6.5),sharex='col')
for j,res in enumerate(['3x3','5x5']):
    for fam,ls,marker in [('Norway residential','-','o'),('Boulder public/shared','--','s')]:
        g=d[(d.resolution==res)&(d.family==fam)].groupby('k').agg(local_med=('oracle_loss','median'),dev_med=('transferred_loss','median'),local_worst=('oracle_loss','max'),dev_worst=('transferred_loss','max')).reset_index()
        lab='Norway' if fam.startswith('Norway') else 'Boulder >=30 d'
        axes[0,j].plot(g.k,100*g.local_med,linestyle=ls,marker=marker,markevery=max(1,len(g)//7),label=f'{lab}: local floor')
        axes[0,j].plot(g.k,100*g.dev_med,linestyle=':',marker=marker,markevery=max(1,len(g)//7),label=f'{lab}: transferred')
        axes[1,j].plot(g.k,100*g.local_worst,linestyle=ls,marker=marker,markevery=max(1,len(g)//7),label=f'{lab}: local floor')
        axes[1,j].plot(g.k,100*g.dev_worst,linestyle=':',marker=marker,markevery=max(1,len(g)//7),label=f'{lab}: transferred')
    axes[0,j].set_title(f'{res} candidate lattice')
    for i in [0,1]:
        axes[i,j].axhline(5,linewidth=.8,linestyle='--')
        axes[i,j].axhline(10,linewidth=.8,linestyle='-.')
        axes[i,j].grid(True,alpha=.25)
    axes[1,j].set_xlabel('Candidate budget k')
axes[0,0].set_ylabel('Median Pareto loss (%)')
axes[1,0].set_ylabel('Worst-target Pareto loss (%)')
handles,labels=axes[0,0].get_legend_handles_labels()
fig.legend(handles,labels,loc='lower center',ncol=2,bbox_to_anchor=(0.5,-0.02),fontsize=8)
fig.tight_layout(rect=(0,0.10,1,1))
fig.savefig(F/'Fig1_ResolutionRobust_BudgetCurves.png',dpi=300,bbox_inches='tight')
plt.close(fig)

# Target-wise k=4 decomposition in a vertical two-panel layout for one-column readability.
fig,axes=plt.subplots(2,1,figsize=(5.2,7.2),sharex=False)
for ax,res in zip(axes,['3x3','5x5']):
    g=d[(d.resolution==res)&(d.k==4)]
    for fam,marker in [('Norway residential','o'),('Boulder public/shared','s')]:
        x=100*g[g.family==fam].oracle_loss; y=100*g[g.family==fam].selection_excess
        ax.scatter(x,y,marker=marker,alpha=.8,label=('Norway' if fam.startswith('Norway') else 'Boulder >=30 d'))
    ax.axvline(5,linewidth=.8,linestyle='--'); ax.axhline(5,linewidth=.8,linestyle='--')
    ax.set_title(f'{res} candidate lattice')
    ax.set_xlabel('Target-local compression floor at k=4 (%)')
    ax.set_ylabel('Transfer-selection excess at k=4 (pp)')
    ax.grid(True,alpha=.25); ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(F/'Fig2_ResolutionRobust_TargetwiseDecomposition_k4_vertical.png',dpi=300,bbox_inches='tight')
plt.close(fig)
print('V28 figures written')
