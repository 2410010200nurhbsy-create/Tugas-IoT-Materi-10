import time
import random
import paho.mqtt.client as mqtt

# 1. Konfigurasi Broker & Topik (GANTI 2410010200 DENGAN NIM KAMU!)
BROKER = "localhost"  # Ganti ke "broker.hivemq.com" jika tidak menyalakan Mosquitto lokal
PORT = 1883
NIM = "2410010200"

TOPIC_SUHU  = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM   = f"iot/{NIM}/aktuator/pwm"

# Status awal perangkat virtual
status_relay = "OFF"
nilai_pwm = 0

# Fungsi saat berhasil terhubung ke Broker
def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        print(f"[TERHUBUNG] Berhasil konek ke MQTT Broker ({BROKER})")
        client.subscribe(TOPIC_RELAY)
        client.subscribe(TOPIC_PWM)
        print(f"[SUBSCRIBE] Mendengarkan topik:\n - {TOPIC_RELAY}\n - {TOPIC_PWM}\n")
    else:
        print(f"[GAGAL] Koneksi ditolak, kode error: {reason_code}")

# Fungsi saat menerima perintah dari Dashboard Node-RED
def on_message(client, userdata, msg):
    global status_relay, nilai_pwm
    topik = msg.topic
    pesan = msg.payload.decode("utf-8")

    if topik == TOPIC_RELAY:
        status_relay = pesan
        kondisi_gpio = "HIGH (NYALA)" if pesan == "ON" else "LOW (MATI)"
        print(f"\n>>> [KONTROL RELAY - GPIO 26] Perintah: {pesan} -> Status Relay: {kondisi_gpio}")

    elif topik == TOPIC_PWM:
        nilai_pwm = int(float(pesan))
        persen_terang = round((nilai_pwm / 255) * 100)
        bar_led = "█" * (persen_terang // 5) + "-" * (20 - (persen_terang // 5))
        print(f"\n>>> [KONTROL PWM - GPIO 2] Nilai: {nilai_pwm}/255 ({persen_terang}%) | LED: [{bar_led}]")

# Inisialisasi Client MQTT (Kompatibel dengan paho-mqtt v2.x)
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

print("Menghubungkan ke broker...")
client.connect(BROKER, PORT, 60)

# Jalankan loop penerimaan pesan di latar belakang
client.loop_start()

try:
    while True:
        # Simulasi pembacaan suhu DHT22 (antara 25.0°C - 34.0°C)
        suhu_virtual = round(random.uniform(25.0, 34.0), 2)
        
        # Kirim data suhu ke Node-RED setiap 3 detik
        client.publish(TOPIC_SUHU, str(suhu_virtual))
        print(f"[SENSOR DHT22] Suhu terkirim: {suhu_virtual} °C | Relay: {status_relay} | PWM: {nilai_pwm}")
        
        time.sleep(3)

except KeyboardInterrupt:
    print("\nProgram dihentikan.")
    client.loop_stop()
    client.disconnect()