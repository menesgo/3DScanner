# ----------------------------------------------------------
# Bu kod, IP kameradan alınan görüntüyle birlikte Arduino kontrolündeki step motor ve lazer kullanarak
# döner tablanın üzerine lazer taraması gerçekleştirir. Tarama sırasında, görüntü işleme ile lazer çizgisi
# tespit edilir ve bu veriler kullanılarak 3D nokta bulutu oluşturulur ve Plotly ile görselleştirilir.
#
#   1-) Donanım Bağlantıları ve Parametreler:
#       - IP kamera URL'si ve Arduino seri port bağlantısı ayarlanır.
#       - Döner tablanın merkez koordinatları, lazer açısı (derece) ve lazerin tablanın merkezine olan mesafesi (cm) belirlenir.
#
#   2-) Lazer ve Motor Kontrol Fonksiyonları:
#       - control_laser(state): Lazerin açılmasını ve kapatılmasını sağlar.
#       - rotate_step_motor(degrees): Belirtilen derece kadar step motoru döndürerek tarama açısını değiştirir.
#
#   3-) Lazer Çizgisi Tespiti:
#       - detect_laser_line(image): Görüntü üzerinde eşikleme yöntemiyle lazer çizgisindeki parlak noktaları tespit eder.
#
#   4-) Görüntü İşleme:
#       - preprocess_image(image): Görüntü 90° sola döndürülür ve belirli koordinatlar arasında kırpılır.
#
#   5-) 3D Nokta Bulutu Oluşturma:
#       - convert_to_3d(points, angle): Piksel koordinatlarını kullanarak 3D dünya koordinatlarına dönüştürür.
#
#   6-) 3D Nokta Bulutu Görselleştirme:
#       - visualize_point_cloud(point_cloud): Oluşturulan 3D nokta bulutunu Plotly kullanarak etkileşimli olarak görselleştirir.
#
#   7-) Ana Tarama İşlemi (scan fonksiyonu):
#       - Lazer açılır ve tarama başlatılır.
#       - Her 1°'lik adımda, IP kameradan görüntü alınır, işlenir ve lazer çizgisi tespit edilir.
#       - Tespit edilen lazer noktaları, geçerli açıyı kullanarak 3D nokta bulutuna dönüştürülür.
#       - Step motoru her adımda döndürülür; tarama 360° tamamlanana kadar devam eder.
#       - Tarama sonrasında lazer kapatılır ve oluşturulan 3D nokta bulutu görselleştirilir.
#
#   8-) Hata Yönetimi ve Çıkış:
#       - Tarama sırasında oluşabilecek hatalar yakalanır, lazer kapatılır ve tüm pencereler sonlandırılır.
# ----------------------------------------------------------

import cv2
import time
import math
import serial
import requests
import numpy as np
import plotly.graph_objects as go


# IP kamera URL'si
url = 'http://192.168.193.21:8080/shot.jpg'

# Arduino bağlantısı
arduino = serial.Serial('COM3', 115200)  # Arduino COM portu
time.sleep(2)

# Döner tablanın merkez koordinatı (piksel)
turntable_center = (480, 536)  # (x, y)

# Lazerin açısı ve tablanın merkezine olan uzaklığı
laser_angle_deg = 64.5  # Derece
laser_distance_cm = 29  # Lazerin tablanın merkezine olan mesafesi (cm)

# Lazer kontrol fonksiyonu
def control_laser(state):
    if state == "on":
        arduino.write(b'LASER_ON\n')
    elif state == "off":
        arduino.write(b'LASER_OFF\n')

# Step motoru döndürme fonksiyonu
def rotate_step_motor(degrees):
    correction_factor = 0.5  # %50 düzeltme
    steps_per_degree = (6400 / 360) * correction_factor
    steps = int(steps_per_degree * degrees)  # İstenilen açıyı adım sayısına çevir
    arduino.write(f'ROTATE {steps}\n'.encode())  # Arduino'ya komut gönder

# Lazer çizgisini tespit etme fonksiyonu
def detect_laser_line(image):
    threshold = 220  # Parlaklık eşiği
    _, binary = cv2.threshold(image, threshold, 255, cv2.THRESH_BINARY)

    window_size = 5
    min_bright_pixels = 3

    line_points = []
    for y in range(0, binary.shape[0] - window_size + 1, window_size):
        for x in range(0, binary.shape[1] - window_size + 1, window_size):
            region = binary[y:y + window_size, x:x + window_size]
            bright_pixel_count = np.sum(region == 255)

            if bright_pixel_count >= min_bright_pixels:
                coords = np.argwhere(region == 255)
                center = coords.mean(axis=0).astype(int)
                line_points.append((x + center[1], y + center[0]))

    return line_points, binary

# Görüntüyü işleme fonksiyonu
def preprocess_image(image):
    # Görüntüyü 90 derece sola döndür
    rotated = cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)

    # Görüntüyü kırpma
    x_start, x_end = 300, 800  # X ekseni için kırpma aralığı
    y_start, y_end = 800, 1600   # Y ekseni için kırpma aralığı
    cropped = rotated[y_start:y_end, x_start:x_end]

    return rotated      # !!!--- İşleme giren görüntü kırpılmamış görüntüdür.
                        # Kırpılmış yani çevrede olan gereksiz noktaları gidermek için "rotated" -> "cropped" ile değiştirilmeli.

# 3D nokta bulutu oluşturma
def convert_to_3d(points, angle):
    point_cloud = []
    angle_rad = math.radians(angle)  # Açıyı radyana çevir

    for x, y in points:
        # Tablanın merkezine göre piksel uzaklıkları
        dx = x - turntable_center[0]
        dy = turntable_center[1] - y

        # Pikselden cm'ye dönüşüm (ölçek faktörü)
        scale_factor = 0.1  # Örnek ölçek faktörü (1 piksel = 0.1 cm)
        dx_cm = dx * scale_factor
        dy_cm = dy * scale_factor

        # Lazer noktasının Z derinliği
        z = laser_distance_cm / math.tan(math.radians(laser_angle_deg))

        # Dünya koordinatlarına dönüştürme (tablanın dönüş açısına göre)
        x_world = dx_cm * math.cos(angle_rad) - z * math.sin(angle_rad)
        y_world = dy_cm
        z_world = dx_cm * math.sin(angle_rad) + z * math.cos(angle_rad)

        # Nokta bulutuna ekle
        point_cloud.append([x_world, z_world, y_world])

    return point_cloud

# 3D nokta bulutunu görselleştirme
def visualize_point_cloud(point_cloud):
    point_cloud = np.array(point_cloud)
    if point_cloud.shape[0] == 0:
        print("3D nokta bulutu boş. Görselleştirilecek veri yok.")
        return

    fig = go.Figure(data=[go.Scatter3d(
        x=point_cloud[:, 0],
        y=point_cloud[:, 1],
        z=point_cloud[:, 2],
        mode='markers',
        marker=dict(
            size=2,
            color=point_cloud[:, 2],  # Z eksenine göre renk
            colorscale='Viridis',
            opacity=0.8
        )
    )])

    fig.update_layout(
        scene=dict(
            xaxis_title='X Axis',
            yaxis_title='Y Axis',
            zaxis_title='Z Axis',
        ),
        title="Interactive 3D Point Cloud",
        width=800,
        height=600
    )
    fig.show()

# Ana döngüde tarama işlemi
def scan():
    current_angle = 0
    angle_step = 1  # Her adımda motoru 1 derece döndür
    point_cloud = []  # 3D nokta bulutu

    try:
        control_laser("on")
        print("Tarama başlatılıyor...")

        while current_angle < 360:
            # IP kameradan görüntü al
            response = requests.get(url)
            if response.status_code == 200:
                # Görüntüyü bir numpy dizisine dönüştür
                img_array = np.array(bytearray(response.content), dtype=np.uint8)
                frame = cv2.imdecode(img_array, cv2.IMREAD_GRAYSCALE)

                # Görüntüyü işleme
                processed_frame = preprocess_image(frame)

                # Görüntü düzeltme ve lazer çizgisini tespit et
                points, result = detect_laser_line(processed_frame)

                # Görüntüde lazer çizgisini işaretle
                for x, y in points:
                    cv2.circle(processed_frame, (x, y), 1, (0, 255, 0), -1)
                cv2.imshow("Laser Detection", processed_frame)

                # 3D nokta bulutuna dönüştür
                if points:
                    point_cloud += convert_to_3d(points, current_angle)

                # Step motoru döndür ve açıyı güncelle
                rotate_step_motor(angle_step)  # 1 derece döndür
                current_angle += angle_step
                print(f"Current angle: {current_angle}")

            else:
                print("Kameradan görüntü alınamadı. URL'yi kontrol edin.")
                break

            # Çıkış için 'q' tuşuna bas
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        print("Tarama tamamlandı.")
        control_laser("off")

    except Exception as e:
        print(f"Hata: {e}")
        control_laser("off")

    finally:
        # 3D nokta bulutunu görselleştir
        print("3D nokta bulutu görselleştiriliyor...")
        if point_cloud:
            visualize_point_cloud(point_cloud)
        else:
            print("Nokta bulutu oluşturulamadı. Görselleştirsilecek veri yok.")
        # Pencereyi kapat
        cv2.destroyAllWindows()

# Tarama başlat
scan()
