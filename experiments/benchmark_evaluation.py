#!/usr/bin/env python3
"""Reproducible synthetic evaluation for CAPPERI.

Measures:
1. indexed catalog retrieval vs a type-only linear-scan baseline;
2. context+type candidate reduction and prevented context-inappropriate exposures;
3. cold (catalog construction + first lookup) vs warm (indexed lookup) latency;
4. reuse-through-specialization metrics over controlled context depths.

The generator uses fixed seeds and does not claim to reproduce a specific real-world workload.
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
import random
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog.algorithm_catalog import AlgorithmCatalog
from Models.Algorithm import Algorithm
from Models.ObjectType import ObjectType


@dataclass(frozen=True)
class TaggedAlgorithm:
    algorithm: Algorithm
    level: int


def percentile(values, p):
    xs = sorted(values)
    if not xs:
        return float("nan")
    idx = (len(xs) - 1) * p / 100.0
    lo, hi = int(idx), min(int(idx) + 1, len(xs) - 1)
    frac = idx - lo
    return xs[lo] * (1-frac) + xs[hi] * frac


def summary_us(values):
    return {
        "mean_us": statistics.fmean(values),
        "median_us": statistics.median(values),
        "stdev_us": statistics.stdev(values) if len(values) > 1 else 0.0,
        "p95_us": percentile(values, 95),
        "p99_us": percentile(values, 99),
    }


def generate_catalog(n_algorithms: int, n_types: int, depth: int, seed: int):
    """Generate algorithms assigned uniformly across a single root-to-leaf hierarchy.

    At active level depth-1, all levels are visible. For experiments at shallower active
    levels, only algorithms whose declaration level <= active_level are context-visible.
    """
    rng = random.Random(seed)
    types = [ObjectType(f"T{i}") for i in range(n_types)]
    tagged = []
    for i in range(n_algorithms):
        inp = types[rng.randrange(n_types)]
        out = types[rng.randrange(n_types)]
        level = rng.randrange(depth)
        tagged.append(TaggedAlgorithm(Algorithm(f"A{i}", inp, out, 1.0), level))
    return types, tagged


def build_catalog(tagged, active_level):
    cat = AlgorithmCatalog()
    for item in tagged:
        if item.level <= active_level:
            cat.add_algorithm(item.algorithm)
    return cat


def time_call(fn, repetitions):
    vals=[]
    for _ in range(repetitions):
        t0=time.perf_counter_ns(); fn(); vals.append((time.perf_counter_ns()-t0)/1000.0)
    return vals


def benchmark_size(n, n_types, depth, active_level, seed, queries, cold_reps):
    types, tagged = generate_catalog(n, n_types, depth, seed)
    visible = [x.algorithm for x in tagged if x.level <= active_level]
    global_algs = [x.algorithm for x in tagged]
    cat = build_catalog(tagged, active_level)

    rng = random.Random(seed+1)
    qtypes = [types[rng.randrange(n_types)] for _ in range(queries)]

    # Warm CAPPERI lookup: already context-scoped and indexed.
    warm=[]
    # Baseline: global type-only compatibility by linear scan (no context restriction).
    baseline=[]
    global_counts=[]; capperi_counts=[]
    for q in qtypes:
        t0=time.perf_counter_ns(); cands=cat.get_by_input(q); warm.append((time.perf_counter_ns()-t0)/1000.0)
        capperi_counts.append(len(cands))
        t0=time.perf_counter_ns(); bc=[a for a in global_algs if a.input_type == q]; baseline.append((time.perf_counter_ns()-t0)/1000.0)
        global_counts.append(len(bc))

    # Cold catalog construction + one indexed lookup. Repeat with same deterministic records.
    cold=[]
    q=qtypes[0]
    for _ in range(cold_reps):
        t0=time.perf_counter_ns(); c=build_catalog(tagged, active_level); c.get_by_input(q); cold.append((time.perf_counter_ns()-t0)/1000.0)

    total_global=sum(global_counts); total_context=sum(capperi_counts)
    prevented=total_global-total_context
    row={
        "algorithms_global": n,
        "object_types": n_types,
        "context_depth": depth,
        "active_level": active_level,
        "algorithms_context_visible": len(visible),
        "context_catalog_reduction_pct": 100.0*(n-len(visible))/n,
        "candidate_exposures_type_only": total_global,
        "candidate_exposures_capperi": total_context,
        "context_inappropriate_exposures_prevented": prevented,
        "candidate_exposure_reduction_pct": 100.0*prevented/total_global if total_global else 0.0,
        "mean_candidates_type_only": statistics.fmean(global_counts),
        "mean_candidates_capperi": statistics.fmean(capperi_counts),
    }
    row.update({"warm_"+k:v for k,v in summary_us(warm).items()})
    row.update({"type_only_scan_"+k:v for k,v in summary_us(baseline).items()})
    row.update({"cold_build_lookup_"+k:v for k,v in summary_us(cold).items()})
    return row


def reuse_metrics(n, depth, seed):
    _, tagged=generate_catalog(n, max(100, n//20), depth, seed)
    rows=[]
    for active in range(depth):
        visible=[x for x in tagged if x.level <= active]
        inherited=[x for x in visible if x.level < active]
        local=[x for x in visible if x.level == active]
        rows.append({
            "algorithms_global": n,
            "context_depth": depth,
            "active_level": active,
            "visible_components": len(visible),
            "inherited_components": len(inherited),
            "local_components": len(local),
            "inherited_component_ratio_pct": 100.0*len(inherited)/len(visible) if visible else 0.0,
            "local_configuration_ratio_pct": 100.0*len(local)/len(visible) if visible else 0.0,
            "duplicate_definitions_avoided": len(inherited),
        })
    return rows


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--sizes', default='100,1000,10000,50000,100000')
    ap.add_argument('--queries', type=int, default=2000)
    ap.add_argument('--cold-reps', type=int, default=15)
    ap.add_argument('--depth', type=int, default=4)
    ap.add_argument('--active-level', type=int, default=1, help='0=root; lower levels inherit ancestors')
    ap.add_argument('--seed', type=int, default=20260906)
    ap.add_argument('--out', default=str(Path(__file__).parent/'results'))
    args=ap.parse_args()
    sizes=[int(x) for x in args.sizes.split(',')]
    rows=[]
    for n in sizes:
        n_types=max(50, int(n**0.5)*4)
        print(f'benchmark n={n} types={n_types}', flush=True)
        rows.append(benchmark_size(n,n_types,args.depth,args.active_level,args.seed+n,args.queries,args.cold_reps))
    out=Path(args.out); write_csv(out/'scalability_cache_baseline.csv', rows)
    reuse=[]
    for n in sizes:
        reuse.extend(reuse_metrics(n,args.depth,args.seed+n))
    write_csv(out/'reuse_specialization.csv', reuse)
    env={
        'python': platform.python_version(), 'platform': platform.platform(),
        'processor': platform.processor(), 'seed': args.seed, 'queries_per_size': args.queries,
        'cold_repetitions': args.cold_reps, 'sizes': sizes, 'depth': args.depth,
        'active_level': args.active_level,
    }
    (out/'environment.json').write_text(json.dumps(env, indent=2), encoding='utf-8')
    print(out)

if __name__=='__main__': main()
