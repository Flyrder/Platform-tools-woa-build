import os, subprocess, pathlib, hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
gen=Path('out/gen')
gen.mkdir(parents=True,exist_ok=True)
def run(*args):
    subprocess.run(args,check=True)
protoc='src/protoc/bin/protoc.exe'
adb=Path('src/adb')
proto=adb/'fastdeploy/proto/ApkEntry.proto'
agent=adb/'fastdeploy/deployagent'
run(protoc,'-Isrc/adb/proto','--cpp_out=out/gen',*sorted((adb/'proto').glob('*.proto')))
run(protoc,'-Isrc/adb','--cpp_out=out/gen','--java_out=lite:out/gen',proto)
from sdk import android, d8
lite=Path('cache/javalite.jar')
if not lite.exists():
    run('curl.exe','-fsSL','--retry','3','https://repo.maven.apache.org/maven2/com/google/protobuf/protobuf-javalite/3.21.12/protobuf-javalite-3.21.12.jar','-o',lite)
if hashlib.sha256(lite.read_bytes()).hexdigest()!='cf678ab3fbc992f4b4654a86c03557c21904d635202b67688fcb2eca442c2d40':
    raise ValueError('Wrong protobuf runtime')
run('javac','--release','8','-cp',f'{android};{lite}','-d','out/classes',*sorted((agent/'src').rglob('*.java')),*sorted(gen.rglob('*.java')))
run('jar','cf','out/classes.jar','-C','out/classes','.')
run('java','-cp',d8,'com.android.tools.r8.D8','--release','--min-api','24','--lib',android,'--output','out/deployagent.jar','out/classes.jar',lite)
for name,path in [('DeployAgent',Path('out/deployagent.jar')),('DeployAgentScript',agent/'deployagent.sh')]:
    data=path.read_bytes()
    with (gen/(name.lower()+'.inc')).open('w') as f:
        f.write('static const unsigned char k'+name+'[] = {\n')
        for i in range(0,len(data),32):
            f.write(','.join(map(str,data[i:i+32]))+',\n')
        f.write('};\n')
