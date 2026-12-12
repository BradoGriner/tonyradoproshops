# Tony Rado's Pro Shop website

- Edit `content.json` (hours, prices, rack, Honor Roll), then run `python3 build.py`. The finished site is in `public/`.
- Ball list: put a square photo in `static/img/balls/` and add to `rack`: `{"brand":"","name":"","photo":"file.jpg","home":true}`. `home` puts it on the home page.
- `showPrices`: false hides every price on the site. Prices stay in `content.json`.
- Honor Roll: add `["Name","300"]` to `honorRoll`. The page and menu link appear once there is at least one.
- `formEndpoint`: empty means the form opens the visitor's email app. Put a form service URL here to send directly.
- At launch set `"draft": false`. That removes the yellow strip and lets Google index the site.
- `public/_redirects` sends the old page addresses to the new ones (Netlify and Cloudflare Pages format).
- DNS: change only the website records (root and www). Leave the mail (MX, mail, TXT) records alone.

Confirm with Tony: winter and summer hours, the date summer hours end, Sundays after New Year's, all prices,
brands, 40+ years and certification wording, whether he does one-on-one lessons, photo permission, public email.

Bag and accessory photos live in `static/img/gear/`, brand logos in `static/img/brands/`. Brand names, logos and links are in `content.json`.
Brand logos belong to their makers. Have Tony confirm he's a dealer for each brand shown before launch.

New releases are in `newReleases` in `content.json` (`released` is the maker's date; `home` shows it on the home page). When Tony has one in stock, copy it to `rack`.
