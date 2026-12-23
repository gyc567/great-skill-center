import copy, json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent/"scripts"))
from gate_check import check
from prompt_assemble import assemble
base=json.loads((pathlib.Path(__file__).parent.parent/"templates/project.json").read_text(encoding="utf-8"))
assert check(base)==[]
p=copy.deepcopy(base); p["locks"]["nova_gender"]="male"; assert check(p)
p=copy.deepcopy(base); p["state"]="video"; assert any("confirmed" in x for x in check(p))
p=copy.deepcopy(base); p["qc"]["height_measurements"]=[1.12,0.90]; assert check(p)
p=copy.deepcopy(base); p["qc"]["nova_f0_hz"]=150; assert check(p)
out=assemble("银河夜空","女主反问","Macro","static","Why?"); assert "1.12x" in out and "189 Hz" in out
try:
    assemble("x","男声旁白","Macro","static","hi"); assert False
except ValueError: pass
print("P0 tests PASS 7/7")
