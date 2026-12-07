import os
import shutil

base_dir = r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris\00-05_AI_Education\Tutorial_08_Google_Business_AI_Manager\clients\01_Taitung_Shokunin_Diner"
ref_dir = os.path.join(base_dir, "reference_photos")

mapping = {
    "storefront": {
        "IMG_2675.JPG": "01_facade_full_IMG_2675.JPG",
        "IMG_2676.JPG": "02_round_lightbox_IMG_2676.JPG",
        "IMG_2681.JPG": "03_entrance_glass_door_IMG_2681.JPG",
    },
    "menu": {
        "IMG_2677.JPG": "01_menu_full_spread_IMG_2677.JPG",
        "IMG_2678.JPG": "02_menu_donburi_side_IMG_2678.JPG",
        "IMG_2679.JPG": "03_menu_udon_dumpling_side_IMG_2679.JPG",
        "IMG_2684.JPG": "04_counter_photo_menu_IMG_2684.JPG",
        "IMG_2685.JPG": "05_counter_payment_and_menu_IMG_2685.JPG",
    },
    "interior": {
        "IMG_2680.JPG": "01_kitchen_cooking_stove_IMG_2680.JPG",
        "IMG_2682.JPG": "02_interior_counter_view_IMG_2682.JPG",
        "IMG_2683.JPG": "03_interior_wide_angle_IMG_2683.JPG",
        "IMG_2688.JPG": "04_wall_poster_dishes_IMG_2688.JPG",
        "IMG_2689.JPG": "05_dining_area_tables_IMG_2689.JPG",
        "IMG_2690.JPG": "06_dining_area_seating_IMG_2690.JPG",
    },
    "dishes": {
        "IMG_2686.JPG": "01_udon_real_dish_IMG_2686.JPG",
        "IMG_2687.JPG": "02_yakiniku_donburi_real_dish_IMG_2687.JPG",
    }
}

moved = 0
for sub, files in mapping.items():
    target_sub = os.path.join(ref_dir, sub)
    os.makedirs(target_sub, exist_ok=True)
    for src_name, dst_name in files.items():
        src_path = os.path.join(base_dir, src_name)
        dst_path = os.path.join(target_sub, dst_name)
        if os.path.exists(src_path):
            shutil.move(src_path, dst_path)
            moved += 1
            print(f"Moved: {src_name} -> reference_photos/{sub}/{dst_name}")
        else:
            print(f"Skip (not found): {src_name}")

print(f"Total moved: {moved} files.")
