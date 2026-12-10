#!/usr/bin/env python3
import http.server
import socketserver
import json
import os
import platform
from datetime import datetime

PORT = 8090
KATALOG = [
    {"kode": "BRG01", "nama": "Beras Pandan Wangi 5kg", "harga": 72000},
    {"kode": "BRG02", "nama": "Minyak Goreng 2L", "harga": 36000},
    {"kode": "BRG03", "nama": "Gula Pasir 1kg", "harga": 17500},
    {"kode": "BRG04", "nama": "Kopi Bubuk UMKM 250g", "harga": 25000},
]
TRANSAKSI = []

class POSHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload, indent=2).encode())

    def do_GET(self):
        if self.path == "/pos/status":
            self._send_json(200, {
                "perangkat": "Terminal Kasir POS UMKM (Linux Embedded Mode)",
                "os_kernel": f"{platform.system()} {platform.release()}",
                "host": platform.node(),
                "pid": os.getpid(),
                "user_aktif": os.getenv("USER", "kasir"),
                "total_transaksi": len(TRANSAKSI),
                "waktu": datetime.now().isoformat(timespec="seconds")
            })
        elif self.path == "/pos/katalog":
            self._send_json(200, {"katalog": KATALOG})
        elif self.path == "/pos/transaksi":
            total_omzet = sum(t["subtotal"] for t in TRANSAKSI)
            self._send_json(200, {"omzet_hari_ini": total_omzet, "riwayat": TRANSAKSI})
        else:
            self._send_json(404, {"error": "Endpoint POS tidak ditemukan"})

    def do_POST(self):
        if self.path == "/pos/beli":
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or "{}")
            kode = data.get("kode", "BRG01")
            qty = int(data.get("qty", 1))
            barang = next((b for b in KATALOG if b["kode"] == kode), None)
            if not barang:
                return self._send_json(400, {"error": "Kode barang tidak valid"})
            trx = {
                "id": f"TRX-{len(TRANSAKSI)+1:03d}",
                "barang": barang["nama"],
                "qty": qty,
                "subtotal": barang["harga"] * qty,
                "waktu": datetime.now().strftime("%H:%M:%S")
            }
            TRANSAKSI.append(trx)
            self._send_json(201, {"status": "Transaksi Berhasil", "detail": trx})

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    with socketserver.TCPServer(("0.0.0.0", PORT), POSHandler) as httpd:
        print(f"POS UMKM aktif di port {PORT} (PID: {os.getpid()})")
        httpd.serve_forever()
