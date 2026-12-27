"""Combine two reviewers' grades using local keys after independent rating."""
import argparse
import csv
import json
from pathlib import Path
import sys


def join(directory):
    result = {}
    for kind in ('opening','investigation1','investigation2'):
        keys=json.loads((directory/'repack'/(kind+'.key')).read_text())
        cols = ['confirmation'] if kind=='opening' else ['discovery','breadth']
        for reviewer in ('agy','claude'):
            seen=set()
            path=directory/(kind+'-review')/reviewer/'review.md'
            for line in path.read_text().splitlines():
                if not line.strip():
                    continue
                parts=line.split(maxsplit=len(cols)+1)
                label=parts[0]
                if label not in keys or label in seen or len(parts)!=len(cols)+2:
                    raise ValueError(f'invalid response in {path.name} for {kind}, {reviewer}: {line}')
                seen.add(label)
                r=result.setdefault(keys[label],{})
                for col,grade in zip(cols,parts[1:-1]):
                    field=reviewer+'_'+col
                    if field in r:
                        raise ValueError('duplicate review assignment')
                    r[field]=grade
                r[reviewer+'_'+cols[0]+'_note']=parts[-1]
            if seen!=keys.keys():
                raise ValueError('missing reviewer grades')
    for key,entry in sorted(result.items()):
        if len(entry)!=10:
            raise ValueError('incomplete cross-packet ratings')
        yield {'key':key,**entry}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    rows=list(join(parser.parse_args().directory))
    out=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
