# ----------------------------------------------------------
# Bu kod IP kameradan canlı video akışı alır, kırmızı renkli sticker'ı tespit eder ve 'S' tuşu ile kaydedilen sticker merkez noktalarından
# tablo merkezini hesaplar.
#
#   1-) Kamera Açma:
#       cv2.VideoCapture fonksiyonu kullanılarak belirtilen URL'den video akışı başlatılır.
#
#   2-) Sticker Tespiti:
#       a) Alınan görüntü BGR'den HSV renk uzayına dönüştürülür.
#       b) Kırmızı renk için iki ayrı HSV aralığı tanımlanır (0-10 ve 170-180) ve bu aralıklara göre maskeler oluşturulur.
#       c) Oluşturulan maskeler birleştirilip erozyon ve genişletme uygulanarak gürültü azaltılır.
#       d) Maskeden konturlar bulunur; en büyük kontur seçilerek minimum çevreleyen daire hesaplanır.
#
#   3-) Sticker Görselleştirme:
#       Tespit edilen sticker'ın etrafına minimum çevreleyen daire çizilir, merkez noktası belirlenir ve sticker koordinatları görüntüye yazılır.
#
#   4-) Sticker Merkez Noktalarını Kaydetme ve Tablo Merkezinin Hesaplanması:
#       a) Kullanıcı 'S' tuşuna bastığında tespit edilen sticker merkezi kaydedilir.
#       b) 4 nokta kaydedildiğinde, bu noktaların ortalama koordinatları hesaplanarak tablonun merkez koordinatı belirlenir.
#
#   5-) Sonuçların Gösterimi ve Çıkış:
#       a) İşlenmiş görüntü ekranda gösterilir.
#       b) 'Q' tuşuna basıldığında video akışı sonlandırılır ve tüm pencereler kapatılır.
# ----------------------------------------------------------

import cv2
import numpy as np


def main():
    cap = cv2.VideoCapture("http://192.168.1.106:8080/video")

    # Kaydedilen sticker merkez noktaları
    saved_points = []

    print("Kamera açıldı. Sticker'ı tespit edince 'S' tuşuna basarak koordinat kaydedin.")
    print("Çıkmak için 'Q' tuşuna basın.")
    print("4 farklı açı (0°, 90°, 180°, 270°) için kaydetme yaptıktan sonra tablo merkezini hesaplayacak...\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Kamera akışı okunamadı veya bağlantı hatası!")
            break

        # BGR'den HSV renk uzayına dönüştür
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Kırmızı renk için iki ayrı aralık belirlenir (kırmızı HSV'de 0-10 ve 170-180 aralığındadır)
        lower_red1 = np.array([0, 120, 70])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 120, 70])
        upper_red2 = np.array([180, 255, 255])

        # Maskeleri oluştur (kırmızı alanları beyaz, diğer her yeri siyah yap)
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = mask1 + mask2

        # Gürültü azaltmak için erozyon ve genişletme
        mask = cv2.erode(mask, None, iterations=2)
        mask = cv2.dilate(mask, None, iterations=2)

        # Konturları bul
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        center = None

        if len(contours) > 0:
            # En büyük konturu al (sticker'ın en büyük kırmızı alan olduğu varsayımı)
            c = max(contours, key=cv2.contourArea)
            # Kontura minimum çevreleyen daire bul
            (x, y), radius = cv2.minEnclosingCircle(c)
            if radius > 5:  # Dairenin küçük olmaması için bir eşik
                center = (int(x), int(y))
                # Sticker'ın etrafına daire çiz
                cv2.circle(frame, center, int(radius), (0, 255, 255), 2)
                cv2.circle(frame, center, 5, (0, 0, 255), -1)
                cv2.putText(frame, f"Sticker: {center}",
                            (center[0] + 10, center[1]),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.5,
                            (0, 255, 0), 2)

        # Görüntüyü ekrana ver
        cv2.imshow("Sticker Detection", frame)
        key = cv2.waitKey(1) & 0xFF

        # 'q' tuşu ile çık
        if key == ord('q'):
            break

        # 's' tuşuna basınca, o anki sticker merkezini kaydet
        if key == ord('s') and center is not None:
            saved_points.append(center)
            print(f"Kaydedilen nokta: {center}")
            # 4 nokta kaydedilince tablo merkezini hesapla
            if len(saved_points) == 4:
                avg_x = sum([p[0] for p in saved_points]) / 4.0
                avg_y = sum([p[1] for p in saved_points]) / 4.0
                print(f"Tablanın MERKEZ piksel koordinatı: ({avg_x:.2f}, {avg_y:.2f})")
                saved_points = []  # Tekrar ölçüm yapmak isterseniz listeyi sıfırlayabilirsiniz

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
