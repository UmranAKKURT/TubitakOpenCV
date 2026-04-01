import cv2
import os

# ================= AYARLAR =================
IMAGE_FOLDER = 'img1'  # Fotoğrafların olduğu klasör
OUTPUT_VIDEO = 'hazir_video.mp4'  # Çıkacak video adı
FPS = 30  # Saniyede kaç kare oynatsın? (Genelde 30 iyidir)


# ===========================================

def images_to_video():
    # Klasördeki dosyaları al
    if not os.path.exists(IMAGE_FOLDER):
        print(f"HATA: '{IMAGE_FOLDER}' klasörü bulunamadı!")
        return

    images = [img for img in os.listdir(IMAGE_FOLDER) if
              img.endswith(".jpg") or img.endswith(".png") or img.endswith(".jpeg")]

    # Dosyaları isme göre sırala (Örn: 1.jpg, 2.jpg...)
    # Bu satır, isimler düzgün sıralansın diye önemlidir
    images.sort()

    if len(images) == 0:
        print("Klasörde hiç resim (jpg, png) bulunamadı!")
        return

    # İlk resimden boyutları öğren
    frame = cv2.imread(os.path.join(IMAGE_FOLDER, images[0]))
    height, width, layers = frame.shape

    # Video yazıcıyı başlat
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # mp4 formatı
    video = cv2.VideoWriter(OUTPUT_VIDEO, fourcc, FPS, (width, height))

    print(f"Toplam {len(images)} fotoğraf videoya dönüştürülüyor...")

    for image in images:
        img_path = os.path.join(IMAGE_FOLDER, image)
        frame = cv2.imread(img_path)
        video.write(frame)  # Kareyi videoya ekle

    cv2.destroyAllWindows()
    video.release()
    print(f"✅ İŞLEM TAMAM! Video oluşturuldu: {OUTPUT_VIDEO}")


if __name__ == "__main__":
    images_to_video()