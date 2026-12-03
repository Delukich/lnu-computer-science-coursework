import cv2
import numpy as np
import pyautogui

IMAGE_PATH = "image.jpg"

# 1. ЗАВАНТАЖЕННЯ
def load_image():
    image = cv2.imread(IMAGE_PATH)
    if image is None:
        print("Помилка: файл не знайдено!")
        return None
    return image

# 2. СКРІНШОТ
def capture_screen():
    screenshot = pyautogui.screenshot()
    return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

# 3. ВИБІРКА
def downsample_image(image):
    h, w = image.shape[:2]
    return cv2.resize(image, (w // 2, h // 2), interpolation=cv2.INTER_AREA)

# 4. КВАНТУВАННЯ
def quantize_image(image):
    levels = 4
    step = 256 // levels
    return (np.round(image / step) * step).astype(np.uint8)

# 5. СУСІДСТВО
def get_neighbors_coords(connectivity=4):
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if connectivity == 8:
        dirs += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    return dirs

def visualize_neighbors(image, connectivity=4):
    x, y = image.shape[0] // 2, image.shape[1] // 2
    size = 3
    fragment = image[x - size:x + size + 1, y - size:y + size + 1]
    enlarged = cv2.resize(fragment, None, fx=50, fy=50, interpolation=cv2.INTER_NEAREST)

    center = size * 50
    cv2.rectangle(enlarged, (center, center), (center + 50, center + 50), (0, 0, 255), 3)

    for dx, dy in get_neighbors_coords(connectivity):
        nx = (size + dx) * 50
        ny = (size + dy) * 50
        cv2.rectangle(enlarged, (ny, nx), (ny + 50, nx + 50), (0, 255, 0), 2)

    return enlarged

def menu():
    image = load_image()
    if image is None:
        return

    while True:
        print("\n--- МЕНЮ ---")
        print("1. Завантажити з файлу")
        print("2. Скріншот")
        print("3. Вибірка")
        print("4. Квантування")
        print("5. 4-сусідство")
        print("6. 8-сусідство")
        print("0. Вийти")
        choice = input("Вибір: ")

        if choice == "1":
            new_img = load_image()
            if new_img is not None:
                image = new_img

        elif choice == "2":
            screenshot = capture_screen()
            cv2.imshow("screenshot", screenshot)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            continue

        elif choice == "3":
            image = downsample_image(image)

        elif choice == "4":
            image = quantize_image(image)

        elif choice == "5":
            result = visualize_neighbors(image, 4)
            cv2.imshow("4-neighbors", result)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            continue

        elif choice == "6":
            result = visualize_neighbors(image, 8)
            cv2.imshow("8-neighbors", result)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            continue

        elif choice == "0":
            break
        else:
            print("Неправильний вибір")
            continue

        cv2.imshow("Основне фото (зміни збережено)", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

if __name__ == "__main__":
    menu()