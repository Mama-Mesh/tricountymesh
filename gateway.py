#!/usr/bin/env python3
"""
Tri-County Mesh gateway: listens to your Meshtastic radio and sends what it hears
to Supabase, so the live map on the website can show it.

What it sends: node names, hardware, battery, rough position, which nodes hear
each other, and the hops packets took. What it never sends: message text.

Setup (on a Raspberry Pi or laptop):
  pip install meshtastic requests
  Edit the settings below, then run:  python3 gateway.py
"""
import os, time, threading, datetime
import requests
from pubsub import pub
import meshtastic
import meshtastic.tcp_interface
import meshtastic.serial_interface

# ---------- settings ----------
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")          # https://abcd1234.supabase.co
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")  # the SECRET service_role key. Never put this on the website.
RADIO_HOST = os.environ.get("RADIO_HOST", "")              # Radio's Wi-Fi IP (e.g. 192.168.1.50). Leave blank to use USB.
NODE_SYNC_SECONDS = 60                                      # how often to push the full node list
# ------------------------------

if not SUPABASE_URL or not SUPABASE_KEY:
    raise SystemExit("Set SUPABASE_URL and SUPABASE_SERVICE_KEY first (see README).")

HEAD = {"apikey": SUPABASE_KEY, "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates,return=minimal"}
if SUPABASE_KEY.startswith("eyJ"):  # older-style keys also go in the Authorization header
    HEAD["Authorization"] = "Bearer " + SUPABASE_KEY

def iso(ts=None):
    return datetime.datetime.fromtimestamp(ts or time.time(), datetime.timezone.utc).isoformat()

def nid(num):
    try:
        return "!%08x" % (int(num) & 0xFFFFFFFF)
    except Exception:
        return str(num)

def post(table, rows, upsert=True):
    if not rows:
        return
    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/{table}"
    headers = dict(HEAD)
    if not upsert:
        headers["Prefer"] = "return=minimal"
    try:
        r = requests.post(url, json=rows, headers=headers, timeout=15)
        if r.status_code >= 300:
            print(f"[{table}] {r.status_code}: {r.text[:200]}")
    except Exception as e:
        print(f"[{table}] network error: {e}")

def node_row(n):
    user = n.get("user", {}) or {}
    p = n.get("position", {}) or {}
    m = n.get("deviceMetrics", {}) or {}
    lat = p.get("latitude", p.get("latitudeI", 0) / 1e7 if p.get("latitudeI") else None)
    lon = p.get("longitude", p.get("longitudeI", 0) / 1e7 if p.get("longitudeI") else None)
    if lat == 0 and lon == 0:
        lat = lon = None
    return {
        "id": user.get("id") or nid(n.get("num")),
        "long_name": user.get("longName"),
        "short_name": user.get("shortName"),
        "hw": user.get("hwModel"),
        "role": user.get("role"),
        "lat": lat, "lon": lon,
        "battery": m.get("batteryLevel"),
        "snr": n.get("snr"),
        "hops_away": n.get("hopsAway"),
        "last_heard": iso(n["lastHeard"]) if n.get("lastHeard") else None,
        "updated_at": iso(),
    }

def sync_nodes(iface):
    while True:
        try:
            rows = [node_row(n) for n in (iface.nodes or {}).values()]
            post("nodes", [r for r in rows if r["id"]])
            print(f"synced {len(rows)} nodes")
        except Exception as e:
            print("node sync error:", e)
        time.sleep(NODE_SYNC_SECONDS)

def on_receive(packet, interface):
    try:
        d = packet.get("decoded", {}) or {}
        kind = d.get("portnum", "ENCRYPTED")
        frm = packet.get("fromId") or nid(packet.get("from"))
        to = packet.get("toId") or nid(packet.get("to"))
        hops = None
        if packet.get("hopStart") is not None and packet.get("hopLimit") is not None:
            hops = int(packet["hopStart"]) - int(packet["hopLimit"])
        path = None
        if kind == "TRACEROUTE_APP":
            route = (d.get("traceroute") or {}).get("route") or []
            path = [nid(packet.get("to"))] + [nid(x) for x in route] + [frm]
        if kind == "NEIGHBORINFO_APP":
            info = d.get("neighborinfo") or {}
            me = nid(info.get("nodeId", packet.get("from")))
            rows = []
            for nb in info.get("neighbors", []) or []:
                a, b = sorted([me, nid(nb.get("nodeId"))])
                rows.append({"a": a, "b": b, "snr": nb.get("snr"), "updated_at": iso()})
            post("links", rows)
        post("packets", [{"from_id": frm, "to_id": to, "kind": kind, "hops": hops,
                          "path": path, "snr": packet.get("rxSnr"), "at": iso()}], upsert=False)
        print(f"{frm} {kind} hops={hops}")
    except Exception as e:
        print("packet error:", e)

def main():
    print("Connecting to radio…")
    iface = (meshtastic.tcp_interface.TCPInterface(hostname=RADIO_HOST) if RADIO_HOST
             else meshtastic.serial_interface.SerialInterface())
    pub.subscribe(on_receive, "meshtastic.receive")
    threading.Thread(target=sync_nodes, args=(iface,), daemon=True).start()
    print("Gateway running. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        iface.close()

if __name__ == "__main__":
    main()
