from youtube_transcript_api import YouTubeTranscriptApi
import traceback

video_id = "mEI4TkG5lVg"

try:
    transcript = YouTubeTranscriptApi.get_transcript(video_id)
    print(transcript)

except Exception as e:
    traceback.print_exc()