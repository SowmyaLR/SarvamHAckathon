import re
import time

from urllib.parse import urljoin, urlsplit

import certifi
import skia
import urllib3

from lxml import html

from sources import destination, fetch

from video.config import CONFIG


ALLOWED_MIME = {
    "image/png",
    "image/jpeg",
    "image/webp",
}


def discover_images(url: str) -> list[dict]:

    candidates = []
    seen = set()

    def add(raw_url, description, base):

        if not raw_url:
            return

        target = urljoin(
            base,
            raw_url.strip(),
        )

        if target in seen:
            return

        parts = urlsplit(target)

        if (
            parts.scheme != "https"
            or not parts.hostname
            or parts.username is not None
            or len(target) > 2048
        ):
            return

        seen.add(target)

        candidates.append({
            "id": f"S{len(candidates) + 1:02d}",
            "url": target,
            "description": (
                " ".join(
                    description.split()
                )[:160]
                or "Source image"
            ),
        })

    parts = urlsplit(url)

    repo = re.fullmatch(
        r"/([\w.-]+)/([\w.-]+)/?",
        parts.path,
        re.ASCII,
    )

    if parts.hostname == "github.com" and repo:

        owner, project = repo.groups()

        readme_url = (
            "https://raw.githubusercontent.com/"
            f"{owner}/{project}/HEAD/README.md"
        )

        final_url, mime, body = fetch(
            readme_url
        )

        for alt, target in re.findall(
            r"!\[([^\]]*)\]\(([^)\s]+)\)",
            body,
        ):

            add(
                target,
                alt,
                final_url,
            )

    else:

        final_url, mime, body = fetch(url)

        if mime != "text/html":
            return []

        page = html.fromstring(body)

        for node in page.xpath(
            "//article//img | //main//img"
        )[:30]:

            add(
                node.get("src")
                or node.get("data-src"),
                node.get("alt", ""),
                final_url,
            )

        for node in page.xpath(
            "//meta[@property='og:image']"
        )[:2]:

            add(
                node.get("content"),
                "Source preview image",
                final_url,
            )

    return candidates[
        :CONFIG.max_source_images
    ]


def download_image(url: str) -> bytes:

    deadline = time.monotonic() + 20

    for _ in range(3):

        if time.monotonic() >= deadline:

            raise ValueError(
                "Image download timed out."
            )

        host, address, path = destination(
            url
        )

        with urllib3.HTTPSConnectionPool(
            address,
            server_hostname=host,
            assert_hostname=host,
            ca_certs=certifi.where(),
            cert_reqs="CERT_REQUIRED",
            timeout=urllib3.Timeout(
                connect=4,
                read=5,
            ),
        ) as pool:

            response = pool.urlopen(
                "GET",
                path,
                redirect=False,
                retries=False,
                preload_content=False,
                headers={
                    "Host": host,
                    "User-Agent": "StoryRang/1.0",
                    "Accept-Encoding": "identity",
                },
            )

            try:

                redirect = (
                    response.get_redirect_location()
                )

                if redirect:

                    url = urljoin(
                        url,
                        redirect,
                    )

                    continue

                if response.status != 200:

                    raise ValueError(
                        "Image unavailable."
                    )

                mime = response.headers.get(
                    "Content-Type", ""
                ).split(";")[0].strip().lower()

                if mime not in ALLOWED_MIME:

                    raise ValueError(
                        "Unsupported image format."
                    )

                if response.headers.get(
                    "Content-Encoding",
                    "identity",
                ).lower() != "identity":

                    raise ValueError(
                        "Compressed response rejected."
                    )

                limit = CONFIG.max_image_bytes

                content_length = (
                    response.headers.get(
                        "Content-Length"
                    )
                )

                if (
                    content_length
                    and int(content_length) > limit
                ):

                    raise ValueError(
                        "Image is too large."
                    )

                data = bytearray()

                for chunk in response.stream(
                    16384,
                    decode_content=False,
                ):

                    if (
                        time.monotonic()
                        >= deadline
                    ):

                        raise ValueError(
                            "Image download timed out."
                        )

                    data.extend(chunk)

                    if len(data) > limit:

                        raise ValueError(
                            "Image is too large."
                        )

                encoded = skia.Data.MakeWithCopy(
                    bytes(data)
                )

                codec = skia.Codec.MakeFromData(
                    encoded
                )

                if codec is None:

                    raise ValueError(
                        "Invalid image data."
                    )

                info = codec.getInfo()

                if (
                    info.width() <= 0
                    or info.height() <= 0
                    or info.width() * info.height()
                    > CONFIG.max_image_pixels
                ):

                    raise ValueError(
                        "Image dimensions exceed limit."
                    )

                image = skia.Image.MakeFromEncoded(
                    encoded
                )

                if image is None:

                    raise ValueError(
                        "Image decoding failed."
                    )

                surface = skia.Surface(
                    image.width(),
                    image.height(),
                )

                surface.getCanvas().drawImage(
                    image, 0, 0
                )

                return bytes(
                    surface.makeImageSnapshot()
                    .encodeToData(
                        skia.kPNG, 100
                    )
                )

            finally:

                response.close()

    raise ValueError(
        "Too many image redirects."
    )