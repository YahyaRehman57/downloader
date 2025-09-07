import re
from lxml import html
from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from app.browser import SeleniumMixin
from app.schemas import VideoRequest, InstagramReelResponse, ErrorResponse
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse


instagram_bp = Blueprint("instagram", __name__)

def clean_url(url: str) -> str:
    parsed = urlparse(url)
    query_params = parse_qs(parsed.query)
    clean_query = urlencode(query_params, doseq=True)

    cleaned_url = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        clean_query,
        parsed.fragment
    ))

    return cleaned_url


@instagram_bp.route("/reel_detail", methods=["GET"])
def get_reel_details():
    try:
        url = request.args.get("url")
        if not url:
            error = ErrorResponse(error="ValidationError", detail="Missing required query param: url")
            return jsonify(error.model_dump()), 400

        reel_request = VideoRequest(url=url)
        title = None
        video_url = None

        scraper = SeleniumMixin()
        code = scraper.get_page_source(str(reel_request.url))
        scraper.browser.quit()
        restricted_video = "Restricted Video" in code
        if restricted_video:
            error = ErrorResponse(error="Restricted Video", detail="You must be 18 years old or over to see this video")
            return jsonify(error.model_dump()), 403


        tree = html.fromstring(code)
        title_nodes = tree.xpath("//meta[@property='og:title']/@content")
        if title_nodes:
            raw = title_nodes[0]
            title = re.sub(r'^.* on Instagram: "', '', raw).rstrip('"')

        scripts = tree.xpath("//script/text()")

        for script in scripts:
            if ".mp4" in str(script):
                script = script.replace("\\/", "/")

                match = re.search(r'https?://[^"\']+', str(script))
                if match:
                    video_url = clean_url(match.group())
                    break

        response = InstagramReelResponse(title=title, url=video_url)
        print(response.model_dump())
        return jsonify(response.model_dump()), 200

    except ValidationError as e:
        print("E is : ", str(e))
        error = ErrorResponse(error="ValidationError", detail=str(e))
        return jsonify(error.model_dump()), 400

    except Exception as e:
        print(e)
        error = ErrorResponse(error="ServerError", detail=str(e))
        return jsonify(error.model_dump()), 500