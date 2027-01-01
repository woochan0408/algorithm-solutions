"""macOS에서 python3 scripts/theory_films.py [번호...]로 음성 생성 후 theory_lock.py 실행."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import wave

SRC = Path(__file__).resolve().parents[1] / 'private/theory/films'
AUDIO = SRC / 'voice'
VOICE = 'Yuna'
RATE = 148
DESIGN = 'design-db design-api design-index'
LESSONS = [
    'c-pointer-array', 'c-pointer-2d', 'c-struct c-linked-list', 'c-function-scope c-recursion',
    'java-inheritance-binding', 'java-constructor-order java-overloading',
    'java-field-static-hiding java-static-singleton java-reference-array', 'java-exception',
    'py-slicing py-comprehension-lambda', 'py-reference-copy',
    'sql-group-having sql-join sql-subquery', 'subnetting subnetting-variants',
    'cpu-scheduling-types cpu-scheduling-calc', 'page-replacement',
    *([DESIGN] * 4),
    # 같은 쪽의 새 문제도 기존 영상 번호와 링크는 유지한다.
    'c-control-flow', 'c-operators', 'c-string c-pointer-array', 'c-function-scope',
    'c-function-pointer', 'c-tree-stack-queue c-recursion', 'c-tree-stack-queue', 'c-sort sort-search-theory',
    'java-field-static-hiding', 'java-string', 'java-interface-enum java-inheritance-binding',
    'java-reference-array', '', '',
    'py-basics', 'py-string-methods', 'py-set-dict', 'py-reference-copy',
    'py-class', 'py-comprehension-lambda',
    'sql-join', 'sql-distinct-union', 'sql-dcl-window', 'sql-subquery',
    'sql-distinct-union', 'sql-dml', 'transaction-recovery sql-dcl-window', 'sql-group-having sql-join',
    'subnetting-variants', 'cpu-scheduling-calc', 'cpu-scheduling-calc', 'page-replacement',
    'ds-theory', 'coverage-types coverage-path', 'db-keys normalization normal-form-judging',
    'relational-algebra relational-algebra-result',
    *([DESIGN] * 6),
    'sort-search-theory', 'c-string', 'c-linked-list', 'c-recursion c-number-algo',
    'java-interface-enum java-inheritance-binding', 'java-constructor-order',
    'py-set-dict py-comprehension-lambda', 'py-basics py-set-dict',
    'sql-ddl db-integrity', 'sql-dml', 'sql-dcl-window', 'sql-subquery',
]


# 번호는 영구 링크다. 권과 유형은 잠긴 목차에만 보낸다.
SERIES = [
    ('기본 실전', ['C']*4 + ['Java']*4 + ['Python']*2 + ['SQL'] + ['계산']*3),
    ('기본 설계', ['설계']*4),
    ('C · Java', ['C']*8 + ['Java']*6),
    ('Python · SQL', ['Python']*6 + ['SQL']*8),
    ('계산 · 자료구조 · DB', ['계산']*4 + ['스택', '테스트', 'DB', 'DB']),
    ('응용 설계', ['설계']*6),
    ('빈칸 채우기', ['C']*4 + ['Java']*2 + ['Python']*2 + ['SQL']*4),
]


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def load(num):
    data = read(SRC / f'{num}.json')
    for k in ['title', 'ask', 'answer']:
        if not data[k].strip():
            raise ValueError(f'{num}: {k}')
    if not data['source'] or len(data['steps']) < 18 or '/Users/' in str(data):
        raise ValueError(num)
    holes = set(re.findall('[①-⑳]', '\n'.join(data['source'])))
    filled = set()
    for i, s in enumerate(data['steps']):
        if not (s['title'] and s['phase'] and s['say'].strip() and s['note'] and s['grid']
                and all(0 < n <= len(data['source']) for n in s['lines'])
                and all(len(r) == len(s['grid'][0]) for r in s['grid'])):
            raise ValueError(f'{num} 장면 {i+1}')
        for key, value in s.get('fills', {}).items():
            if key not in holes or key in filled or not value.strip():
                raise ValueError(f'{num} 장면 {i+1}의 빈칸 확인 필요')
            filled.add(key)
    if (filled or int(num) in {46, *range(61, 73)}) and (not holes or filled != holes):
        raise ValueError(f'{num} 정답이 없는 빈칸이 있습니다.')
    return data


def speech(s):
    t = s.get('voice', s['say'])
    names = {'API':'에이피아이', 'ERD':'이알디', 'SQL':'에스큐엘', 'PK':'기본 키', 'FK':'외래 키',
             'JOIN':'조인', 'GROUP BY':'그룹 바이', 'WHERE':'웨어', 'NULL':'널', 'static':'스태틱',
             'FIFO':'피포', 'LRU':'엘알유', 'LFU':'엘에프유', 'CPU':'씨피유', 'IP':'아이피',
             'HTTP':'에이치티티피', 'GET':'겟', 'POST':'포스트', 'PATCH':'패치', 'DELETE':'딜리트',
             'try':'트라이', 'catch':'캐치', 'finally':'파이널리', 'main':'메인', 'printf':'프린트 에프'}
    t = re.sub(r'(?<![a-zA-Z])('+'|'.join(names)+r')(?![a-zA-Z])', lambda m:names[m[0]], t)
    return t.replace('→', ', 다음 ').replace(chr(96),'')


def digest(data):
    items = [VOICE, RATE, *map(speech, data['steps'])]
    return hashlib.sha256(json.dumps(items, ensure_ascii=False).encode()).hexdigest()


def render(num):
    data = load(num)
    meta, track = AUDIO / f'{num}.json', AUDIO / f'{num}.m4a'
    if meta.exists() and track.exists() and read(meta)['hash'] == digest(data):
        return
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)
        pieces = []
        for i, step in enumerate(data['steps']):
            p = d / str(i)
            subprocess.run(['say','-v',VOICE,'-r',str(RATE),'-o',str(p)+'.aiff',speech(step)],check=True)
            subprocess.run(['afconvert','-f','WAVE','-d','LEI16',str(p)+'.aiff',str(p)+'.wav'],check=True)
            with wave.open(str(p)+'.wav') as w:
                hz = w.getframerate()
                if w.getnchannels()!=1 or w.getsampwidth()!=2 or w.getnframes()<hz:
                    raise ValueError(f'{num}-{i+1} 음성 합성 실패')
                pieces.append(w.readframes(w.getnframes()))
        target = 600 if LESSONS[int(num)-1] == DESIGN else 300
        pause = max(.85, min(2.75, (target-sum(map(len,pieces))/2/hz)/len(pieces)))
        starts = []
        with wave.open(str(d/'all.wav'),'wb') as w:
            w.setparams((1,2,hz,0,'NONE','not compressed'))
            for piece in pieces:
                starts.append(round(w.tell()/hz,3))
                w.writeframes(bytes(int(hz*.28)*2)+piece+bytes(int(hz*(pause-.28))*2))
            seconds = round(w.tell()/hz,3)
        subprocess.run(['afconvert','-f','m4af','-d','aac','-b','48000',str(d/'all.wav'),str(d/'all.m4a')],check=True)
        shutil.copyfile(d/'all.m4a',track)
        meta.write_text(json.dumps(dict(hash=digest(data), starts=starts, seconds=seconds)))
        print(num,len(starts),seconds,flush=True)


def pack(plain, existing):
    dest = plain / 'films'
    if not SRC.exists():
        if (existing / 'films').exists():
            raise SystemExit('기존 영상을 보존하려면 private/theory/films 원본이 필요합니다.')
        return {}
    dest.mkdir()
    library = {'ipe':[], 'company':[]}
    groups = [(name, tag) for name, tags in SERIES for tag in tags]
    for n, (lessons, (series, tag)) in enumerate(zip(LESSONS, groups, strict=True), 1):
        num = f'{n:02}'
        data = load(num)
        timing = read(AUDIO / f'{num}.json')
        if timing['hash'] != digest(data):
            raise ValueError(f'{num} 음성을 다시 만드세요.')
        starts = timing['starts']
        if not starts or starts[0] != 0 or any(a >= b for a, b in zip(starts, starts[1:] + [timing['seconds']])):
            raise ValueError(f'{num} 장면 시각 확인 필요')
        for step, start in zip(data['steps'], starts, strict=True):
            step['at'] = start
        data['seconds'] = timing['seconds']
        (dest / f'{num}.json').write_text(json.dumps(data,ensure_ascii=False), encoding='utf8')
        shutil.copyfile(AUDIO / f'{num}.m4a', dest / f'{num}.m4a')
        library['company' if lessons == DESIGN else 'ipe'].append(dict(
            id=num,series=series,tag=tag,title=data['title'],ask=data['ask'],seconds=data['seconds'],lessons=lessons.split()))
    return library


if __name__ == '__main__':
    AUDIO.mkdir(exist_ok=True)
    nums = [f'{int(n):02}' for n in sys.argv[1:]] or [f'{n:02}' for n in range(1, len(LESSONS)+1)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(render,nums))
