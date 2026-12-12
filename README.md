# Tri-County Mesh

Website and live mesh map for Delaware, Chenango and Otsego counties, NY.

- `index.html`: the main site
- `live.html`: the live map (nodes, radio links, message hops)
- `config.js`: live map settings
- `gateway/`: the program that feeds real radio data to the map

The map shows **demo data** until you finish Part 2, so you can put the site up today.

---

## Part 1: Put the site on GitHub (about 10 minutes, works from a phone)

1. Go to github.com and create a free account.
2. Tap **+** → **New repository**. Name it `tricountymesh`, set it to **Public**, and tap **Create repository**.
3. Tap **uploading an existing file**. Upload `index.html`, `live.html`, `config.js` and `README.md`. Tap **Commit changes**.
4. Open **Settings** → **Pages**. Under "Branch", pick **main** and **/ (root)**, then tap **Save**.
5. Wait a minute or two. Your site is live at `https://YOUR-USERNAME.github.io/tricountymesh/`.

**Own domain (optional):** buy `tricountymesh.com`, then in **Settings → Pages → Custom domain** type it in and follow GitHub's DNS steps.

## Part 2: Make the map live (needs a laptop or the Pi)

### A. Create the free database
1. Go to supabase.com, sign up, and create a new project.
2. Open **SQL Editor** → **New query**. Paste in everything from `gateway/supabase.sql`, then tap **Run**.
3. Open **Project Settings → API**. Copy three things:
   - **Project URL**
   - **anon public** key (safe to put on the website)
   - **service_role** key (SECRET: only goes on the Pi, never on GitHub)

### B. Connect the website
Edit `config.js` on GitHub (tap the file, then the pencil icon). Paste the Project URL and the **anon** key. Commit the change.

### C. Turn on mesh features on every node
In the Meshtastic app on each radio:
- **Module settings → Neighbor Info:** turn it ON. This makes the lines between nodes.
- **Position → Position precision:** set it to roughly 1–2 miles if you don't want an exact spot shared. The website rounds positions to about 1.5 miles as well.

### D. Run the gateway
Use a radio that stays home and sits up high, like the Heltec on Wi-Fi.

On the Pi or laptop:
```
pip install meshtastic requests
export SUPABASE_URL="https://YOUR-PROJECT.supabase.co"
export SUPABASE_SERVICE_KEY="your-secret-service-role-key"
export RADIO_HOST="192.168.1.50"   # the radio's Wi-Fi IP. Skip this line if it's plugged in by USB.
python3 gateway/gateway.py
```
Once it says "Gateway running", the map fills in with real nodes. Leave it running. On a Pi you can set it to start on boot.

---

## Notes
- **Chat, the board, profiles, photos and the community tools** on the main site currently store their data through Claude. On GitHub they show "not available" until they're moved to Supabase. That's the next step.
- **Privacy:** message text is never stored. Positions are rounded. Never post addresses.
