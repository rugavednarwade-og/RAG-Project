import static_ffmpeg
static_ffmpeg.add_paths()
# static_ffmpeg.add_paths(): Both yt_dlp and pydub rely on ffmpeg under the hood to extract, convert, and slice audio. Calling add_paths() first ensures bundled ffmpeg/ffprobe binaries are added to the system PATH before pydub or yt_dlp looks for them.

import yt_dlp 
#yt_dlp: Downloads media from YouTube (and many other sites) and runs post-processors like extracting audio 

from pydub import AudioSegment
#AudioSegment: Provides high-level audio manipulation (AudioSegment objects can be sliced like lists using milliseconds).

import os

DOWNLOAD_DIR = "downloads"
# DOWNLOAD_DIR = "downloads" & os.makedirs(..., exist_ok=True): Defines a folder named downloads and creates it if it does not already exist (exist_ok=True avoids an error if the folder is already there).

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def download_youtube_audio(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info_dict = ydl.extract_info(url, download=True)
        audio_file_path = ydl.prepare_filename(info_dict).replace('.webm', '.mp3').replace('.m4a', '.mp3')
        return audio_file_path

# ydl_opts (options dictionary):

# 'format': 'bestaudio/best' tells yt_dlp to prefer the best audio-only stream, falling back to the best combined stream if needed.

# 'outtmpl' sets the output filename template inside downloads/, using the video title and original extension first.

# 'postprocessors' runs FFmpegExtractAudio after download to convert the extracted audio into a 192 kbps MP3.

# with yt_dlp.YoutubeDL(ydl_opts) as ydl:: Creates the downloader instance cleanly.

# info_dict = ydl.extract_info(url, download=True): Fetches video metadata (info_dict) and downloads the media.

# Path construction: ydl.prepare_filename(info_dict) gives the pre-postprocessing filename (often .webm or .m4a), and .replace(...) swaps those extensions to .mp3. (Note: if the original download had another extension like .opus or .mp4, replacing only .webm and .m4a could leave a mismatch.)

def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000) #16khz
    audio.export(output_path, format="wav")
    return output_path

# os.path.splitext(input_path)[0] + "_converted.wav": Strips the original file extension (for example, song.mp3 becomes song) and appends _converted.wav.

# AudioSegment.from_file(input_path): Loads almost any audio or video container supported by ffmpeg into memory as an AudioSegment.

# .set_channels(1).set_frame_rate(16000):

# set_channels(1) mixes stereo/multi-channel audio down to mono (1 channel).

# set_frame_rate(16000) resamples audio to 16,000 Hz (16 kHz)—a standard sampling rate for speech recognition/transcription models that keeps file sizes smaller than 44.1 kHz or 48 kHz audio.

# audio.export(output_path, format="wav"): Writes the processed audio out as an uncompressed WAV file and returns its path.

def chunk_audio(wav_path: str, chunk_minutes: int = 10) -> list[str]:
    if chunk_minutes <= 0:
        raise ValueError("chunk_minutes must be greater than zero")

    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000 

    chunks = []

    for i, start in enumerate(range(0,len(audio),chunk_ms)):
        chunk = audio[start : start + chunk_ms]
        chunk_path = f"{os.path.splitext(wav_path)[0]}_chunk_{i}.wav"
        chunk.export(chunk_path , format = "wav")

        chunks.append(chunk_path)
    
    return chunks

# Validation: Checks that chunk_minutes is positive (greater than zero); otherwise raises a ValueError.

# Millisecond math: In pydub, len(audio) returns duration in milliseconds. Multiplying chunk_minutes * 60 * 1000 converts minutes into milliseconds (10 minutes = 600,000 ms).

# Slicing loop:

# range(0, len(audio), chunk_ms) steps through the audio at chunk_ms intervals (0, 600000, 1200000, ...).

# enumerate(...) gives each slice a zero-based index i (0, 1, 2, ...).

# audio[start : start + chunk_ms] extracts that slice (the final slice automatically stops at the end of audio if less than chunk_ms remains).

# Exports each slice as <base>_chunk_<i>.wav and collects the file paths into chunks

def process_input(source: str, chunk_minutes: int = 10) -> list[str]:
    temporary_paths = []
    try:
        if source.startswith("http://") or source.startswith("https://"):
            print("Detected YouTube URL. Downloading audio...")
            downloaded_path = download_youtube_audio(source)
            temporary_paths.append(downloaded_path)
            wav_path = convert_to_wav(downloaded_path)
        else:
            print("Detected local file. Converting to WAV...")
            wav_path = convert_to_wav(source)

        temporary_paths.append(wav_path)
        print("Chunking audio...")
        chunks = chunk_audio(wav_path, chunk_minutes=chunk_minutes)
        print(f"Audio ready — {len(chunks)} chunk(s) created.")
        return chunks
    finally:
        for temporary_path in temporary_paths:
            if os.path.exists(temporary_path):
                os.remove(temporary_path)

# Branching on source:

# If source starts with http:// or https://, it treats it as a YouTube URL, downloads the MP3, records downloaded_path for cleanup, and converts it to WAV.

# Otherwise, it treats source as a local file path and converts it directly to WAV (without deleting the user's original local file, since source is not added to temporary_paths).

# Chunking: Calls chunk_audio on wav_path and records wav_path in temporary_paths.

# finally: cleanup block: Runs whether process_input succeeds or raises an exception. It loops through temporary_paths and deletes any intermediate MP3 and full-length _converted.wav files so only the final chunk files remain on disk.

if __name__ == "__main__":
    source = input("Enter a YouTube URL or local audio file path: ").strip()
    if not source:
        raise ValueError("A YouTube URL or local audio file path is required.")

    chunks = process_input(source)
    print("Created audio chunks:")
    for chunk_path in chunks:
        print(f"  {chunk_path}")

# Runs only when the script is executed directly (not when imported as a module).

# Prompts the user for a URL or file path, trims whitespace with .strip(), rejects empty input, runs process_input(source), and prints the paths of all generated WAV chunks