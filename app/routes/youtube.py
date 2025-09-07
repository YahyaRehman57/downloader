import os
from lxml import html
from pytubefix import YouTube
from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from app.browser import SeleniumMixin
from app.schemas import VideoRequest, YTVideoResponse, YTStreamResponse, ErrorResponse

youtube_bp = Blueprint("youtube", __name__)

@youtube_bp.route("/video_detail", methods=["GET"])
def get_video_details():
    try:
        url = request.args.get("url")
        if not url:
            error = ErrorResponse(
                error="ValidationError",
                detail="Missing required query param: url"
            )
            return jsonify(error.model_dump()), 400

        try:
            video_request = VideoRequest(url=url)
            yt = YouTube(str(video_request.url))

            streams_info = []
            seen_resolutions = set()
            for stream in yt.streams.filter(file_extension="mp4"):
                if not stream.resolution or stream.resolution in seen_resolutions:
                    continue

                streams_info.append(YTStreamResponse(
                    resolution=stream.resolution,
                    has_audio=stream.is_progressive or stream.includes_audio_track,
                    url=str(stream.url)
                ))
                seen_resolutions.add(stream.resolution)

            # Best audio stream
            audio_stream = yt.streams.filter(only_audio=True).order_by("abr").desc().first()

            response = YTVideoResponse(
                title=yt.title,
                streams=streams_info,
                audio=str(audio_stream.url) if audio_stream else None
            )
            print(response.model_dump())
            return jsonify(response.model_dump()), 200

        except ValidationError as e:
            error = ErrorResponse(error="ValidationError", detail=str(e))
            return jsonify(error.model_dump()), 400
        except Exception as e:
            error = ErrorResponse(error="ServerError", detail=str(e))
            return jsonify(error.model_dump()), 500

    except Exception as e:
        error = ErrorResponse(error="ServerError", detail=str(e))
        return jsonify(error.model_dump()), 500