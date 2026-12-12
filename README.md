# Tony Rado's Pro Shop website

- Edit `content.json` (hours, prices, rack, Honor Roll), then run `python3 build.py`. The finished site is in `public/`.
- Ball list: put a square photo in `static/img/balls/` and add to `rack`: `{"brand":"","name":"","photo":"file.jpg","home":true}`. `home` puts it on the home page.
- `showServicePrices`: true shows service prices. `showPrices`: false hides bag and accessory prices. Ball prices are never shown.
- Honor Roll: add `["Name","300"]` to `honorRoll`. The page and menu link appear once there is at least one.
- The contact form uses Netlify Forms. Set the notification email in Netlify under Forms. If sending fails, it opens the visitor's email app.
- `"draft": true` brings back the yellow draft strip and hides the site from Google.
- `public/_redirects` sends the old page addresses to the new ones (Netlify and Cloudflare Pages format).
- DNS: change only the website records (root and www). Leave the mail (MX, mail, TXT) records alone.

Confirm with Tony: winter and summer hours, the date summer hours end, Sundays after New Year's, all prices,
brands, 40+ years and certification wording, whether he does one-on-one lessons, photo permission, public email.

Bag and accessory photos live in `static/img/gear/`, brand logos in `static/img/brands/`. Brand names, logos and links are in `content.json`.
Brand logos belong to their makers. Have Tony confirm he's a dealer for each brand shown before launch.

In `rack`, `released` is the maker’s date (optional). A ball with a future date shows “Comes out ...” until that day.

Bags: `bagGroups` in `content.json` is what is in the shop, from Tony’s photos of December 12, 2026. Photos are in `static/img/gear/`, with price tags covered.

Images: use WebP, about twice the size they show at (bags 460px wide, balls 440px). The build adds a fingerprint to each file name so browsers can cache it for a year.
