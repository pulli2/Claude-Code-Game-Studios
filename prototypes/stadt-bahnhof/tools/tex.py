import subprocess,json,os,sys
from concurrent.futures import ThreadPoolExecutor
R="/home/user/work/stadt/stadt/assets/textures"
def g(k):
    j=json.loads(subprocess.run(["curl","-s",f"https://api.polyhaven.com/files/{k}"],capture_output=True).stdout)
    os.makedirs(f"{R}/{k}",exist_ok=True)
    for a,b in (("Diffuse","diff"),("nor_gl","nor"),("arm","arm")):
        subprocess.run(["curl","-s","-o",f"{R}/{k}/{b}.jpg",j[a]["2k"]["jpg"]["url"]])
        t=open(f"{R}/brick_4/{b}.jpg.import").read()
        open(f"{R}/{k}/{b}.jpg.import","w").write(t.replace("brick_4",k)) if False else None
    print(k,[os.path.getsize(f"{R}/{k}/{b}.jpg")//1024 for b in("diff","nor","arm")])
with ThreadPoolExecutor(6) as p: list(p.map(g,sys.argv[1:]))
