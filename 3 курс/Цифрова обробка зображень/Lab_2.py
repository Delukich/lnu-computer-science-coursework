import cv2
import numpy as np

IMAGE_PATH = "image.jpg"


# 1. АЛГОРИТМИ ПОКРАЩЕННЯ КОНТРАСТНОСТІ
def linear_scaling(image, alpha=1.2, beta=30):
    return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)


def log_transformation(image):
    image_float = np.float32(image)
    c = 255 / np.log(1 + np.max(image_float))
    log_image = c * (np.log(image_float + 1))
    return np.array(log_image, dtype=np.uint8)


def gamma_correction(image, gamma=1.5):
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in range(256)]).astype("uint8")
    return cv2.LUT(image, table)


# 2. ОБРОБКА ГІСТОГРАМИ
def histogram_equalization(image):
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    return cv2.equalizeHist(gray)


def clahe_equalization(image):
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)


# 3. ПРОСТОРОВІ ФІЛЬТРИ (ЗГЛАДЖУВАННЯ)
def gaussian_blur(image, ksize=(5, 5)):
    return cv2.GaussianBlur(image, ksize, 0)


def average_blur(image, ksize=(5, 5)):
    return cv2.blur(image, ksize)


# 4. ПІДВИЩЕННЯ РІЗКОСТІ
def sharpen_image(image):
    kernel = np.array([[0, -1, 0],
                       [-1, 5, -1],
                       [0, -1, 0]])
    return cv2.filter2D(image, -1, kernel)


def unsharp_mask(image, sigma=1.0, strength=1.5):
    blurred = cv2.GaussianBlur(image, (0, 0), sigma)
    sharpened = cv2.addWeighted(image, 1.0 + strength, blurred, -strength, 0)
    return sharpened


def load_image():
    image = cv2.imread(IMAGE_PATH)
    if image is None:
        print(f"Помилка: файл '{IMAGE_PATH}' не знайдено!")
        return None
    return image


def menu():
    original_image = load_image()
    if original_image is None:
        return

    current_image = original_image.copy()
    window_title = "Original Image"

    while True:
        print("\n--- МЕНЮ ---")
        print("1. Покращення контрастності")
        print("2. Обробка гістограми")
        print("3. Фільтри згладжування (Низькочастотні)")
        print("4. Збільшення різкості (Високочастотні)")
        print("5. Показати оригінал")
        print("0. Вийти")

        main_choice = input("Вибір категорії: ")

        if main_choice == "1":
            print("\n--- Покращення контрастності ---")
            print("1. Лінійне масштабування")
            print("2. Логарифмічне перетворення")
            print("3. Гамма-корекція")
            print("0. Назад")
            sub_choice = input("Вибір методу: ")

            if sub_choice == "1":
                current_image = linear_scaling(original_image)
                window_title = "Linear Scaling"
            elif sub_choice == "2":
                current_image = log_transformation(original_image)
                window_title = "Log Transformation"
            elif sub_choice == "3":
                current_image = gamma_correction(original_image)
                window_title = "Gamma Correction"

        elif main_choice == "2":
            print("\n--- Обробка гістограми ---")
            print("1. Глобальне вирівнювання гістограми")
            print("2. Локальне вирівнювання (CLAHE)")
            print("0. Назад")
            sub_choice = input("Вибір методу: ")
            if sub_choice == "1":
                current_image = histogram_equalization(original_image)
                window_title = "Global Histogram Equalization"
            elif sub_choice == "2":
                current_image = clahe_equalization(original_image)
                window_title = "CLAHE Equalization"

        elif main_choice == "3":
            print("\n--- Фільтри згладжування ---")
            print("1. Гаусове розмиття")
            print("2. Середній фільтр (Box blur)")
            print("0. Назад")
            sub_choice = input("Вибір методу: ")
            if sub_choice == "1":
                current_image = gaussian_blur(original_image)
                window_title = "Gaussian Blur"
            elif sub_choice == "2":
                current_image = average_blur(original_image)
                window_title = "Average Blur"

        elif main_choice == "4":
            print("\n--- Збільшення різкості ---")
            print("1. Підвищення різкості (Highpass матриця)")
            print("2. Нерізке маскування (Unsharp Mask)")
            print("0. Назад")
            sub_choice = input("Вибір методу: ")
            if sub_choice == "1":
                current_image = sharpen_image(original_image)
                window_title = "Highpass Sharpening"
            elif sub_choice == "2":
                current_image = unsharp_mask(original_image)
                window_title = "Unsharp Mask"

        elif main_choice == "5":
            current_image = original_image.copy()
            window_title = "Original Image"
            print("Ефекти скинуто. Відображається оригінал.")

        elif main_choice == "0":
            break
        else:
            print("Неправильний вибір, спробуйте ще раз.")
            continue

        if main_choice in ["1", "2", "3", "4", "5"]:
            cv2.imshow(window_title, current_image)
            cv2.waitKey(0)
            cv2.destroyAllWindows()


if __name__ == "__main__":
    menu()