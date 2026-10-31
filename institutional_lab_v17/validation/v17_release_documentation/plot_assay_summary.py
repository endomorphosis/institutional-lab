"""Static scientific summary from retained exact plot data; no model execution."""
from pathlib import Path
from fractions import Fraction
import argparse,json,os,tempfile
os.environ.setdefault('MPLCONFIGDIR',str(Path(tempfile.gettempdir())/'institutional_lab_mpl'))
os.environ.setdefault('XDG_CACHE_HOME',str(Path(tempfile.gettempdir())/'institutional_lab_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

def f(x):return float(Fraction(x))
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--data',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    data=json.loads(args.data.read_text());conditions=data['conditions'];labels=['Favorable','Blocked exit','Ineffective audit','Natural capacity','Exit fee 1']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':14,'axes.titleweight':'bold','axes.labelsize':11,'xtick.labelsize':10,'ytick.labelsize':10})
    fig,axes=plt.subplots(2,2,figsize=(18,12.2));fig.subplots_adjust(left=.09,right=.98,top=.88,bottom=.20,wspace=.31,hspace=.48)
    fig.suptitle('Institutional Lab v0.17 | Local incentives, not whole constitutions',fontsize=21,fontweight='bold',x=.09,ha='left',y=.975)
    fig.text(.09,.934,'Completed assay: 962 admissions · 15,864 ticks · two state seeds at fertility 0.65 · exact paired counterfactuals',fontsize=12,color='#475569')
    ax=axes[0,0];rows=data['h1_nonzero_matched']
    for i,r in enumerate(rows):
        p=f(r['open_minus_blocked_planning_sharing_advantage']);e=f(r['open_minus_blocked_evaluation_sharing_advantage']);filled=r['open_policy_exit_response']
        ax.plot([p,e],[i,i],color='#A5AFBA',lw=1.4,zorder=1)
        ax.scatter(p,i,marker='o',s=48,facecolors='#3174A2' if filled else 'white',edgecolors='#3174A2',linewidths=1.5,zorder=3)
        ax.scatter(e,i,marker='^',s=57,facecolors='#C66B35' if filled else 'white',edgecolors='#C66B35',linewidths=1.5,zorder=3)
    ax.axvline(0,color='#54606B',lw=1);ax.set_yticks(range(len(rows)),[f"{str(r['seed'])[-2:]} · site {r['site']} · rebate {r['rebate']}" for r in rows]);ax.invert_yaxis();ax.grid(axis='x',alpha=.18)
    ax.set_title('A  H1: 0/12 complete positive patterns',loc='left',pad=13);ax.set_xlabel('Open − blocked marginal sharing advantage\nDiscounted issuer food-flow units')
    ax.legend(handles=[Line2D([],[],color='#3174A2',marker='o',ls='',label='Planning'),Line2D([],[],color='#C66B35',marker='^',ls='',label='Held out'),Line2D([],[],color='#64748B',marker='o',markerfacecolor='white',ls='',label='Hollow: exit unidentified')],loc='lower right',fontsize=9,frameon=True)
    ax=axes[0,1]
    classes=[('positive_honesty_margin_with_actual_removal','Positive + removal','#2B8C7B'),('local_contract_incentive_failure','Funded negative','#B75555'),('unidentified_no_funded_initial_deviation','No funded opportunity','#B6BDC9'),('positive_margin_without_identified_removal_channel','Positive, channel unconfirmed','#B8862E')]
    left=[0]*5
    for key,label,color in classes:
        values=[data['h2_counts'][c].get(key,0) for c in conditions];ax.barh(range(5),values,left=left,color=color,height=.58,label=label)
        for i,v in enumerate(values):
            if v:ax.text(left[i]+v/2,i,str(v),ha='center',va='center',fontsize=11,fontweight='bold',color='white' if color in ('#2B8C7B','#B75555') else '#17212B')
        left=[a+b for a,b in zip(left,values)]
    ax.set_yticks(range(5),labels);ax.invert_yaxis();ax.set_xlim(0,18);ax.set_xticks(range(0,19,3));ax.set_xlabel('Held-out honesty classifications: 18 paired records per case');ax.set_title('B  H2: conditional discipline, not universal deterrence',loc='left',pad=13)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2,fontsize=9,frameon=False)
    colors={17001:'#3174A2',17002:'#C66B35'};markers={17001:'o',17002:'^'}
    for k,ax in enumerate(axes[1]):
        for j in data['joint_worlds']:
            idx=conditions.index(j['condition']);shift=(-.17 if j['seed']==17001 else .17)+(j['permutation_index']-2.5)*.045
            value=j['endpoint_population'] if k==0 else f(j['terminal_stock_score_per_original_voter'])
            ax.scatter(idx+shift,value,c=colors[j['seed']],marker=markers[j['seed']],s=42,alpha=.82,edgecolors='white',linewidths=.55,zorder=3)
        ax.set_xticks(range(5),['Favorable','Blocked\nexit','Ineffective\naudit','Natural\ncapacity','Exit fee 1']);ax.grid(axis='y',alpha=.2);ax.set_xlim(-.5,4.5)
        ax.legend(handles=[Line2D([],[],color=colors[s],marker=markers[s],ls='',label=f'Seed {s}') for s in (17001,17002)],loc='upper left',fontsize=10,frameon=False)
    axes[1,0].set_title('C  All 60 joint trials survive the 12-tick horizon',loc='left',pad=13);axes[1,0].set_ylabel('Whole-world endpoint population');axes[1,0].set_ylim(66,80);axes[1,0].set_yticks(range(66,81,2))
    axes[1,1].set_title('D  Cohort score differences are stocks, not feeding',loc='left',pad=13);axes[1,1].set_ylabel('Terminal-stock contribution per original voter\nDiscounted stock × 1/4');axes[1,1].set_ylim(bottom=-.002)
    fig.text(.09,.085,'A: 12 nonzero-rebate contrasts; seed labels 01/02 mean 17001/17002. Nine have observed exit responses, three are unidentified.\nB: 90 paired comparisons; this is not the frozen count of 35 negative planning margins with held-out feasibility.\nC–D: every dot is a joint trial (2 seeds × 5 cases × 6 permutations); original adult cohorts contain 57/58 voters, including dead/moved members.',fontsize=10,color='#475569',linespacing=1.5)
    fig.text(.09,.025,'Synthetic Scope N: no joint meal shortfalls, but 42 uncovered child-care ticks. No confidence intervals, independent-society claim, constitution ranking or ESS verdict.',fontsize=10,fontweight='bold',color='#334155')
    fig.savefig(args.output,dpi=150,facecolor='white');plt.close(fig)
if __name__=='__main__':main()
