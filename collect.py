"""Copy explicitly selected regular files into a new evidence directory with SHA-256."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile


def collect(paths,destination):
    destination=Path(destination)
    if destination.exists():
        raise ValueError('destination already exists')
    parent=destination.parent.resolve(strict=True)
    with tempfile.TemporaryDirectory(dir=parent,prefix='.evidence-') as temporary:
        staged=Path(temporary)
        records=[]
        for number,path in enumerate(paths,1):
            path=Path(path)
            with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),'rb') as source:
                before=os.fstat(source.fileno())
                if not stat.S_ISREG(before.st_mode):
                    raise ValueError('only regular files are supported')
                output=staged/f'{number:04d}.bin'
                digest=hashlib.sha256()
                with output.open('xb') as target:
                    for chunk in iter(lambda:source.read(65536),b''):
                        digest.update(chunk)
                        target.write(chunk)
                after=os.fstat(source.fileno())
                if (before.st_size,before.st_mtime_ns,before.st_ctime_ns)!=(after.st_size,after.st_mtime_ns,after.st_ctime_ns):
                    raise ValueError('source changed during collection')
                records.append({'source_name':path.name,'artifact':output.name,'bytes':after.st_size,'sha256':digest.hexdigest(),'source_mtime_utc':datetime.fromtimestamp(after.st_mtime,timezone.utc).isoformat()})
        manifest={'collected_utc':datetime.now(timezone.utc).isoformat(),'artifacts':records}
        (staged/'manifest.json').write_text(json.dumps(manifest,indent=2))
        # Stage inside the destination filesystem, then publish only a complete bundle.
        if os.path.lexists(destination):
            raise ValueError('destination already exists')
        os.rename(staged, destination)
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination',required=True,type=Path)
    parser.add_argument('files',nargs='+',type=Path)
    args=parser.parse_args()
    try:
        result=collect(args.files,args.destination)
    except (ValueError,OSError) as error:
        parser.exit(2,f'{error}\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
