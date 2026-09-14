#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json,platform,random,statistics,time,tempfile
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from DB.database_config import Base
from DB.entities import ContextDB,AlgorithmDB
from DB.context_repository import get_context_hierarchy
from DB.algorithm_repository import get_algorithms_by_contexts
from catalog.algorithm_catalog import AlgorithmCatalog
from Models.ObjectType import ObjectType

def pct(xs,p):
 x=sorted(xs); pos=(len(x)-1)*p/100; lo=int(pos); hi=min(lo+1,len(x)-1); f=pos-lo; return x[lo]*(1-f)+x[hi]*f

def stats(xs,prefix):
 return {prefix+'mean_ms':statistics.fmean(xs),prefix+'median_ms':statistics.median(xs),prefix+'stdev_ms':statistics.stdev(xs) if len(xs)>1 else 0,prefix+'p95_ms':pct(xs,95)}

def run(n, n_types, depth, active, seed, reps, queries):
 rng=random.Random(seed); eng=create_engine('sqlite:///:memory:'); Base.metadata.create_all(eng); S=sessionmaker(bind=eng); db=S()
 ctx=[]
 for i in range(depth):
  c=ContextDB(NAME_C=f'C{i}',PARENT_ID_C=(ctx[-1].ID_C if ctx else None));db.add(c);db.flush();ctx.append(c)
 rec=[]
 for i in range(n):
  lev=rng.randrange(depth); rec.append({'NAME_A':f'A{i}','CONTEXT_ID_A':ctx[lev].ID_C,'CONTEXT_NAME_A':ctx[lev].NAME_C,'INPUT_TYPE_A':f'T{rng.randrange(n_types)}','OUTPUT_TYPE_A':f'T{rng.randrange(n_types)}','COST_A':1.0})
 db.bulk_insert_mappings(AlgorithmDB,rec);db.commit(); ids=get_context_hierarchy(db,ctx[active].ID_C)
 cold=[]; warm=[]; visible_n=None; cat=None
 qnames=[f'T{rng.randrange(n_types)}' for _ in range(queries)]
 for _ in range(reps):
  t=time.perf_counter_ns(); rows=get_algorithms_by_contexts(db,ids); c=AlgorithmCatalog();c.load_from_db(rows);c.get_by_input(ObjectType(qnames[0]));cold.append((time.perf_counter_ns()-t)/1e6); cat=c;visible_n=len(rows)
 for q in qnames:
  t=time.perf_counter_ns();cat.get_by_input(ObjectType(q));warm.append((time.perf_counter_ns()-t)/1e6)
 out={'algorithms_global':n,'object_types':n_types,'algorithms_context_visible':visible_n,'context_catalog_reduction_pct':100*(n-visible_n)/n}
 out.update(stats(cold,'cold_db_hierarchy_catalog_'));out.update(stats(warm,'warm_indexed_lookup_'));db.close();eng.dispose();return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--sizes',default='100,1000,10000,50000,100000');ap.add_argument('--seed',type=int,default=20260906);ap.add_argument('--reps',type=int,default=5);ap.add_argument('--queries',type=int,default=500);ap.add_argument('--out',default='experiments/sqlite_results');a=ap.parse_args();rows=[]
 for n in map(int,a.sizes.split(',')):
  nt=max(50,int(n**.5)*4);print('sqlite',n,flush=True);rows.append(run(n,nt,4,1,a.seed+n,a.reps,a.queries))
 out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 with (out/'sqlite_end_to_end.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 (out/'environment.json').write_text(json.dumps({'python':platform.python_version(),'platform':platform.platform(),'seed':a.seed,'reps':a.reps,'queries':a.queries},indent=2))
if __name__=='__main__':main()
