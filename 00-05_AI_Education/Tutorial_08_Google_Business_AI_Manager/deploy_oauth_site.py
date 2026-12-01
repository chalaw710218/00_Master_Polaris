import os
import shutil
import subprocess

temp_dir = r"C:\Users\lenovo\AppData\Local\Temp\lifebutler-gbp"
backup_dir = r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-05_AI_Education\Tutorial_08_Google_Business_AI_Manager\oauth_site"
os.makedirs(backup_dir, exist_ok=True)

files = ["index.html", "privacy.html", "terms.html"]
forbidden = ["極星", "polaris"]

for fn in files:
    src = os.path.join(temp_dir, fn)
    with open(src, "r", encoding="utf-8") as f:
        text = f.read()
    for word in forbidden:
        if word in text.lower():
            raise ValueError(f"Forbidden word '{word}' found in {fn}!")
    shutil.copy2(src, os.path.join(backup_dir, fn))

print("Brand firewall check passed and backup created in oauth_site/.")

def run(cmd, cwd=temp_dir):
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    print(f"CMD: {' '.join(cmd)} -> {res.returncode}")
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip())
    return res

if not os.path.exists(os.path.join(temp_dir, ".git")):
    run(["git", "init", "-b", "main"])
run(["git", "add", "."])
run(["git", "commit", "-m", "feat: add LifeButler Merchant Manager homepage, privacy policy, and terms for Google OAuth"])

# Check if repo exists
chk = subprocess.run(["gh", "repo", "view", "chalaw710218/lifebutler-gbp"], capture_output=True, text=True)
if chk.returncode != 0:
    res = run(["gh", "repo", "create", "chalaw710218/lifebutler-gbp", "--public", "--source=.", "--remote=origin", "--push"])
    if res.returncode != 0:
        raise RuntimeError("gh repo create failed")
else:
    run(["git", "remote", "remove", "origin"])
    run(["git", "remote", "add", "origin", "https://github.com/chalaw710218/lifebutler-gbp.git"])
    run(["git", "push", "-u", "origin", "main"])

# Enable GitHub Pages
pages_chk = subprocess.run(["gh", "api", "repos/chalaw710218/lifebutler-gbp/pages"], capture_output=True, text=True)
if pages_chk.returncode != 0:
    res_pages = run(["gh", "api", "repos/chalaw710218/lifebutler-gbp/pages", "-X", "POST", "-f", "build_type=legacy", "-f", "source[branch]=main", "-f", "source[path]=/"])
    if res_pages.returncode != 0:
        raise RuntimeError("Enable GitHub Pages failed")
else:
    print("GitHub Pages already enabled.")
