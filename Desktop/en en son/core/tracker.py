# core/tracker.py
import cv2
import config
import math
import csv
import datetime
import os
import firebase_admin
from firebase_admin import credentials, db
import datetime

# --- FIREBASE KURULUMU ---
# Dosya adının anahtar.json olduğundan emin ol
cred = credentials.Certificate("anahtar.json")
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://tubitakproje2026-5efbd-default-rtdb.europe-west1.firebasedatabase.app/'
})

def buluta_yaz(sayi):
    try:
        ref = db.reference('bina_durumu')
        ref.set({
            'icerideki_kisi': sayi,
            'son_guncelleme': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        print(f"Bulut Güncellendi: {sayi}")
    except Exception as e:
        print(f"Bulut Hatası: {e}")

# Ses kütüphanesi (Sadece Windows'ta çalışır, hata vermemesi için try-except)
try:
    import winsound
except ImportError:
    winsound = None


class LineCounter:
    def __init__(self):
        self.inside_count = 0
        self.last_side = {}
        if not os.path.exists(config.LOG_FILE_NAME):
            with open(config.LOG_FILE_NAME, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Tarih", "Saat", "Kisi ID", "Islem", "Toplam Icerideki"])

    def process_frame(self, frame, results, line_start, line_end, roi_offset=(0, 0), is_reversed=False):
        if line_start is None or line_end is None: return frame

        current_line_color = config.COLOR_LINE
        line_thickness = 2
        off_x, off_y = roi_offset if roi_offset else (0, 0)

        for r in results:
            if r.boxes.id is None: continue

            for box, track_id in zip(r.boxes, r.boxes.id):
                tid = int(track_id)
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                x1 += off_x;
                x2 += off_x;
                y1 += off_y;
                y2 += off_y
                cx = (x1 + x2) // 2;
                cy = y2

                distance = self._point_line_distance(cx, cy, line_start, line_end)

                if distance < -config.OFFSET:
                    current_side = -1
                elif distance > config.OFFSET:
                    current_side = 1
                else:
                    if tid in self.last_side:
                        current_side = self.last_side[tid]
                    else:
                        continue

                if tid not in self.last_side:
                    self.last_side[tid] = current_side
                    continue

                prev_side = self.last_side[tid]

                # GEÇİŞ TESPİT EDİLDİ
                if prev_side * current_side == -1:

                    # --- YÖN DÜZELTME MANTIĞI ---
                    # Normalde: -1 Giriş, 1 Çıkış
                    # Ters Mod: 1 Giriş, -1 Çıkış
                    real_side = current_side
                    if is_reversed:
                        real_side = current_side * -1

                    event_type = ""
                    if real_side == -1:  # GİRİŞ
                        self.inside_count += 1
                        event_type = "GIRIS"
                        current_line_color = config.COLOR_ENTER
                        self._play_sound(1000)  # İnce Ses (Giriş)
                    else:  # ÇIKIŞ
                        self.inside_count -= 1
                        event_type = "CIKIS"
                        current_line_color = config.COLOR_EXIT
                        self._play_sound(500)  # Kalın Ses (Çıkış)

                    self.inside_count = max(0, self.inside_count)
                    line_thickness = 5
                    self._log_to_csv(tid, event_type)

                    buluta_yaz(self.inside_count)

                self.last_side[tid] = current_side

                cv2.rectangle(frame, (x1, y1), (x2, y2), config.COLOR_BOX, 2)
                cv2.putText(frame, f"ID {tid}", (x1, y1 - 8), config.FONT, 0.5, config.COLOR_BOX, 2)

        # Kapasite Kontrolü
        if hasattr(config, 'MAX_CAPACITY') and self.inside_count > config.MAX_CAPACITY:
            h, w = frame.shape[:2]
            cv2.putText(frame, "!!! KAPASITE DOLDU !!!", (50, h // 2), config.FONT, 2, (0, 0, 255), 5)
            cv2.rectangle(frame, (0, 0), (w, h), (0, 0, 255), 20)

        cv2.line(frame, line_start, line_end, current_line_color, line_thickness)
        cv2.putText(frame, f"SAYAC: {self.inside_count}", (20, 40), config.FONT, 1, config.COLOR_TEXT, 2)

        return frame

    def _point_line_distance(self, px, py, start, end):
        x1, y1 = start;
        x2, y2 = end
        numerator = (x2 - x1) * (y1 - py) - (x1 - px) * (y2 - y1)
        denominator = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        if denominator == 0: return 0
        return numerator / denominator

    def _log_to_csv(self, tid, action):
        now = datetime.datetime.now()
        try:
            with open(config.LOG_FILE_NAME, mode='a', newline='') as file:
                writer = csv.writer(file)
                writer.writerow([now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), tid, action, self.inside_count])
            print(f"KAYIT: {action} - ID:{tid}")
        except:
            pass

    def _play_sound(self, freq):
        # Sadece Windows'ta ses çıkarır. Linux/Mac'te hata vermez, sessiz çalışır.
        if winsound:
            # SND_ASYNC: Kodun donmasını engeller, sesi arka planda çalar
            import threading
            threading.Thread(target=winsound.Beep, args=(freq, 200)).start()