import csv,glob,statistics,json,platform
from pathlib import Path
import matplotlib.pyplot as plt

def read(pattern):
 out=[]
 for f in glob.glob(pattern):
  with open(f) as h:
   for r in csv.DictReader(h): r['_src']=f;out.append(r)
 return out
cat=read('experiments/results_seed_*/scalability_cache_baseline.csv'); sql=read('experiments/sqlite_seed_*/sqlite_end_to_end.csv'); reuse=read('experiments/results_seed_*/reuse_specialization.csv')
def mean_for(rows,n,key): return statistics.fmean(float(r[key]) for r in rows if int(r['algorithms_global'])==n)
sizes=sorted(set(int(r['algorithms_global']) for r in cat)); out=Path('experiments/final');out.mkdir(exist_ok=True)
# summary table
summary=[]
for n in sizes:
 summary.append({'Algorithms':n,'Context reduction (%)':mean_for(cat,n,'context_catalog_reduction_pct'),'Candidate exposure reduction (%)':mean_for(cat,n,'candidate_exposure_reduction_pct'),'Warm lookup median (us)':mean_for(cat,n,'warm_median_us'),'Type-only scan median (us)':mean_for(cat,n,'type_only_scan_median_us'),'Cold in-memory build+lookup median (ms)':mean_for(cat,n,'cold_build_lookup_median_us')/1000,'Cold SQLite-to-catalog median (ms)':mean_for(sql,n,'cold_db_hierarchy_catalog_median_ms')})
with (out/'evaluation_summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=summary[0].keys());w.writeheader();w.writerows(summary)
# reuse deepest
reuse_sum=[]
for n in sizes:
 rs=[r for r in reuse if int(r['algorithms_global'])==n and int(r['active_level'])==3]
 reuse_sum.append({'Algorithms':n,'Inherited ratio (%)':statistics.fmean(float(r['inherited_component_ratio_pct']) for r in rs),'Local configuration ratio (%)':statistics.fmean(float(r['local_configuration_ratio_pct']) for r in rs),'Duplicate definitions avoided':statistics.fmean(float(r['duplicate_definitions_avoided']) for r in rs)})
with (out/'reuse_summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=reuse_sum[0].keys());w.writeheader();w.writerows(reuse_sum)
# figures default colors
plt.figure(figsize=(6.4,4.2));plt.plot(sizes,[mean_for(cat,n,'warm_median_us') for n in sizes],marker='o',label='CAPPERI indexed lookup');plt.plot(sizes,[mean_for(cat,n,'type_only_scan_median_us') for n in sizes],marker='o',label='Type-only linear scan');plt.xscale('log');plt.yscale('log');plt.xlabel('Global catalog size (Algorithms)');plt.ylabel('Median retrieval latency (microseconds, log scale)');plt.legend();plt.tight_layout();plt.savefig(out/'retrieval_scalability.png',dpi=600);plt.close()
plt.figure(figsize=(6.4,4.2));plt.plot(sizes,[mean_for(sql,n,'cold_db_hierarchy_catalog_median_ms') for n in sizes],marker='o');plt.xscale('log');plt.xlabel('Global catalog size (Algorithms)');plt.ylabel('Median cold SQLite-to-catalog latency (ms)');plt.tight_layout();plt.savefig(out/'cold_end_to_end_scalability.png',dpi=600);plt.close()
plt.figure(figsize=(6.4,4.2));plt.plot(sizes,[mean_for(cat,n,'candidate_exposure_reduction_pct') for n in sizes],marker='o');plt.xscale('log');plt.xlabel('Global catalog size (Algorithms)');plt.ylabel('Context-inappropriate candidate exposure prevented (%)');plt.tight_layout();plt.savefig(out/'candidate_exposure_reduction.png',dpi=600);plt.close()
# report
n=100000
r=next(x for x in summary if x['Algorithms']==n); rr=next(x for x in reuse_sum if x['Algorithms']==n)
text=f'''# CAPPERI final experimental evaluation\n\n## Frozen protocol\nThree independent deterministic seeds; global catalogs of {', '.join(map(str,sizes))} Algorithms; four context levels; active context at level 1 for filtering experiments; 500 sampled input-type queries per seed and catalog size. Cold SQLite measurements include context-hierarchy resolution, database retrieval, in-memory catalog construction, indexing, and the first lookup. Warm measurements isolate indexed next-step retrieval.\n\n## Main results\nAt 100,000 Algorithms, context scoping reduced the visible catalog by **{r['Context reduction (%)']:.2f}%** and prevented **{r['Candidate exposure reduction (%)']:.2f}%** of candidate exposures produced by the global type-only baseline. Median warm indexed retrieval was **{r['Warm lookup median (us)']:.2f} us**, compared with **{r['Type-only scan median (us)']/1000:.2f} ms** for a global linear type-only scan. Median cold in-memory catalog construction plus first lookup was **{r['Cold in-memory build+lookup median (ms)']:.2f} ms**; the more complete SQLite-to-catalog path required **{r['Cold SQLite-to-catalog median (ms)']:.2f} ms**.\n\nAt the deepest level of the four-level hierarchy, **{rr['Inherited ratio (%)']:.2f}%** of visible Algorithms were inherited on average, leaving **{rr['Local configuration ratio (%)']:.2f}%** to be declared locally. This corresponds to approximately **{rr['Duplicate definitions avoided']:.0f}** duplicate Algorithm definitions avoided at the 100,000-Algorithm scale.\n\n## Interpretation\nCandidate exposure is an objective proxy for decision burden and opportunities for context-inappropriate selection; it is not a measured human error rate or completion-time result. The synthetic workload isolates CAPPERI mechanisms and does not claim to reproduce a particular production workload. Absolute latency values are machine-dependent; scaling trends and relative behavior are the primary evidence.\n\n## Files\n- `evaluation_summary.csv`\n- `reuse_summary.csv`\n- `retrieval_scalability.png`\n- `cold_end_to_end_scalability.png`\n- `candidate_exposure_reduction.png`\n- per-seed raw CSV files remain under `experiments/results_seed_*` and `experiments/sqlite_seed_*`.\n'''
(out/'FINAL_EXPERIMENT_REPORT.md').write_text(text)
print(text)
