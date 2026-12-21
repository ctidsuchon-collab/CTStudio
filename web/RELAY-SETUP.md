# CTStudio relay — setup guide

Many news sites and the Project Gutenberg library block requests that come straight from a web
browser. A **relay** fetches them for CTStudio and passes them back.

**Do you need one?**
- **Android app (APK):** no. The app has a relay built in.
- **Web version** (opened in a browser, or installed from a website): a relay makes news and
  "Find free books" downloads work reliably.

The 200 built-in books never need a relay.

Pick **one** of the options below. When it's running, paste its address into
**CTStudio → News → ⚙ Connections → Save → ▶ Test connections**.

---

## Option 1 — Google Apps Script (recommended · free · nothing to install)

Runs on Google's servers under your Google account. You need no server, no credit card and no
computer left switched on. The free quota is about 20,000 downloads a day.

1. Open **https://script.google.com** and sign in.
2. Click **New project**. Delete the sample code.
3. Paste everything from **`relay-google-apps-script.gs`**, then click 💾 **Save**.
4. Click **Deploy → New deployment**. Click the ⚙ gear and choose **Web app**, then set:
   - **Execute as:** Me
   - **Who has access:** Anyone
5. Click **Deploy**, then **Authorize access** and choose your account.
6. Google shows a warning. Click **Advanced → Go to CTStudio relay (unsafe) → Allow**. The warning
   appears only because you wrote the script yourself.
7. Copy the **Web app URL**. It ends in `/exec`, for example
   `https://script.google.com/macros/s/AKfycb…/exec`.
8. Paste it into CTStudio → Connections → **Save**.

To change the script later, use **Deploy → Manage deployments → ✏ Edit → Version: New version →
Deploy**. The address stays the same.

One limit: news photos aren't fetched through this relay. The app loads them directly instead.

---

## Option 2 — Your own PC, Mac or Raspberry Pi (free · works on your Wi-Fi)

`relay_server.py` and `relay-server.js` are in the same folder as CTStudio's `index.html`. Run
either one from inside that folder. Either one also **serves the whole CTStudio app** to every
phone and tablet on your Wi-Fi.

**Python** (included with Mac and Linux; on Windows install it from python.org):

```
python3 relay_server.py              (Windows: py relay_server.py)
```

**or Node.js** (version 18 or newer):

```
node relay-server.js
```

It prints something like:

```
Relay address for CTStudio:  http://192.168.1.20:8787
```

- Open that address on a phone on the same Wi-Fi. CTStudio opens with the relay already working.
  Paste the same address into ⚙ Connections.
- To use a different port, run `python3 relay_server.py 9000` or `PORT=9000 node relay-server.js`.
- If phones can't connect, allow the port through the PC's firewall. On Windows, click
  **"Allow access"** when the prompt appears.
- Keep the window open while you use it.

A page loaded over **https** (for example GitHub Pages) can't call an `http://` relay on your PC;
browsers block this. Either open CTStudio from the relay address itself, or use Option 1 or 3.

---

## Option 3 — Free online hosting (works from anywhere)

**Deno Deploy** (free, sign in with GitHub):

1. Go to **https://dash.deno.com** and create a new **Playground**.
2. Paste everything from **`relay-deno.ts`** and click **Save & Deploy**.
3. Copy the address (`https://something.deno.dev`) into CTStudio.

**Render.com** (free web service):

1. Put **`relay-server.js`** in a new GitHub repository.
2. On Render, choose **New → Web Service** and pick that repository, then set:
   - **Runtime:** Node
   - **Build command:** leave empty
   - **Start command:** `node relay-server.js`
   - **Instance type:** Free
3. Copy the `https://….onrender.com` address into CTStudio.

The free tier sleeps when idle, so the first download after a break can take about 30 seconds.

---

## Safety

- Every relay only passes through the sites CTStudio uses: news feeds, the Gutenberg library,
  GitHub book files, weather, rain radar and flight data. Nobody can use your relay to browse
  other websites.
- The PC and hosted relays also pass **pictures** from any site, because news photos come from
  many different websites.
  - They never connect to your own computer or home network (for example your router).
  - To turn picture relaying off, set `ALLOW_IMAGES_ANY_HOST` to `false` in the file.
- Nothing is logged or stored except a short cache that makes repeat downloads faster.
