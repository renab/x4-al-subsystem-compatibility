"""Check generator output without changing the live game or local source."""
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
from tempfile import TemporaryDirectory
import shutil,subprocess,sys

root=Path(__file__).resolve().parent
name='renab_al_subsystem_compat'
meta=ET.parse(root/name/'content.xml').getroot()
version=meta.get('version')
assert meta.get('enabled')=='0' and meta.get('id')==name
assert meta.find("dependency[@id='ws_2437198154']").get('version')=='351'
def contents(folder):
    return {p.relative_to(folder).as_posix():p.read_bytes() for p in (folder/name).rglob('*') if p.is_file()}
payload=contents(root)
with TemporaryDirectory() as work:
    out=Path(work)
    shutil.copyfile(root/'generate.py',out/'generate.py')
    subprocess.run([sys.executable,'-B',str(out/'generate.py')],check=True)
    built=contents(out)
    assert len(payload)==5 and len(built)==4
    assert payload=={**built,name+'/content.xml':payload[name+'/content.xml']}
    for data in built.values():
        doc=ET.fromstring(data)
        assert doc.tag=='diff'
        assert not any(item.tag in ('apply_attackstrength','set_turret_mode','create_order','cancel_order') for item in doc.iter())
        assert b'integrated="true"' not in data
archive=root/f'AL-Subsystem-Compatibility-{version[:-2]}.{version[-2:]}.zip'
if not archive.exists():
    with ZipFile(archive,'x') as z:
        for key,data in sorted(payload.items()):
            z.writestr(ZipInfo(key),data,compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(archive) as z:
    assert sorted(z.namelist())==sorted(payload)
    for key,data in payload.items():assert z.read(key)==data
print('PASS generator, runtime checks and archive',archive.name)
