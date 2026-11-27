import shutil
from hashlib import sha256
from html import escape
from ipaddress import IPv6Address
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

import segno


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Proxies.txt"
SITE = ROOT / "site"
OUTPUT = ROOT / "dist"


def read_proxies():
    for line_number, line in enumerate(SOURCE.read_text(encoding="utf-8-sig").splitlines(), 1):
        link = line.strip()
        if not link:
            continue

        try:
            url = urlsplit(link)
            query = parse_qs(url.query, keep_blank_values=True, strict_parsing=True)
            if (
                (url.scheme, url.netloc, url.path) != ("https", "t.me", "/proxy")
                or url.fragment
                or any(char.isspace() or ord(char) < 32 for char in link)
                or not all(
                    len(query.get(key, [])) == 1 and query[key][0]
                    for key in ("server", "port", "secret")
                )
            ):
                raise ValueError

            server = query["server"][0]
            port = query["port"][0]
            if any(char.isspace() for char in server) or not (port.isascii() and port.isdecimal()):
                raise ValueError
            if not 1 <= int(port) <= 65535:
                raise ValueError
            if ":" in server:
                server = f"[{IPv6Address(server.removeprefix('[').removesuffix(']'))}]"
        except ValueError:
            raise SystemExit(f"{SOURCE.name}:{line_number}: некорректная ссылка Telegram") from None

        yield line_number, link, server, port


def render_row(directory, line_number, link, server, port):
    digest = sha256(link.encode("utf-8")).hexdigest()
    filename = f"qr/{digest}.png"
    try:
        qr = segno.make_qr(link, error="m", encoding="utf-8")
    except segno.DataOverflowError:
        raise SystemExit(f"{SOURCE.name}:{line_number}: ссылка слишком длинная для QR-кода") from None

    qr.save(directory / filename, scale=4)
    size, _ = qr.symbol_size(scale=2)
    safe_link = escape(link)
    safe_server = escape(server)
    return f"""          <tr>
            <td>
              <a class="proxy-link" href="{safe_link}">
                <span class="proxy-label">
                  <span class="proxy-address">{safe_server}<wbr><span class="proxy-port">:{port}</span></span>
                  <span class="arrow-icon" aria-hidden="true"></span>
                </span>
                <span class="proxy-url" aria-hidden="true">{safe_link}</span>
              </a>
            </td>
            <td>
              <button class="qr-frame" type="button" aria-label="Скопировать QR-код для {safe_server}:{port}">
                <img src="{filename}" width="{size}" height="{size}" loading="lazy"
                     alt="QR-код для {safe_server}:{port}">
              </button>
            </td>
          </tr>"""


def main():
    proxies = list(read_proxies())
    if not proxies:
        raise SystemExit(f"{SOURCE.name}: в списке нет ссылок")

    template = Template((SITE / "index.html").read_text(encoding="utf-8"))
    with TemporaryDirectory(prefix=".site-", dir=ROOT) as temporary:
        output = Path(temporary) / "dist"
        (output / "qr").mkdir(parents=True)
        shutil.copyfile(SOURCE, output / SOURCE.name)
        for asset in ("styles.css", "theme.js", "clipboard.js"):
            shutil.copyfile(SITE / asset, output / asset)
        rows = [render_row(output, *proxy) for proxy in proxies]
        index = template.substitute(rows="\n".join(rows), count=len(rows))
        (output / "index.html").write_text(index, encoding="utf-8")

        if OUTPUT.exists():
            shutil.rmtree(OUTPUT)
        output.rename(OUTPUT)

    print(f"Сайт собран в {OUTPUT.name}/. Ссылок и QR-кодов: {len(proxies)}")


if __name__ == "__main__":
    main()
