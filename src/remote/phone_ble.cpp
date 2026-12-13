#include "phone_ble.h"

#include <Arduino.h>
#include <BLE2902.h>
#include <BLEDevice.h>
#include <BLEServer.h>

namespace phoneble {

namespace {

constexpr uint32_t SNAPSHOT_PERIOD_MS = 2000;
constexpr uint32_t RECORD_GAP_MS = 15;
constexpr uint32_t PING_MIN_GAP_MS = 5000;

BLEServer *server = nullptr;
BLECharacteristic *statusChr = nullptr;

// Written from the Bluetooth task, read from loop().
volatile bool isConnected = false;
volatile bool snapshotWanted = false;
volatile bool pingWanted = false;
volatile bool restartAdvertising = false;

int nextRecord = -1;  // -1 idle, 0 summary, 1..N node N-1
uint32_t lastRecordMs = 0;
uint32_t lastSnapshotMs = 0;
uint32_t lastPingMs = 0;
bool pingEverSent = false;

class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *) override {
    isConnected = true;
    snapshotWanted = true;
  }
  void onDisconnect(BLEServer *) override {
    isConnected = false;
    restartAdvertising = true;
  }
};

class ControlCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *c) override {
    auto v = c->getValue();
    if (v.length() < 1) return;
    uint8_t cmd = (uint8_t)v[0];
    if (cmd == phone::CMD_SNAPSHOT) snapshotWanted = true;
    if (cmd == phone::CMD_PING) pingWanted = true;
  }
};

}  // namespace

void begin(const char *deviceName) {
  BLEDevice::init(deviceName);
  server = BLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());
  BLEService *svc = server->createService(phone::SERVICE_UUID);
  statusChr = svc->createCharacteristic(phone::STATUS_UUID,
                                        BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  statusChr->addDescriptor(new BLE2902());
  BLECharacteristic *control = svc->createCharacteristic(
      phone::CONTROL_UUID, BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
  control->setCallbacks(new ControlCallbacks());
  svc->start();

  BLEAdvertising *adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(phone::SERVICE_UUID);
  adv->setScanResponse(true);  // the name goes in the scan response, the UUID fills the advert
  BLEDevice::startAdvertising();
}

bool connected() { return isConnected; }

void requestSnapshot() { snapshotWanted = true; }

void loop(uint32_t nowMs, const logic::RemoteLogic &remote, const phone::RemoteInfo &info) {
  if (restartAdvertising) {
    restartAdvertising = false;
    nextRecord = -1;
    delay(50);  // let the stack finish the disconnect
    BLEDevice::startAdvertising();
  }
  if (!isConnected || !statusChr) return;

  if (nowMs - lastSnapshotMs >= SNAPSHOT_PERIOD_MS) snapshotWanted = true;
  if (snapshotWanted && nextRecord < 0) {
    snapshotWanted = false;
    nextRecord = 0;
    lastSnapshotMs = nowMs;
  }
  if (nextRecord < 0 || nowMs - lastRecordMs < RECORD_GAP_MS) return;

  uint8_t rec[phone::RECORD_LEN];
  size_t n = nextRecord == 0 ? phone::encodeSummary(remote, info, nowMs, rec, sizeof rec)
                             : phone::encodeNode(remote, nextRecord - 1, nowMs, rec, sizeof rec);
  if (n) {
    statusChr->setValue(rec, n);
    statusChr->notify();
  }
  lastRecordMs = nowMs;
  nextRecord++;
  if (nextRecord > remote.rowCount()) nextRecord = -1;
}

bool takePingRequest(uint32_t nowMs) {
  if (!pingWanted) return false;
  pingWanted = false;
  if (pingEverSent && nowMs - lastPingMs < PING_MIN_GAP_MS) return false;
  pingEverSent = true;
  lastPingMs = nowMs;
  return true;
}

}  // namespace phoneble
