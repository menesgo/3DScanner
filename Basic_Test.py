# ----------------------------------------------------------
# Bu kod IP kameradan görüntüyü alır ve lazer çizgilerini tespit eder ve noktalarla belirginleştirir.

#   1-)	Görüntüyü Al:
#   get_image_from_camera(url) fonksiyonu kullanılarak IP kameranın URL’sinden HTTP isteği ile anlık görüntü çekilir.
#   Gelen bayt dizisi numpy dizisine dönüştürülür ve cv2.imdecode ile resim formatına çevrilir.

# 	2-)	Görüntüyü Döndür:
#   Alınan görüntü, cv2.rotate fonksiyonu ile 90 derece sola (saat yönünün tersine) döndürülür.

# 	3-)	Görüntüyü Griye Çevir (Gerekirse):
#   Lazer tespiti için, görüntü eğer renkliyse cv2.cvtColor ile gri tonlamaya çevrilir.

# 	4-)	Eşikleme (Thresholding):
# 	Gri görüntü üzerinde cv2.threshold kullanılarak, belirlenen eşik değerinin (örneğin 230) üzerindeki piksel değerleri beyaz (255) hale getirilir.
# 	Bu, lazerin parlak noktalarının öne çıkmasını sağlar.

# 	5-)	Bölge Taraması ve Lazer Noktalarını Tespit Etme:
# 	Görüntü, belirlenen window_size (örneğin 5x5) boyutunda pencerelere bölünür.
# 	Her pencere içinde beyaz (255) piksel sayısı hesaplanır.
# 	Eğer beyaz piksel sayısı min_bright_pixels değerini (örneğin 2) aşarsa, pencere içindeki beyaz noktaların koordinatları alınır ve bu noktaların ortalaması hesaplanarak lazer noktasının merkezi belirlenir.
# 	Bu merkezi koordinatlar, lazer çizgisine ait nokta olarak listeye eklenir.

# 	6-)	Görselleştirme:
# 	Orijinal (döndürülmüş) görüntünün bir kopyası oluşturulur (gerekirse gri görüntü BGR’ye çevrilir).
# 	Tespit edilen lazer noktaları, cv2.circle ile kırmızı daireler çizilerek işaretlenir.

# 	7-)	Sonuçların Gösterimi:
# 	cv2.imshow kullanılarak, hem lazer noktalarının çizildiği canlı görüntü hem de eşikleme sonrası oluşan ikili (binary) görüntü ayrı pencerelerde gösterilir.

# 	8-)	Sürekli Döngü ve Çıkış:
# 	Bu adımlar, while True döngüsü içinde sürekli tekrarlanır.
# 	Kullanıcı ‘q’ tuşuna bastığında döngüden çıkılır ve pencereler kapatılır.
#----------------------------------------------------------

import cv2
import time
import requests
import numpy as np


# IP kameranın URL'si
url = 'http://192.168.193.21:8080/shot.jpg'

def get_image_from_camera(url):
    try:
        response = requests.get(url, timeout=2)
        img_array = np.array(bytearray(response.content), dtype=np.uint8)
        image = cv2.imdecode(img_array, -1)
        return image
    except requests.exceptions.RequestException as e:
        print(f"Kameradan görüntü alınamadı: {e}")
        return None

def detect_laser_line_grayscale(gray_image, threshold_value=200, window_size=5, min_bright_pixels=2):

    # 1) Görüntü renkliyse griye çevir
    if len(gray_image.shape) == 3:
        gray_image = cv2.cvtColor(gray_image, cv2.COLOR_BGR2GRAY)

    # 2) Eşikleme
    _, binary = cv2.threshold(gray_image, threshold_value, 255, cv2.THRESH_BINARY)

    # 3) Lazer noktalarını bulma
    line_points = []
    height, width = binary.shape[:2]
    for y in range(0, height - window_size + 1, window_size):
        for x in range(0, width - window_size + 1, window_size):
            region = binary[y:y + window_size, x:x + window_size]
            bright_pixel_count = np.sum(region == 255)
            if bright_pixel_count >= min_bright_pixels:
                coords = np.argwhere(region == 255)
                center = coords.mean(axis=0).astype(int)
                laser_x = x + center[1]
                laser_y = y + center[0]
                line_points.append((laser_x, laser_y))

    return line_points, binary

def main():
    while True:
        # Kameradan canlı görüntü al
        frame = get_image_from_camera(url)
        if frame is None:
            print("Kamera akışı alınamadı, tekrar denenecek...")
            time.sleep(1)
            continue

        # Görüntüyü 90 derece sola döndür
        frame_rotated = cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)

        # Lazer çizgisini tespit et
        line_points, bin_img = detect_laser_line_grayscale(
            frame_rotated,
            threshold_value=230,
            window_size=5,
            min_bright_pixels=2
        )

        # Görselleştirme için renkli bir kopya (eğer tek kanal ise BGR'ye dönüştürelim)
        if len(frame_rotated.shape) == 2:
            vis = cv2.cvtColor(frame_rotated, cv2.COLOR_GRAY2BGR)
        else:
            vis = frame_rotated.copy()

        # Tespit edilen lazer noktalarını çiz (kırmızı daire)
        for (x, y) in line_points:
            cv2.circle(vis, (x, y), 3, (0, 0, 255), -1)

        # Pencerelerde göster
        cv2.imshow("Live Laser Detection (Rotated)", vis)
        cv2.imshow("Binary Threshold (Rotated)", bin_img)

        # 'q' tuşuna basılırsa çık
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
