import cv2
import numpy as np
from skimage.morphology import reconstruction

IMAGE_PATH = "image.jpg"
k_size = 5

def load_image(as_gray=False, as_binary=False):
    img = cv2.imread(IMAGE_PATH)
    if img is None:
        print(f"Помилка: файл '{IMAGE_PATH}' не знайдено!")
        return None

    if as_gray or as_binary:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if as_binary:
        _, img = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    return img

def get_kernel(size):
    return np.ones((size, size), np.uint8)


# 1. та 2. БІНАРНА ТА ГРЕЙ-МОРФОЛОГІЯ

def morph_erode(image, size):
    return cv2.erode(image, get_kernel(size), iterations=1)

def morph_dilate(image, size):
    return cv2.dilate(image, get_kernel(size), iterations=1)

def morph_open(image, size):
    return cv2.morphologyEx(image, cv2.MORPH_OPEN, get_kernel(size))

def morph_close(image, size):
    return cv2.morphologyEx(image, cv2.MORPH_CLOSE, get_kernel(size))

# 3. МОРФОЛОГІЧНА РЕКОНСТРУКЦІЯ (skimage)
def reconstruct_by_dilation(marker, mask):
    result = reconstruction(marker, mask, method='dilation')
    return result.astype(np.uint8)

def reconstruct_by_erosion(marker, mask):
    result = reconstruction(marker, mask, method='erosion')
    return result.astype(np.uint8)

def menu():
    image = load_image()
    if image is None: return
    window_title = "Original Image"

    while True:
        print(f"\n=== МЕНЮ (Лабораторна 3) | Ядро: {k_size}x{k_size} ===")
        print("1. Бінарна морфологія (Базові операції)")
        print("2. Морфологія відтінків сірого (Grayscale)")
        print("3. Морфологічна реконструкція")
        print("4. Перезавантажити оригінальне фото")
        print("0. Вийти")

        main_choice = input("Вибір категорії: ")

        if main_choice == "1":
            img_bin = load_image(as_binary=True)
            print("\n--- Бінарна морфологія ---")
            print("1. Ерозія (Erosion)")
            print("2. Дилатація (Dilation)")
            print("3. Відкриття (Opening)")
            print("4. Закриття (Closing)")
            sub = input("Вибір: ")
            if sub == "1":
                image, window_title = morph_erode(img_bin, k_size), "Binary Erosion"
            elif sub == "2":
                image, window_title = morph_dilate(img_bin, k_size), "Binary Dilation"
            elif sub == "3":
                image, window_title = morph_open(img_bin, k_size), "Binary Opening"
            elif sub == "4":
                image, window_title = morph_close(img_bin, k_size), "Binary Closing"

        elif main_choice == "2":
            img_gray = load_image(as_gray=True)
            print("\n--- Grayscale морфологія ---")
            print("1. Грей-Ерозія")
            print("2. Грей-Дилатація")
            print("3. Грей-Відкриття")
            print("4. Грей-Закриття")
            sub = input("Вибір: ")
            if sub == "1":
                image, window_title = morph_erode(img_gray, k_size), "Gray Erosion"
            elif sub == "2":
                image, window_title = morph_dilate(img_gray, k_size), "Gray Dilation"
            elif sub == "3":
                image, window_title = morph_open(img_gray, k_size), "Gray Opening"
            elif sub == "4":
                image, window_title = morph_close(img_gray, k_size), "Gray Closing"

        elif main_choice == "3":
            print("\n--- Морфологічна реконструкція ---")
            print("1. Реконструкція дилатацією (заповнення отворів / відновлення об'єктів)")
            print("2. Реконструкція ерозією (відновлення структур)")
            sub = input("Вибір: ")

            mask = load_image(as_binary=True)
            if sub == "1":
                marker = cv2.erode(mask, get_kernel(15), iterations=1)
                image = reconstruct_by_dilation(marker, mask)
                window_title = "Reconstruction by Dilation"
            elif sub == "2":
                marker = cv2.dilate(mask, get_kernel(15), iterations=1)
                image = reconstruct_by_erosion(marker, mask)
                window_title = "Reconstruction by Erosion"

        elif main_choice == "4":
            image = load_image()
            window_title = "Original Image"

        elif main_choice == "0":
            break

        if main_choice in ["1", "2", "3", "4"]:
            cv2.imshow(window_title, image)
            cv2.waitKey(0)
            cv2.destroyAllWindows()


if __name__ == "__main__":
    menu()