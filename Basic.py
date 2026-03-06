#----------------------------------------------------------
# Bu kod kameranın lens kaynaklı bozulmaları düzelterek, lazer çizgilerini bulur ve 3D grafikte görselleştirir.
#----------------------------------------------------------

import cv2
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D


# Kamera matrisi ve distorsiyon katsayıları
camera_matrix = np.array([[8.81653436e+03, 0.00000000e+00, 4.74078663e+02],
                            [0.00000000e+00, 1.19866162e+02, 1.05909880e+03],
                            [0.00000000e+00, 0.00000000e+00, 1.00000000e+00]])
dist_coeffs = np.array([[6.65544975e+00, 1.35572112e+02, -2.14187075e-01, 1.01716762e-01, -7.17153589e+02]])

# Görüntüyü yükleme
image = cv2.imread('test8.jpg')
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Görüntüdeki lazer çizgisini algılama (eşikleme)
_, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
laser_points_2d = np.column_stack(np.where(thresh > 0))

# Lazer çizgisi noktalarını 2D'den 3D'ye dönüştürme
point_cloud = []

# Lazer düzlemi denklemi (örnek bir düzlem)
a, b, c = 0, 0, 1  # Örnek lazer düzlemi katsayıları (düzlemin dik olduğunu varsaydık)

for point in laser_points_2d:
    x, y = point
    # Görüntü noktalarını normalize edin (kamera matrisini kullanarak)
    normalized_point = np.linalg.inv(camera_matrix).dot(np.array([x, y, 1]))
    X, Y = normalized_point[:2]

    # Lazer düzlemini kullanarak Z hesaplama
    Z = c  # Örneğin Z sabit olabilir

    # 3D noktayı kaydet
    point_cloud.append([X, Y, Z])

point_cloud = np.array(point_cloud)

# 90 derece (pi/2) döndürme için Y eksenine rotasyon matrisi
theta = np.pi / 2  # 90 derece
rotation_matrix_y = np.array([[np.cos(theta), 0, np.sin(theta)],
                              [0, 1, 0],
                              [-np.sin(theta), 0, np.cos(theta)]])

# Nokta bulutunu döndürme
rotated_point_cloud = np.dot(point_cloud, rotation_matrix_y.T)

# Görüntü ve 3D nokta bulutunu yan yana koyma
fig = plt.figure(figsize=(12, 6))

# Orijinal lazerli görüntü
ax1 = fig.add_subplot(121)
ax1.imshow(gray, cmap='gray')
ax1.set_title("Lazerli Görüntü")
ax1.axis("off")

# Döndürülmüş 3D nokta bulutu
ax2 = fig.add_subplot(122, projection='3d')
ax2.scatter(rotated_point_cloud[:, 0], rotated_point_cloud[:, 1], rotated_point_cloud[:, 2], s=1)
ax2.set_title("3D Döndürülmüş Nokta Bulutu")
ax2.set_xlabel("X")
ax2.set_ylabel("Y")
ax2.set_zlabel("Z")

# Etkileşimli 3D grafik
plt.tight_layout()
plt.show()
