import streamlit as st
import yt_dlp
import os
import subprocess

# --- Auto-update yt-dlp each time ---
def update_ytdlp():
    try:
        subprocess.run(["pip", "install", "--upgrade", "yt-dlp"], check=True, stdout=subprocess.DEVNULL)
    except Exception:
        st.warning("⚠️ Could not update yt-dlp. Using the installed version.")

# Call update
update_ytdlp()

# --- Streamlit UI ---
st.set_page_config(page_title="YouTube Downloader", page_icon="🎬", layout="centered")

st.title("🎬 YouTube Downloader")
st.write("Paste a YouTube link below and choose whether you want **Video** or **Audio**.")

url = st.text_input("📌 Enter YouTube URL:")
download_type = st.radio("Download as:", ["Video (MP4)", "Audio (MP3)"])

if st.button("Download"):
    if not url.strip():
        st.error("❌ Please enter a valid YouTube URL")
    else:
        try:
            # Output filename
            if download_type == "Audio (MP3)":
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': '%(title)s.%(ext)s',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                    'noplaylist': True,
                }
            else:  # Video
                ydl_opts = {
                    'format': 'best',
                    'outtmpl': '%(title)s.%(ext)s',
                    'noplaylist': True,
                }

            progress_bar = st.progress(0)
            status_text = st.empty()

            def progress_hook(d):
                if d['status'] == 'downloading':
                    total = d.get('total_bytes') or d.get('total_bytes_estimate')
                    downloaded = d.get('downloaded_bytes', 0)
                    if total:
                        percent = int(downloaded / total * 100)
                        progress_bar.progress(percent)
                        status_text.text(f"⬇️ Downloading... {percent}%")
                elif d['status'] == 'finished':
                    progress_bar.progress(100)
                    status_text.text("✅ Download complete!")

            ydl_opts['progress_hooks'] = [progress_hook]

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

                # If audio, ensure MP3 extension
                if download_type == "Audio (MP3)" and not filename.endswith(".mp3"):
                    filename = os.path.splitext(filename)[0] + ".mp3"

            st.success("🎉 Done! Click below to download:")
            with open(filename, "rb") as f:
                st.download_button(
                    label="⬇️ Download File",
                    data=f,
                    file_name=os.path.basename(filename),
                    mime="audio/mpeg" if filename.endswith(".mp3") else "video/mp4"
                )

        except Exception:
            st.error("⚠️ Oops! Something went wrong while downloading. Please check the link and try again.")
