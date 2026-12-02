# Read-only. python validate_readings_b02a.py /path/to/KR3e0070_074.txt
import hashlib,json,pathlib,re,sys
p=pathlib.Path(__file__).parent
raw=pathlib.Path(sys.argv[1]).read_bytes()
s=raw.decode("utf-8")
rows=[json.loads(x) for x in (p/"readings_b02a.jsonl").read_text(encoding="utf-8").splitlines()]
mapping=dict(tuple(x) for x in "陳陈 靜静 數数 屬属 氣气 藴蕴 蘊蕴 熱热 劑剂 應应 黃黄 藥药 勢势 腫肿 閉闭 頭头 實实 內内 虛虚 進进 裏里 裡里 併并 並并 膿脓 復复 漸渐 後后 調调 䕶护 護护 兩两 絲丝 絶绝 頓顿 溫温 囘回 陽阳 則则 憲宪 魯鲁 傷伤 勞劳 瘡疮 細细 餘余 參参 薑姜 歸归 術术 朮术 補补 腎肾 盜盗 發发 動动 鮮鲜 關关 統统 涼凉 針针 錢钱 節节 連连 湯汤 與与 舉举 劉刘 華华 於于 經经 絡络 熾炽 茋芪 歛敛 斂敛 暈晕 負负 當当 處处 飲饮 儀仪 懷怀 鬰郁 鬱郁 銀银 貝贝 為为 堅坚 憒愦 親亲 鄭郑 請请 雲云 廣广 縣县 時时 渉涉 險险 禱祷 積积 攤摊 壯壮 著着 蘇苏 甦苏 醫医 張张 恆恒 腳脚 爛烂 績绩 誤误 稟禀 癰痈 乾干 嘔呕 惡恶 證证 婦妇 體体 極极 勝胜 奪夺 虧亏 洩泄 吳吴 茰萸 䓻蔻 脫脱 歿殁 陰阴 隂阴 瘍疡 癢痒 穢秽 執执 邊边 學学 竅窍 壞坏 禦御 礬矾 狀状 徹彻 結结 無无 許许 潰溃 煩烦 減减 盞盏 職职 腦脑 脹胀 塗涂 項项 雖虽 評评 將将 損损 難难 緩缓 類类 頻频 過过 須须 篤笃 終终 計计 梔栀 翹翘 齒齿 縫缝 諸诸 葉叶 尋寻 風风 腸肠 鳴鸣 謂谓 槩概 診诊 開开 適适 嘗尝 團团 寢寝 楊杨 脇胁".split())
def clean(x):
    return re.sub(r"\s+|¶|<pb:[^>]+>", "", x)
def norm(x):
    return "".join(mapping.get(c,c) for c in re.sub(r'[，。；、：！？“”‘’（）《》\s]',"",x))
assert len(rows)==len({r["candidate_id"] for r in rows})==22
for r in rows:
    assert hashlib.sha256(raw).hexdigest()==r["source_sha256"]
    t=s[r["source_start_char"]:r["source_end_char_exclusive"]]
    assert norm(clean(t))==norm(r["simplified_draft"])
    for seg in r["source_segments"]:
        assert hashlib.sha256(s[seg["start"]:seg["end"]].encode()).hexdigest()==seg["raw_sha256"]
    assert r["retrieval_status"]=="needs_review" and r["expert_status"]=="not_reviewed"
print("22 normalized readings, exact source line hashes and statuses passed")
