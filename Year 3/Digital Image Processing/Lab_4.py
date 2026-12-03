import cv2
import numpy as np
from matplotlib import pyplot as plt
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


def plot_histograms(image, mode="RGB"):
    plt.figure(figsize=(10, 5))
    plt.title(f"Гістограма компонентів ({mode})")
    plt.xlabel("Значення (0-255)")
    plt.ylabel("Кількість пікселів")

    if mode == "RGB":
        colors = ('b', 'g', 'r')
        for i, col in enumerate(colors):
            hist = cv2.calcHist([image], [i], None, [256], [0, 256])
            plt.plot(hist, color=col)
    elif mode == "HSV":
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        colors = ('m', 'c', 'k')
        labels = ('Hue', 'Saturation', 'Value')
        for i, (col, label) in enumerate(zip(colors, labels)):
            hist = cv2.calcHist([hsv], [i], None, [256], [0, 256])
            plt.plot(hist, color=col, label=label)
        plt.legend()
    elif mode == "YCrCb":
        ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
        colors = ('k', 'r', 'b')
        labels = ('Y (Luma)', 'Cr', 'Cb')
        for i, (col, label) in enumerate(zip(colors, labels)):
            hist = cv2.calcHist([ycrcb], [i], None, [256], [0, 256])
            plt.plot(hist, color=col, label=label)
        plt.legend()
    plt.show()


def pseudocolor_map(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.applyColorMap(gray, cv2.COLORMAP_JET)


def pseudocolor_manual(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    pseudo = np.zeros((gray.shape[0], gray.shape[1], 3), dtype=np.uint8)
    pseudo[gray < 85] = [255, 0, 0]
    pseudo[(gray >= 85) & (gray < 170)] = [0, 255, 0]
    pseudo[gray >= 170] = [0, 0, 255]
    return pseudo


def normalize_color(image):
    return cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX)


def apply_filters(image):
    rgb_blurred = cv2.GaussianBlur(image, (15, 15), 0)
    median_blurred = cv2.medianBlur(image, 5)

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    v_blurred = cv2.GaussianBlur(v, (15, 15), 0)
    hsv_blurred = cv2.cvtColor(cv2.merge([h, s, v_blurred]), cv2.COLOR_HSV2BGR)

    return rgb_blurred, median_blurred, hsv_blurred


def change_hsv(image, s_scale=1.5, v_scale=1.0):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype("float32")
    h, s, v = cv2.split(hsv)
    s = np.clip(s * s_scale, 0, 255)
    v = np.clip(v * v_scale, 0, 255)
    hsv_new = cv2.merge([h, s, v]).astype("uint8")

    return cv2.cvtColor(hsv_new, cv2.COLOR_HSV2BGR)


def make_sepia(image):
    kernel = np.array([[0.272, 0.534, 0.131],
                       [0.349, 0.686, 0.168],
                       [0.393, 0.769, 0.189]])
    sepia = cv2.transform(image, kernel)
    return np.clip(sepia, 0, 255).astype(np.uint8)


def color_temperature(image, warm=True):
    b, g, r = cv2.split(image.astype("int16"))
    if warm:
        r = np.clip(r + 30, 0, 255)
        b = np.clip(b - 30, 0, 255)
    else:
        r = np.clip(r - 30, 0, 255)
        b = np.clip(b + 30, 0, 255)
    return cv2.merge([b, g, r]).astype("uint8")


def get_kernel(size):
    return np.ones((size, size), np.uint8)


def morph_erode(image, size):
    return cv2.erode(image, get_kernel(size), iterations=1)


def morph_dilate(image, size):
    return cv2.dilate(image, get_kernel(size), iterations=1)


def morph_open(image, size):
    return cv2.morphologyEx(image, cv2.MORPH_OPEN, get_kernel(size))


def morph_close(image, size):
    return cv2.morphologyEx(image, cv2.MORPH_CLOSE, get_kernel(size))


def reconstruct_by_dilation(marker, mask):
    result = reconstruction(marker, mask, method='dilation')
    return result.astype(np.uint8)


def reconstruct_by_erosion(marker, mask):
    result = reconstruction(marker, mask, method='erosion')
    return result.astype(np.uint8)


def main_menu():
    while True:
        print("\n" + "=" * 45)
        print("   ОБРОБКА ЗОБРАЖЕНЬ: КОЛІР ТА МОРФОЛОГІЯ")
        print("=" * 45)
        print("--- КОЛІРНІ МОДЕЛІ ТА ОБРОБКА ---")
        print("1. Гістограми (RGB, HSV, YCrCb)")
        print("2. Псевдокольорова обробка (Colormap та ручна)")
        print("3. Нормалізація та Фільтрація (Gaussian, Median, HSV)")
        print("4. Трансформації (Сепія, Негатив, Ч/Б, Температура, Насиченість)")
        print("--- МОРФОЛОГІЧНА ОБРОБКА (Ядро: 5x5) ---")
        print("5. Бінарна морфологія (Чорно-біле)")
        print("6. Морфологія відтінків сірого (Grayscale)")
        print("7. Морфологічна реконструкція")
        print("0. Вийти з програми")
        print("=" * 45)

        choice = input("Оберіть пункт меню: ")

        if choice == "0":
            print("Роботу завершено.")
            break

        if choice in ["1", "2", "3", "4"]:
            original = load_image()
            if original is None: continue

            if choice == "1":
                plot_histograms(original, "RGB")
                plot_histograms(original, "HSV")
                plot_histograms(original, "YCrCb")

            elif choice == "2":
                res1 = pseudocolor_map(original)
                res2 = pseudocolor_manual(original)
                cv2.imshow("JET Colormap", res1)
                cv2.imshow("Manual Mapping", res2)
                cv2.waitKey(0)

            elif choice == "3":
                norm = normalize_color(original)
                rgb_b, med_b, hsv_b = apply_filters(original)
                cv2.imshow("Normalized", norm)
                cv2.imshow("Filters: RGB Gauss(L) | Median(M) | HSV Gauss(R)", np.hstack((rgb_b, med_b, hsv_b)))
                cv2.waitKey(0)

            elif choice == "4":
                sepia = make_sepia(original)
                negative = cv2.bitwise_not(original)
                bw = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
                bw_colored = cv2.cvtColor(bw, cv2.COLOR_GRAY2BGR)
                warm = color_temperature(original, warm=True)
                saturated = change_hsv(original, s_scale=2.0)

                cv2.imshow("Effects 1: Sepia | Negative | B&W", np.hstack((sepia, negative, bw_colored)))
                cv2.imshow("Effects 2: Warm | High Saturation", np.hstack((warm, saturated)))
                cv2.waitKey(0)

        elif choice in ["5", "6"]:
            img = load_image(as_binary=(choice == "5"), as_gray=(choice == "6"))
            if img is None: continue

            print("\n--- Виберіть морфологічну операцію ---")
            print("1. Ерозія\n2. Дилатація\n3. Відкриття\n4. Закриття")
            sub = input("Ваш вибір: ")

            if sub == "1":
                res = morph_erode(img, k_size)
            elif sub == "2":
                res = morph_dilate(img, k_size)
            elif sub == "3":
                res = morph_open(img, k_size)
            elif sub == "4":
                res = morph_close(img, k_size)
            else:
                print("Невірний вибір операції.")
                continue

            cv2.imshow("Original (L) vs Result (R)", np.hstack((img, res)))
            cv2.waitKey(0)

        elif choice == "7":
            mask = load_image(as_binary=True)
            if mask is None: continue

            print("\n--- Виберіть тип реконструкції ---")
            print("1. Реконструкція дилатацією (заповнення отворів)")
            print("2. Реконструкція ерозією (відновлення структур)")
            sub = input("Ваш вибір: ")

            if sub == "1":
                marker = cv2.erode(mask, get_kernel(15), iterations=1)
                res = reconstruct_by_dilation(marker, mask)
            elif sub == "2":
                marker = cv2.dilate(mask, get_kernel(15), iterations=1)
                res = reconstruct_by_erosion(marker, mask)
            else:
                print("Невірний вибір операції.")
                continue

            cv2.imshow("Marker (L) vs Reconstructed (R)", np.hstack((marker, res)))
            cv2.waitKey(0)

        else:
            print("Невірний пункт меню! Спробуйте ще раз.")

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main_menu()