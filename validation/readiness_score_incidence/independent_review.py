"""Recount the retained incidence tables with relational joins and the prior audit."""
from fractions import Fraction
import json
from pathlib import Path
import sqlite3

from validation.opening_exit_opportunity.assay import run

ROOT = Path(__file__).resolve().parents[2]


def review():
    report = json.loads((ROOT / 'validation/readiness_score_incidence/report.json').read_text())
    source = json.loads((ROOT / 'validation/migration_readiness_factorial/report.json').read_text())
    with sqlite3.connect(':memory:') as db:
        db.executescript('''
            CREATE TABLE route (c INTEGER,t INTEGER,h TEXT,g INTEGER,d INTEGER,s INTEGER,
                                PRIMARY KEY(c,t,h,g,d));
            CREATE TABLE move (c INTEGER,t INTEGER,h TEXT,g INTEGER,d INTEGER,a INTEGER,
                                PRIMARY KEY(c,t,h,g,a));
            CREATE VIEW opening AS
                SELECT c,t,h,g, CASE WHEN MAX(s)=1 THEN 'strict_advantage'
                             WHEN COUNT(s)<COUNT(*) THEN 'incomplete_comparisons'
                             ELSE 'no_strict_advantage' END AS stratum
                FROM route GROUP BY c,t,h,g;
        ''')
        for case_id, c in enumerate(source['cases']):
            rows = run(seed=c['seed'], environment=c['environment'])['rows']
            db.executemany('INSERT INTO route VALUES (?,?,?,?,?,?)', (
                (case_id,r['tick'],json.dumps(r['household']),r['origin'],r['destination'],
                 None if r['margin'] is None else int(Fraction(r['margin']) > 0))
                for r in rows))
            for p in c['phases']:
                for index, a in enumerate(p['arms']):
                    db.executemany('INSERT INTO move VALUES (?,?,?,?,?,?)', (
                        (case_id,p['tick'],json.dumps(m['household']),m['origin'],m['destination'],index)
                        for m in a['outcome']['moves']))
        orphaned = db.execute('''
            SELECT count(*) FROM move LEFT JOIN route USING (c,t,h,g,d)
            WHERE route.c IS NULL
        ''').fetchone()[0]
        if orphaned:
            raise ArithmeticError('Archived movement lacks a unique opening route')
        for i, arm in enumerate(report['arms']):
            edges = db.execute('''
                SELECT o.stratum, b.d, x.d, r0.s, r1.s, count(*)
                FROM opening o
                LEFT JOIN move b ON (b.c,b.t,b.h,b.g,b.a)=(o.c,o.t,o.h,o.g,0)
                LEFT JOIN move x ON (x.c,x.t,x.h,x.g,x.a)=(o.c,o.t,o.h,o.g,?)
                LEFT JOIN route r0 ON (r0.c,r0.t,r0.h,r0.g,r0.d)=(o.c,o.t,o.h,o.g,b.d)
                LEFT JOIN route r1 ON (r1.c,r1.t,r1.h,r1.g,r1.d)=(o.c,o.t,o.h,o.g,x.d)
                GROUP BY o.stratum,b.d,x.d,r0.s,r1.s
            ''', (i,)).fetchall()
            for stratum, counts in arm['by_opening_score'].items():
                terms = [(b,x,n) for s,b,x,_,_,n in edges if s == stratum]
                observed = dict(
                    stay_both=sum(n for b,x,n in terms if b is None and x is None),
                    added=sum(n for b,x,n in terms if b is None and x is not None),
                    lost=sum(n for b,x,n in terms if b is not None and x is None),
                    rerouted=sum(n for b,x,n in terms if b is not None and x is not None and b != x),
                    same_move=sum(n for b,x,n in terms if b is not None and b == x))
                if observed != counts:
                    raise ArithmeticError('Household transitions do not reproduce')
            for flag, name in ((1,'positive'),(0,'nonpositive'),(None,'missing')):
                route = arm['selected_destination_evidence']
                if (sum(n for _,b,x,_,after,n in edges if b is None and x is not None and after == flag)
                        != route['added'][name]
                    or sum(n for _,b,x,before,_,n in edges if b is not None and x is None and before == flag)
                        != route['lost'][name]
                    or sum(n for _,b,x,_,after,n in edges
                           if b is not None and x is not None and b != x and after == flag)
                        != route['rerouted_to'][name]):
                    raise ArithmeticError('Destination evidence does not reproduce')
        return db.execute('SELECT count(*) FROM opening').fetchone()[0]


if __name__ == '__main__':
    print(review(), 'opening household-phases verified across all eight arms')
