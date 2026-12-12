from pathlib import Path
import shutil,json,subprocess,sys
B=Path('/workspace/work/polish2206');SRC=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/aria-full-v276');assert not P.exists()
def cp(s,d):
 if Path(s).suffix.lower()in{'.png','.webp','.jpg','.jpeg','.ogg','.wav','.mp3','.webm','.onnx','.task'}:Path(d).symlink_to(Path(s).absolute());return d
 return shutil.copy2(s,d)
shutil.copytree(SRC,P,copy_function=cp,symlinks=True,ignore=shutil.ignore_patterns('build','.gradle','__pycache__','node_modules'));(P/'CANDIDATE-NOT-APPROVED.json').write_text(json.dumps(dict(approved=False,scope='Dec12 V284: rebuild only fullAria68 from unchanged hashed sources on current fe363bf production; no RinLunar/ElianAurora candidate changes included. Source/head/root/realinput qualification pending; no release approval.')))
for p in(P/'art-source/anatomy2206-calibration-probes').glob('*.png'):
 if p.is_symlink():old=p.resolve();p.unlink();shutil.copyfile(old,p)
subprocess.run([sys.executable,str(B/'integrate-reviewed-subset.py'),'--looks','aria','--approvals',str(B/'empty-approvals.json'),'--preview-root',str(P)],check=True)
subprocess.run([sys.executable,str(P/'tools/normalize-anatomy-density.py'),'--apply'],check=True)
s=(P/'tools/register-anatomy-roots.py').read_text().replace("for id,look in V['looks'].items():","for id,look in V['looks'].items():\n if id!='aria':continue")
sys.path.insert(0,str(P/'tools'));oldargv=sys.argv;sys.argv=['register-anatomy-roots.py','--reviewed-looks','aria'];exec(compile(s,str(P/'tools/register-anatomy-roots.py'),'exec'),dict(__file__=str(P/'tools/register-anatomy-roots.py')));sys.argv=oldargv
print('Built fullAria68 diagnostic candidate',P)
