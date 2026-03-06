
#include <AccelStepper.h>

// DRV8825 pinleri
#define DIR_PIN 5
#define STEP_PIN 2
#define ENABLE_PIN 8

// Mikrostep pinleri (MS1, MS2, MS3)
#define MS1_PIN 5
#define MS2_PIN 6
#define MS3_PIN 7

// Lazer pinleri
#define LASER1_PIN 4  // Lazer 1
#define LASER2_PIN 7  // Lazer 2

AccelStepper stepper(AccelStepper::DRIVER, STEP_PIN, DIR_PIN);

void setup() {
  // DRV8825 mikrostep pinlerini ayarla
  pinMode(MS1_PIN, OUTPUT);
  pinMode(MS2_PIN, OUTPUT);
  pinMode(MS3_PIN, OUTPUT);

  // 1/32 step modu için pin ayarları
  digitalWrite(MS1_PIN, HIGH);
  digitalWrite(MS2_PIN, HIGH);
  digitalWrite(MS3_PIN, HIGH);

  // Step motor kontrolü için başlangıç ayarları
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, LOW);  // Motoru etkinleştir

  stepper.setMaxSpeed(2000);       // Maksimum hız (adım/saniye)
  stepper.setAcceleration(500);    // İvme (adım/saniye²)

  // Lazerler için pin ayarları
  pinMode(LASER1_PIN, OUTPUT);
  pinMode(LASER2_PIN, OUTPUT);

  // Başlangıçta lazerler kapalı
  digitalWrite(LASER1_PIN, LOW);
  digitalWrite(LASER2_PIN, LOW);

  Serial.begin(115200);  // Seri haberleşme başlat
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');

    if (command == "LASER_ON") {  // Lazerleri aç
      digitalWrite(LASER1_PIN, HIGH);
      digitalWrite(LASER2_PIN, HIGH);
      Serial.println("Lazerler açıldı.");
    } 
    else if (command == "LASER_OFF") {  // Lazerleri kapat
      digitalWrite(LASER1_PIN, LOW);
      digitalWrite(LASER2_PIN, LOW);
      Serial.println("Lazerler kapatıldı.");
    } 
    else if (command.startsWith("ROTATE")) {  // Step motoru hareket ettir
      int steps = command.substring(7).toInt();
      stepper.moveTo(stepper.currentPosition() + steps);
      while (stepper.distanceToGo() != 0) {
        stepper.run();
      }
      Serial.println("Motor hareketi tamamlandı.");
    } 
    else if (command == "DISABLE_MOTOR") {  // Motoru devre dışı bırak
      digitalWrite(ENABLE_PIN, HIGH);
      Serial.println("Motor devre dışı bırakıldı.");
    } 
    else if (command == "ENABLE_MOTOR") {  // Motoru etkinleştir
      digitalWrite(ENABLE_PIN, LOW);
      Serial.println("Motor etkinleştirildi.");
    }
  }
}