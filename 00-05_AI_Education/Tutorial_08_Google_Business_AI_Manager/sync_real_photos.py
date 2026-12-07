import os
import shutil
import subprocess

base_ref = r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-05_AI_Education\Tutorial_08_Google_Business_AI_Manager\clients\01_Taitung_Shokunin_Diner\reference_photos"
temp_clone = r"C:\Users\lenovo\AppData\Local\Temp\shokunin-taitung"

if not os.path.exists(temp_clone):
    subprocess.run(["git", "clone", "https://github.com/chalaw710218/shokunin-taitung.git", temp_clone], check=True)
else:
    subprocess.run(["git", "pull", "origin", "main"], cwd=temp_clone)

img_dir = os.path.join(temp_clone, "images", "real")
os.makedirs(img_dir, exist_ok=True)

photos_to_copy = {
    "cover_facade.jpg": os.path.join(base_ref, "storefront", "01_facade_full_IMG_2675.JPG"),
    "interior_dining.jpg": os.path.join(base_ref, "interior", "05_dining_area_tables_IMG_2689.JPG"),
    "interior_counter.jpg": os.path.join(base_ref, "interior", "02_interior_counter_view_IMG_2682.JPG"),
    "menu_real_donburi.jpg": os.path.join(base_ref, "menu", "02_menu_donburi_side_IMG_2678.JPG"),
    "menu_real_udon.jpg": os.path.join(base_ref, "menu", "03_menu_udon_dumpling_side_IMG_2679.JPG"),
    "dish_real_udon.jpg": os.path.join(base_ref, "dishes", "01_udon_real_dish_IMG_2686.JPG"),
    "dish_real_donburi.jpg": os.path.join(base_ref, "dishes", "02_yakiniku_donburi_real_dish_IMG_2687.JPG"),
}

for dst_name, src_path in photos_to_copy.items():
    if os.path.exists(src_path):
        shutil.copy2(src_path, os.path.join(img_dir, dst_name))
        print("Copied:", dst_name)
    else:
        print("Missing:", src_path)

subprocess.run(["git", "add", "."], cwd=temp_clone)
c = subprocess.run(["git", "commit", "-m", "feat: add real field photos for GBP cover, interior, menu, and dishes"], cwd=temp_clone, capture_output=True, text=True)
print("Commit:", c.stdout.strip() or c.stderr.strip())
p = subprocess.run(["git", "push", "origin", "main"], cwd=temp_clone, capture_output=True, text=True)
print("Push:", p.returncode, p.stderr.strip())
