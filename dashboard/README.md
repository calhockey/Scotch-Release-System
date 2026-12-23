# Phone status dashboard

`index.html` is a single page with no dependencies. It connects to the transmitter over Bluetooth LE and shows every receiver: online or offline, battery, state (holding, armed, released), the last arm/fire round result, and signal strength both ways.

It is status only. The phone can ask the transmitter to poll the receivers now, but arming and firing stay on the physical switches.

## How it gets the data

The receivers don't change: the transmitter already polls them about every 30 s and keeps each one's last STATUS. The transmitter advertises as **SCOTCH Porterhouse** and sends that table to the phone every 2 s while it is connected. Bluetooth stays off on the receivers, so their battery life is unchanged.

A unit counts as **online** if the transmitter heard it within 2.5 poll periods (75 s). Battery percent is a rough resting 1S LiPo curve; low battery (below 3.5 V) comes from the receiver itself.

The record format and UUIDs are in `lib/logic/src/phone_status.h`. The page's decoder must match it.

On the solenoid receiver board (the fallback), a unit also reports a solenoid supply fault or a capacitor that is still charged. The transmitter's own screen shows these as FAULT and LIVE; this page doesn't show them yet.

## Opening it

Web Bluetooth needs Chrome on Android (or desktop Chrome/Edge), and the page must come from https or localhost. On an iPhone use the free Bluefy browser.

- Quick test on a laptop: `python3 -m http.server -d dashboard 8000`, then open http://localhost:8000 in Chrome.
- On the phone: host the file anywhere with https (GitHub Pages, Netlify Drop, Cloudflare Pages). It is one file, so any static host works.
- Demo without hardware: add `?demo` to the URL.

The page keeps the screen awake while connected and reconnects by itself if the transmitter goes out of range.
